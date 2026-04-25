"""
Utility functions for RootX-BackupHunter
"""

import re
import hashlib
import asyncio
from typing import Optional, List
from urllib.parse import urlparse, urljoin
from pathlib import Path


def normalize_url(url: str) -> str:
    """Normalize URL format"""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    return url.rstrip("/")


def get_domain(url: str) -> str:
    """Extract domain from URL"""
    parsed = urlparse(normalize_url(url))
    return parsed.netloc


def generate_backup_variations(base_path: str, domain: str) -> List[str]:
    """Generate backup file variations for a given path"""
    variations = []

    # Extract filename and extension
    path_obj = Path(base_path)
    stem = path_obj.stem
    suffix = path_obj.suffix
    parent = str(path_obj.parent).replace(".", "")
    if parent and parent != "/":
        parent = parent.rstrip("/") + "/"
    else:
        parent = ""

    # Base variations
    extensions = [
        ".bak", ".backup", ".old", ".orig", ".save", ".swp", ".swo",
        ".tmp", ".temp", ".copy", ".~", ".1", ".2", ".zip", ".tar.gz",
        ".tar.bz2", ".tar.xz", ".rar", ".7z", ".gz", ".bz2",
        "~", ".sql", ".dump", ".db", ".sqlite", ".sqlite3",
        "_backup", "_old", "_bak", "_copy", "_original",
        ".tar", ".tgz", ".tbz", ".txz", ".lz", ".lzma",
    ]

    # Filename variations
    for ext in extensions:
        variations.append(f"{parent}{stem}{ext}")
        if suffix:
            variations.append(f"{parent}{stem}{suffix}{ext}")

    # Date-based variations
    import datetime
    now = datetime.datetime.now()
    date_formats = [
        now.strftime("%Y%m%d"),
        now.strftime("%Y-%m-%d"),
        now.strftime("%d%m%Y"),
        now.strftime("%d-%m-%Y"),
        now.strftime("%Y"),
        now.strftime("%m%Y"),
    ]
    for date_fmt in date_formats:
        variations.append(f"{parent}{stem}_{date_fmt}{suffix}")
        variations.append(f"{parent}{stem}_{date_fmt}.bak")
        variations.append(f"{parent}{stem}_{date_fmt}.sql")
        variations.append(f"{parent}{stem}_{date_fmt}.zip")

    # Domain-specific variations
    domain_clean = domain.replace("www.", "").split(":")[0]
    variations.append(f"{parent}{domain_clean}.sql")
    variations.append(f"{parent}{domain_clean}.zip")
    variations.append(f"{parent}{domain_clean}.tar.gz")
    variations.append(f"{parent}backup_{domain_clean}.sql")
    variations.append(f"{parent}backup_{domain_clean}.zip")

    return list(set(variations))


def calculate_severity(content_type: str, content_length: int, url: str) -> str:
    """Calculate severity based on content indicators"""
    content_type_lower = content_type.lower()
    url_lower = url.lower()

    # Critical indicators
    critical_indicators = [
        "sql", "mysql", "postgresql", "database", "db_dump",
        ".env", "config", "credentials", "password", "secret",
        "id_rsa", "id_dsa", "private_key", "pem",
    ]

    # High indicators  
    high_indicators = [
        ".zip", ".tar.gz", ".tar.bz2", ".rar", ".7z",
        "backup", "dump", "archive", "export",
        ".git", ".svn", ".hg",
    ]

    # Medium indicators
    medium_indicators = [
        ".bak", ".old", ".orig", ".save", ".swp",
        ".log", ".txt", ".csv", ".json", ".xml",
    ]

    for indicator in critical_indicators:
        if indicator in content_type_lower or indicator in url_lower:
            return "CRITICAL"

    for indicator in high_indicators:
        if indicator in content_type_lower or indicator in url_lower:
            return "HIGH"

    for indicator in medium_indicators:
        if indicator in content_type_lower or indicator in url_lower:
            return "MEDIUM"

    # Size-based severity
    if content_length > 10_000_000:  # > 10MB
        return "HIGH"
    elif content_length > 1_000_000:  # > 1MB
        return "MEDIUM"

    return "LOW"


