"""
Core engine for RootX-BackupHunter
"""

import asyncio
import aiohttp
import random
import re
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Set, Callable
from pathlib import Path
from datetime import datetime
import time

from .config import HunterConfig
from .utils import normalize_url, get_domain, generate_backup_variations, generate_fingerprint, calculate_severity, is_valid_backup_response, format_bytes, ProgressBar, print_colored

# Regex patterns for secret extraction
SECRETS_PATTERNS = {
    "AWS Access Key": r"AKIA[0-9A-Z]{16}",
    "AWS Secret Key": r"(?i)aws_secret_access_key[\s:=]+['\"]?([A-Za-z0-9/+=]{40})['\"]?",
    "Google API Key": r"AIza[0-9A-Za-z-_]{35}",
    "Slack Token": r"xox[baprs]-[0-9a-zA-Z]{10,48}",
    "Database URL": r"(mongodb|postgres|mysql|sqlite|redis)://[a-zA-Z0-9:%._@/-]+",
    "Generic Secret": r"(?i)(key|secret|password|token|auth|access_key|private_key)[\s:=]+['\"]?([a-zA-Z0-9_\-]{16,})['\"]?",
}

# Magic numbers for deep analysis
MAGIC_NUMBERS = {
    b"PK\x03\x04": "zip",
    b"\x1f\x8b\x08": "gzip",
    b"BZh": "bzip2",
    b"\x37\x7a\xbc\xaf\x27\x1c": "7z",
    b"Rar!": "rar",
    b"SQLite format 3": "sqlite",
    b"<?php": "php",
    b"---": "yaml",
    b"{": "json",
    b"[": "json",
}


@dataclass
class BackupFinding:
    """Represents a discovered backup file"""

    url: str
    status_code: int
    content_length: int
    content_type: str
    severity: str
    evidence: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    fingerprint: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    response_time: float = 0.0
    secrets: List[Dict[str, str]] = field(default_factory=list)
    is_verified: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "url": self.url,
            "status_code": self.status_code,
            "content_length": self.content_length,
            "content_length_human": format_bytes(self.content_length),
            "content_type": self.content_type,
            "severity": self.severity,
            "evidence": self.evidence,
            "timestamp": self.timestamp,
            "fingerprint": self.fingerprint,
            "headers": dict(self.headers),
            "response_time_ms": round(self.response_time * 1000, 2),
            "secrets": self.secrets,
            "is_verified": self.is_verified,
        }

    def __str__(self) -> str:
        severity_colors = {
            "CRITICAL": "\033[91m",
            "HIGH": "\033[93m",
            "MEDIUM": "\033[94m",
            "LOW": "\033[92m",
            "INFO": "\033[90m",
        }
        color = severity_colors.get(self.severity, "\033[97m")
        reset = "\033[0m"
        return (
            f"{color}[{self.severity}]{reset} "
            f"{self.url} "
            f"(Status: {self.status_code}, "
            f"Size: {format_bytes(self.content_length)}, "
            f"Type: {self.content_type})"
        )


