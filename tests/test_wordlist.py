"""
Tests for wordlist module
"""

import pytest
from pathlib import Path
from backup_hunter.wordlist import WordlistManager


class TestWordlistManager:
    """Test wordlist manager functionality"""

    @pytest.fixture
    def manager(self, tmp_path):
        return WordlistManager(tmp_path)

    def test_load_wordlist(self, manager, tmp_path):
        wordlist_file = tmp_path / "test.txt"
        wordlist_file.write_text("path1\npath2\n# comment\n\npath3")

        words = manager.load_wordlist(wordlist_file)
        assert len(words) == 3
        assert "path1" in words
        assert "path2" in words
        assert "path3" in words
        assert "# comment" not in words

    def test_create_custom_wordlist(self, manager, tmp_path):
        paths = ["test1", "test2", "test3"]
        path = manager.create_custom_wordlist("test", paths, "Test wordlist")

        assert path.exists()
        content = path.read_text()
        assert "Test wordlist" in content
        assert "test1" in content

    def test_merge_wordlists(self, manager, tmp_path):
        w1 = tmp_path / "w1.txt"
        w1.write_text("a\nb\nc")

        w2 = tmp_path / "w2.txt"
        w2.write_text("b\nc\nd")

        merged = manager.merge_wordlists([w1, w2])
        words = manager.load_wordlist(merged)

        assert len(words) == 4
        assert "a" in words
        assert "d" in words