def is_valid_backup_response(content_type: str, content_length: int, body: bytes) -> bool:
    """Validate if response is actually a backup file"""
    content_type_lower = content_type.lower()

    # Valid backup content types
    valid_types = [
        "application/zip", "application/x-zip-compressed",
        "application/gzip", "application/x-gzip",
        "application/x-tar", "application/x-bzip2",
        "application/x-7z-compressed", "application/x-rar",
        "application/sql", "text/plain", "application/octet-stream",
        "application/json", "text/csv", "text/xml",
        "application/xml", "text/html",
    ]

    # Check content type
    if not any(vt in content_type_lower for vt in valid_types):
        return False

    # Check content length (ignore empty responses)
    if content_length == 0 or content_length < 10:
        return False

    # Check for common error pages
    error_indicators = [
        b"404", b"not found", b"error", b"forbidden",
        b"<html", b"<!doctype", b"<title>error</title>",
    ]
    body_lower = body[:500].lower()
    if any(ind in body_lower for ind in error_indicators):
        # But allow if content type indicates binary
        if "octet-stream" in content_type_lower or "zip" in content_type_lower:
            return True
        return False

    return True


def generate_fingerprint(body: bytes) -> str:
    """Generate MD5 fingerprint of response body"""
    return hashlib.md5(body).hexdigest()


def format_bytes(size: int) -> str:
    """Format bytes to human readable"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"


def print_banner():
    """Print tool banner"""
    cyan = "\033[96m"
    green = "\033[92m"
    yellow = "\033[93m"
    bold = "\033[1m"
    magenta = "\033[95m"
    reset = "\033[0m"
    
    banner = f"""{cyan}{bold}
  ____             _  __  __     ____             _                _   _             _            
 |  _ \ ___   ___ | |_\ \/ /    | __ )  __ _  ___| | ___   _ _ __ | | | |_   _ _ __ | |_ ___ _ __ 
 | |_) / _ \ / _ \| __|\  /_____|  _ \ / _` |/ __| |/ / | | | '_ \| |_| | | | | '_ \| __/ _ \ '__|
 |  _ < (_) | (_) | |_ /  \_____| |_) | (_| | (__|   <| |_| | |_) |  _  | |_| | | | | ||  __/ |   
 |_| \_\___/ \___/ \__/_/\_\    |____/ \__,_|\___|_|\_\\__,_| .__/|_| |_|\__,_|_| |_|\__\___|_|   
{reset}{magenta}     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{reset}{green}{bold}                      Advanced Backup File Discovery Tool
{reset}{yellow}                     by RootX | eng. Bashar AL-Khamousi
{reset}{cyan}                  https://github.com/Rootx202/RootX-BackupHunter
{reset}{magenta}     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{reset}
    """
    print(banner)


def print_colored(text: str, color: str = "white"):
    """Print colored text"""
    colors = {
        "red": "\033[91m",
        "green": "\033[92m", 
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bold": "\033[1m",
        "reset": "\033[0m",
    }
    print(f"{colors.get(color, colors['white'])}{text}{colors['reset']}")


class ProgressBar:
    """Simple progress bar"""

    def __init__(self, total: int, prefix: str = "Scanning", length: int = 50):
        self.total = total
        self.prefix = prefix
        self.length = length
        self.current = 0

    def update(self, increment: int = 1):
        """Update progress bar"""
        self.current += increment
        percent = 100 * (self.current / float(self.total))
        filled = int(self.length * self.current // self.total)
        bar = "█" * filled + "-" * (self.length - filled)
        print(f"\r{self.prefix}: |{bar}| {percent:.1f}% ({self.current}/{self.total})", end="", flush=True)
        if self.current >= self.total:
            print()