class BackupHunter:
    """Main backup file hunter engine"""

    def __init__(self, config: HunterConfig):
        self.config = config
        self.target = normalize_url(config.target)
        self.domain = get_domain(self.target)
        self.findings: List[BackupFinding] = []
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "start_time": None,
            "end_time": None,
        }
        self._session: Optional[aiohttp.ClientSession] = None
        self._semaphore: Optional[asyncio.Semaphore] = None
        self._user_agents: List[str] = self._load_user_agents()

    def _load_user_agents(self) -> List[str]:
        """Load user agents from wordlist"""
        ua_file = self.config.wordlist_dir / "useragents.txt"
        if ua_file.exists():
            with open(ua_file, "r") as f:
                return [line.strip() for line in f if line.strip()]
        return []

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers (potentially random)"""
        headers = self.config.headers.copy()
        if self.config.random_agent and self._user_agents:
            headers["User-Agent"] = random.choice(self._user_agents)

        if self.config.stealth:
            # Randomize some other headers to look more human
            headers["Accept-Language"] = random.choice(["en-US,en;q=0.9", "en-GB,en;q=0.8", "en-US,en;q=0.5"])
            headers["Referer"] = self.target  # Look like we are coming from the home page
            headers["Sec-Fetch-Dest"] = "document"
            headers["Sec-Fetch-Mode"] = "navigate"
            headers["Sec-Fetch-Site"] = "same-origin"
            headers["Upgrade-Insecure-Requests"] = "1"

        return headers

    async def __aenter__(self):
        """Async context manager entry"""
        connector = aiohttp.TCPConnector(
            limit=100,
            limit_per_host=50,
            enable_cleanup_closed=True,
            force_close=True,
        )

        timeout = aiohttp.ClientTimeout(total=self.config.timeout)

        self._session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers=self.config.headers,
        )

        self._semaphore = asyncio.Semaphore(self.config.threads)
        self.stats["start_time"] = datetime.now().isoformat()

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self._session:
            await self._session.close()
        self.stats["end_time"] = datetime.now().isoformat()

    async def scan(self, urls: List[str], on_progress: Optional[Callable] = None) -> List[BackupFinding]:
        """
        Scan list of URLs for backup files
        """
        self.findings = []
        self.stats["total_requests"] = len(urls)
        self.stats["successful_requests"] = 0
        self.stats["failed_requests"] = 0

        # Initialize progress bar
        progress = ProgressBar(len(urls), prefix="Progress")
        
        queue = asyncio.Queue()
        for url in urls:
            await queue.put(url)

        async def worker():
            while not queue.empty():
                url = await queue.get()
                try:
                    result = await self._check_url(url)
                    if isinstance(result, BackupFinding):
                        self.findings.append(result)
                        self.stats["successful_requests"] += 1
                        # Clear progress bar line and print finding
                        print("\r" + " " * 80 + "\r", end="", flush=True)
                        print(f"  [+] Found: {result}")
                    else:
                        self.stats["failed_requests"] += 1
                except asyncio.CancelledError:
                    raise
                except Exception:
                    self.stats["failed_requests"] += 1
                finally:
                    progress.update()
                    if on_progress:
                        on_progress()
                    queue.task_done()

        # Create workers based on thread count
        workers = [asyncio.create_task(worker()) for _ in range(self.config.threads)]
        
        try:
            await asyncio.gather(*workers)
        except (asyncio.CancelledError, KeyboardInterrupt):
            # Cancel all workers on interruption
            for w in workers:
                w.cancel()
            # Wait for workers to finish cancelling
            await asyncio.gather(*workers, return_exceptions=True)
            raise

        # Sort findings by severity
        severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
        self.findings.sort(key=lambda x: severity_order.get(x.severity, 5))

        return self.findings

    async def _check_url(self, url: str) -> Optional[BackupFinding]:
        """
        Check single URL for backup file

        Args:
            url: URL to check

        Returns:
            BackupFinding if backup file found, None otherwise
        """
        async with self._semaphore:
            try:
                # Stealth delay
                if self.config.delay > 0:
                    delay = self.config.delay
                    if self.config.stealth:
                        delay *= random.uniform(0.5, 1.5)  # Add jitter
                    await asyncio.sleep(delay)

                start_time = time.time()

                async with self._session.get(
                    url,
                    headers=self._get_headers(),
                    allow_redirects=self.config.allow_redirects,
                    ssl=False if not self.config.verify_ssl else None,
                    proxy=self.config.proxy,
                ) as response:

                    response_time = time.time() - start_time

                    # Check status code
                    if response.status not in self.config.status_codes:
                        return None

                    # Get content info
                    content_length = int(response.headers.get("Content-Length", 0))
                    content_type = response.headers.get("Content-Type", "unknown")

                    # Read body for validation
                    body = b""
                    if self.config.content_validation:
                        body = await response.read()
                        content_length = len(body)

                    # Validate it's a backup file
                    if not is_valid_backup_response(content_type, content_length, body):
                        return None

                    # Calculate severity
                    severity = calculate_severity(content_type, content_length, url)

                    # Generate evidence
                    evidence = self._generate_evidence(response, body, content_length)

                    # Generate fingerprint
                    fingerprint = generate_fingerprint(body) if body else ""

                    finding = BackupFinding(
                        url=url,
                        status_code=response.status,
                        content_length=content_length,
                        content_type=content_type,
                        severity=severity,
                        evidence=evidence,
                        fingerprint=fingerprint,
                        headers=dict(response.headers),
                        response_time=response_time,
                    )

                    # Deep Analysis & Secrets Extraction
                    if self.config.deep_analysis or self.config.extract_secrets:
                        # body contains the full content if content_validation was on
                        if body:
                            if self.config.deep_analysis:
                                for magic, file_type in MAGIC_NUMBERS.items():
                                    if body.startswith(magic):
                                        finding.is_verified = True
                                        finding.evidence += f" (Verified: {file_type})"
                                        break
                            
                            if self.config.extract_secrets:
                                text_content = body.decode('utf-8', errors='ignore')
                                for name, pattern in SECRETS_PATTERNS.items():
                                    matches = re.findall(pattern, text_content)
                                    if matches:
                                        for match in set(matches):
                                            finding.secrets.append({"type": name, "value": match})
                                            finding.severity = "CRITICAL"

                    return finding

            except asyncio.TimeoutError:
                return None
            except aiohttp.ClientError:
                return None
            except Exception:
                return None

    def _generate_evidence(self, response, body: bytes, content_length: int) -> str:
        """Generate evidence string for finding"""
        evidence_parts = []

        # Status and size
        evidence_parts.append(f"HTTP {response.status} - {format_bytes(content_length)}")

        # Content type
        content_type = response.headers.get("Content-Type", "unknown")
        evidence_parts.append(f"Content-Type: {content_type}")

        # Check for sensitive indicators in body
        if body:
            body_text = body[:2000].decode("utf-8", errors="ignore").lower()

            sensitive_indicators = [
                "password", "secret", "api_key", "token", "credential",
                "database", "mysql", "postgresql", "mongodb",
                "private_key", "id_rsa", "pem",
                "admin", "root", "config",
            ]

            found_indicators = [ind for ind in sensitive_indicators if ind in body_text]
            if found_indicators:
                evidence_parts.append(f"Sensitive keywords found: {', '.join(found_indicators)}")

        # Server info
        server = response.headers.get("Server", "")
        if server:
            evidence_parts.append(f"Server: {server}")

        return " | ".join(evidence_parts)

    def get_stats(self) -> Dict[str, Any]:
        """Get scan statistics"""
        stats = self.stats.copy()
        stats["findings_count"] = len(self.findings)
        stats["findings_by_severity"] = {
            "CRITICAL": len([f for f in self.findings if f.severity == "CRITICAL"]),
            "HIGH": len([f for f in self.findings if f.severity == "HIGH"]),
            "MEDIUM": len([f for f in self.findings if f.severity == "MEDIUM"]),
            "LOW": len([f for f in self.findings if f.severity == "LOW"]),
            "INFO": len([f for f in self.findings if f.severity == "INFO"]),
        }
        return stats
