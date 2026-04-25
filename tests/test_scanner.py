"""
Tests for scanner module
"""

import pytest
import asyncio
from pathlib import Path
from backup_hunter.config import HunterConfig
from backup_hunter.scanner import AsyncScanner
from backup_hunter.wordlist import WordlistManager


class TestAsyncScanner:
    """Test async scanner functionality"""

    @pytest.fixture
    def config(self):
        return HunterConfig(
            target="https://example.com",
            threads=10,
            timeout=5,
        )

    @pytest.fixture
    def scanner(self, config):
        return AsyncScanner(config)

    def test_init(self, scanner):
        assert scanner.target == "https://example.com"
        assert scanner.domain == "example.com"

    def test_get_cms_backup_paths(self, scanner):
        paths = scanner._get_cms_backup_paths()
        assert len(paths) > 0
        assert any("wp-config" in p for p in paths)
        assert any("configuration.php" in p for p in paths)

    def test_get_framework_backup_paths(self, scanner):
        paths = scanner._get_framework_backup_paths()
        assert len(paths) > 0
        assert any(".env" in p for p in paths)

    def test_get_scm_paths(self, scanner):
        paths = scanner._get_scm_paths()
        assert len(paths) > 0
        assert any(".git" in p for p in paths)

    @pytest.mark.asyncio
    async def test_generate_urls(self, scanner):
        urls = await scanner.generate_urls(smart_mode=False)
        assert len(urls) > 0
        assert all(url.startswith("https://example.com") for url in urls)
