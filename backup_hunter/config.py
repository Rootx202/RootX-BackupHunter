"""
Configuration module for RootX-BackupHunter
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class HunterConfig:
    """Main configuration class"""

    # Target settings
    target: str = ""
    wordlist_path: Optional[Path] = None

    # Performance settings
    threads: int = 50
    timeout: int = 10
    delay: float = 0.0
    retries: int = 2

    # Request settings
    user_agent: str = "RootX-BackupHunter/1.0"
    follow_redirects: bool = False
    verify_ssl: bool = False
    allow_redirects: bool = False

    # Proxy settings
    proxy: Optional[str] = None
    proxy_type: str = "http"  # http, socks4, socks5

    # Output settings
    output_format: str = "json"  # json, csv, html, markdown, txt
    output_path: Optional[Path] = None
    verbose: bool = False

    # Filter settings
    status_codes: List[int] = field(default_factory=lambda: [200, 301, 302, 307, 308, 403])
    min_content_length: int = 0
    max_content_length: int = 0  # 0 = unlimited

    # Wordlist settings
    wordlist_dir: Path = field(default_factory=lambda: Path(__file__).parent / "wordlists")
    custom_wordlist: Optional[Path] = None

    # Bug bounty settings
    generate_report: bool = False
    report_template: str = "hackerone"
    screenshot: bool = False

    # Notification settings
    webhook_url: Optional[str] = None
    webhook_type: str = "discord"  # discord, slack, telegram

    # Advanced settings
    smart_detection: bool = True
    content_validation: bool = True
    header_analysis: bool = True
    random_agent: bool = False
    stealth: bool = False
    recursive: bool = False
    deep_analysis: bool = False
    extract_secrets: bool = False
    dashboard: bool = False
    target_list: Optional[Path] = None

    @classmethod
    def from_dict(cls, config_dict: dict) -> "HunterConfig":
        """Create config from dictionary"""
        return cls(**config_dict)

    @property
    def headers(self) -> dict:
        """Generate request headers"""
        return {
            "User-Agent": self.user_agent,
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }

# Default user agents
DEFAULT_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
]

# Backup file signatures (magic bytes)
BACKUP_SIGNATURES = {
    "zip": b"\x50\x4B\x03\x04",
    "gzip": b"\x1F\x8B",
    "tar": b"\x75\x73\x74\x61\x72",
    "sql": b"-- ",
    "mysql_dump": b"-- MySQL dump",
    "7z": b"\x37\x7A\xBC\xAF",
    "rar": b"\x52\x61\x72\x21",
    "bz2": b"\x42\x5A\x68",
}

# Severity mapping
SEVERITY_MAP = {
    "CRITICAL": {"score": 9.0, "color": "\033[91m", "badge": "!!!"},
    "HIGH": {"score": 7.5, "color": "\033[93m", "badge": "[!]"},
    "MEDIUM": {"score": 5.0, "color": "\033[94m", "badge": "[-]"},
    "LOW": {"score": 2.5, "color": "\033[92m", "badge": "[+]"},
    "INFO": {"score": 0.0, "color": "\033[90m", "badge": "[*]"},
}
