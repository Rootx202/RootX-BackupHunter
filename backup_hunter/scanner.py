"""
Advanced async scanner for RootX-BackupHunter
"""

import asyncio
import aiohttp
from typing import List, Optional, Dict, Any, Callable
from pathlib import Path
from urllib.parse import urljoin, urlparse
import random

from .core import BackupHunter, BackupFinding
from .config import HunterConfig
from .utils import normalize_url, get_domain, generate_backup_variations, print_colored
from .wordlist import WordlistManager


class AsyncScanner:
    """Advanced async scanner with smart features"""

    def __init__(self, config: HunterConfig):
        self.config = config
        self.target = normalize_url(config.target)
        self.domain = get_domain(self.target)
        self.wordlist_manager = WordlistManager(config.wordlist_dir)
        self.findings: List[BackupFinding] = []
        self.callbacks: List[Callable] = []

    def add_callback(self, callback: Callable[[BackupFinding], None]):
        """Add callback for real-time findings"""
        self.callbacks.append(callback)

    async def generate_urls(self, 
                          wordlist_paths: Optional[List[Path]] = None,
                          smart_mode: bool = True) -> List[str]:
        """
        Generate URLs to scan

        Args:
            wordlist_paths: Custom wordlist paths
            smart_mode: Enable smart URL generation

        Returns:
            List of URLs to scan
        """
        urls = set()

        # Load wordlists
        if wordlist_paths:
            for path in wordlist_paths:
                urls.update(self.wordlist_manager.load_wordlist(path))
        else:
            # Load default wordlists
            urls.update(self.wordlist_manager.load_default_wordlists())

        # Generate full URLs
        full_urls = []
        for path in urls:
            path = path.lstrip("/")
            full_urls.append(f"{self.target}/{path}")

        # Smart mode: generate variations
        if smart_mode:
            smart_urls = set()
            for path in urls:
                path = path.lstrip("/")
                variations = generate_backup_variations(path, self.domain)
                for var in variations:
                    smart_urls.add(f"{self.target}/{var}")
            full_urls.extend(list(smart_urls))

        # Add common backup directories
        backup_dirs = [
            "backup", "backups", "bak", "old", "archive", "archives",
            "dump", "dumps", "db", "database", "sql", "temp", "tmp",
            "copy", "copies", "original", "orig", "save", "saved",
            "export", "exports", "migrate", "migration",
        ]

        for dir_name in backup_dirs:
            full_urls.append(f"{self.target}/{dir_name}/")
            full_urls.append(f"{self.target}/{dir_name}/index.html")
            full_urls.append(f"{self.target}/{dir_name}/index.php")

        # Add domain-specific paths
        domain_clean = self.domain.replace("www.", "").split(":")[0]
        domain_parts = domain_clean.split(".")

        for part in domain_parts:
            if part not in ["com", "org", "net", "io", "dev", "app", "co"]:
                full_urls.append(f"{self.target}/{part}.sql")
                full_urls.append(f"{self.target}/{part}.zip")
                full_urls.append(f"{self.target}/{part}.tar.gz")
                full_urls.append(f"{self.target}/backup_{part}.sql")
                full_urls.append(f"{self.target}/backup_{part}.zip")

        # Add CMS-specific paths
        cms_paths = self._get_cms_backup_paths()
        full_urls.extend(cms_paths)

        # Add framework-specific paths
        framework_paths = self._get_framework_backup_paths()
        full_urls.extend(framework_paths)

        # Add source control paths
        scm_paths = self._get_scm_paths()
        full_urls.extend(scm_paths)

        # Remove duplicates and shuffle if stealth
        unique_urls = list(dict.fromkeys(full_urls))
        if self.config.stealth:
            random.shuffle(unique_urls)
            
        return unique_urls

    def _get_cms_backup_paths(self) -> List[str]:
        """Get CMS-specific backup paths"""
        paths = []

        # WordPress
        wp_paths = [
            "wp-config.php.bak", "wp-config.php~", "wp-config.php.save",
            "wp-config.php.swp", "wp-config.php.old", "wp-config.php.orig",
            "wp-content/backup-db/", "wp-content/backups/",
            "wp-content/uploads/backup/", "wp-admin/backup/",
            ".wp-config.php.swp", "wp-config.bak", "wp-config.old",
            "wp-config.php.zip", "wp-config.php.tar.gz",
        ]

        # Joomla
        joomla_paths = [
            "configuration.php.bak", "configuration.php~", "configuration.php.save",
            "configuration.php.swp", "configuration.php.old",
            "administrator/backups/", "administrator/backup/",
        ]

        # Drupal
        drupal_paths = [
            "sites/default/settings.php.bak", "sites/default/settings.php~",
            "sites/default/settings.php.save", "sites/default/settings.php.swp",
            "sites/default/files/backup/", "sites/default/files/backups/",
        ]

        # Laravel
        laravel_paths = [
            ".env.bak", ".env~", ".env.save", ".env.swp", ".env.old",
            ".env.local", ".env.production", ".env.staging",
            "storage/backups/", "storage/app/backups/",
            "database/backups/", "database/dumps/",
        ]

        # Django
        django_paths = [
            "settings.py.bak", "settings.py~", "settings.py.save",
            "settings.py.swp", "settings.py.old",
            "local_settings.py", "local_settings.py.bak",
        ]

        for p in wp_paths + joomla_paths + drupal_paths + laravel_paths + django_paths:
            paths.append(f"{self.target}/{p}")

        return paths

    def _get_framework_backup_paths(self) -> List[str]:
        """Get framework-specific backup paths"""
        paths = []

        # Generic
        generic = [
            "config.php.bak", "config.php~", "config.php.save", "config.php.swp",
            "config.py.bak", "config.py~", "config.py.save", "config.py.swp",
            "config.json.bak", "config.json~", "config.xml.bak", "config.xml~",
            "database.yml.bak", "database.yml~", "database.yml.save",
            "secrets.yml.bak", "secrets.yml~", "secrets.yml.save",
            "application.yml.bak", "application.yml~", "application.yml.save",
        ]

        # Node.js
        node_paths = [
            "package.json.bak", "package.json~", "package-lock.json.bak",
            ".env.bak", ".env~", ".env.save", ".env.swp",
            "config/default.json.bak", "config/production.json.bak",
        ]

        # Ruby on Rails
        rails_paths = [
            "config/database.yml.bak", "config/database.yml~",
            "config/secrets.yml.bak", "config/secrets.yml~",
            "config/application.yml.bak", "config/application.yml~",
        ]

        for p in generic + node_paths + rails_paths:
            paths.append(f"{self.target}/{p}")

        return paths

    def _get_scm_paths(self) -> List[str]:
        """Get source control management paths"""
        paths = []

        # Git
        git_paths = [
            ".git/", ".git/config", ".git/HEAD", ".git/index",
            ".git/logs/HEAD", ".git/logs/refs/heads/master",
            ".git/refs/heads/master", ".git/objects/",
            ".gitignore.bak", ".gitignore~", ".gitignore.save",
        ]

        # SVN
        svn_paths = [
            ".svn/", ".svn/entries", ".svn/wc.db", ".svn/all-wcprops",
        ]

        # Mercurial
        hg_paths = [
            ".hg/", ".hg/store/", ".hg/dirstate", ".hg/00changelog.i",
        ]

        # CVS
        cvs_paths = [
            "CVS/", "CVS/Root", "CVS/Entries", "CVS/Repository",
        ]

        for p in git_paths + svn_paths + hg_paths + cvs_paths:
            paths.append(f"{self.target}/{p}")

        return paths

    async def run(self, 
                  wordlist_paths: Optional[List[Path]] = None,
                  smart_mode: bool = True) -> List[BackupFinding]:
        """
        Run full scan

        Args:
            wordlist_paths: Custom wordlist paths
            smart_mode: Enable smart URL generation

        Returns:
            List of findings
        """
        # Generate URLs
        urls = await self.generate_urls(wordlist_paths, smart_mode)

        # Run scan
        async with BackupHunter(self.config) as hunter:
            self.findings = await hunter.scan(urls)

            # Trigger callbacks
            for finding in self.findings:
                for callback in self.callbacks:
                    callback(finding)

            return self.findings

    async def run_with_progress(self,
                                wordlist_paths: Optional[List[Path]] = None,
                                smart_mode: bool = True) -> List[BackupFinding]:
        """Run scan with progress tracking"""
        urls = await self.generate_urls(wordlist_paths, smart_mode)

        print(f"[+] Generated {len(urls)} URLs to scan")
        print(f"[+] Target: {self.target}")
        print(f"[+] Threads: {self.config.threads}")
        print(f"[+] Timeout: {self.config.timeout}s")
        print(f"[+] Retries: {self.config.retries}")
        print(f"[+] Status Codes: {', '.join(map(str, self.config.status_codes))}")
        
        # Additional settings
        if self.config.delay > 0:
            print(f"[+] Delay: {self.config.delay}s")
        if self.config.proxy:
            print(f"[+] Proxy: {self.config.proxy}")
            
        print(f"[+] Smart Mode: {'Enabled' if smart_mode else 'Disabled'}")
        print(f"[+] Stealth Mode: {'Enabled' if self.config.stealth else 'Disabled'}")
        print(f"[+] Random Agent: {'Enabled' if self.config.random_agent else 'Disabled'}")
        print(f"[+] Follow Redirects: {'Enabled' if self.config.allow_redirects else 'Disabled'}")
        print(f"[+] Verify SSL: {'Enabled' if self.config.verify_ssl else 'Disabled'}")
        
        if self.config.min_content_length > 0:
            print(f"[+] Min Size: {self.config.min_content_length} bytes")
            
        if self.config.output_path:
            print(f"[+] Output File: {self.config.output_path}")
            print(f"[+] Output Format: {self.config.output_format.upper()}")
            
        if self.config.generate_report:
            print(f"[+] Bug Bounty Report: {self.config.report_template.upper()}")
            
        if self.config.recursive:
            print(f"[+] Recursive Scanning: Enabled")
        if self.config.deep_analysis:
            print(f"[+] Deep Analysis: Enabled")
        if self.config.extract_secrets:
            print(f"[+] Secret Extraction: Enabled")
        if self.config.dashboard:
            print(f"[+] Dashboard: http://127.0.0.1:8000")
            
        print("=" * 60)

        # Dashboard initialization
        if self.config.dashboard:
            try:
                from .dashboard import stats as dashboard_stats, findings as dashboard_findings
                dashboard_stats["target"] = self.target
                dashboard_stats["total"] = len(urls)
                dashboard_stats["status"] = "Scanning..."
                
                def dashboard_callback(finding):
                    dashboard_findings.append(finding.to_dict())
                self.add_callback(dashboard_callback)
            except ImportError:
                print_colored("[!] Dashboard dependencies (FastAPI/Uvicorn) not found.", "yellow")

        async with BackupHunter(self.config) as hunter:
            # Progress tracking for dashboard
            def progress_callback():
                if self.config.dashboard:
                    from .dashboard import stats as dashboard_stats
                    dashboard_stats["progress"] += 1
            
            # Pass callback to hunter (need to update hunter.scan to accept it)
            findings = await hunter.scan(urls, on_progress=progress_callback if self.config.dashboard else None)
            
            # Recursive scanning
            if self.config.recursive:
                # Detect directories (ending in / with 200 or 403 status)
                dirs = [f.url for f in findings if f.url.endswith("/") and f.status_code in [200, 403]]
                
                if dirs:
                    print_colored(f"\n[*] Discovered {len(dirs)} directories. Starting recursive scan...", "cyan")
                    for dir_url in dirs:
                        print_colored(f"  [>] Scanning directory: {dir_url}", "blue")
                        # Create sub-scanner for the directory
                        sub_config = HunterConfig(**{k: v for k, v in self.config.__dict__.items() if k != 'target'})
                        sub_config.target = dir_url
                        sub_config.recursive = False  # Avoid infinite loops, only 1 level deep for now
                        
                        sub_scanner = AsyncScanner(sub_config)
                        sub_findings = await sub_scanner.run(wordlist_paths, smart_mode)
                        findings.extend(sub_findings)

            self.findings = findings
            return self.findings
