"""
Tests for reporter module
"""

import pytest
from pathlib import Path
from backup_hunter.core import BackupFinding
from backup_hunter.reporter import ReportGenerator


class TestReportGenerator:
    """Test report generator functionality"""

    @pytest.fixture
    def findings(self):
        return [
            BackupFinding(
                url="https://example.com/backup.sql",
                status_code=200,
                content_length=1024,
                content_type="application/sql",
                severity="CRITICAL",
                evidence="Database dump",
            ),
            BackupFinding(
                url="https://example.com/config.bak",
                status_code=200,
                content_length=512,
                content_type="text/plain",
                severity="HIGH",
                evidence="Config backup",
            ),
        ]

    @pytest.fixture
    def reporter(self, findings):
        return ReportGenerator(findings, "https://example.com")

    def test_get_summary(self, reporter):
        summary = reporter._get_summary()
        assert summary["total_findings"] == 2
        assert summary["by_severity"]["CRITICAL"] == 1
        assert summary["by_severity"]["HIGH"] == 1

    def test_generate_json(self, reporter, tmp_path):
        output = tmp_path / "report.json"
        reporter.generate(output, "json")

        assert output.exists()
        import json
        data = json.loads(output.read_text())
        assert data["target"] == "https://example.com"
        assert len(data["findings"]) == 2

    def test_generate_csv(self, reporter, tmp_path):
        output = tmp_path / "report.csv"
        reporter.generate(output, "csv")

        assert output.exists()
        content = output.read_text()
        assert "url" in content
        assert "backup.sql" in content

    def test_generate_html(self, reporter, tmp_path):
        output = tmp_path / "report.html"
        reporter.generate(output, "html")

        assert output.exists()
        content = output.read_text()
        assert "RootX-BackupHunter" in content
        assert "backup.sql" in content

    def test_generate_markdown(self, reporter, tmp_path):
        output = tmp_path / "report.md"
        reporter.generate(output, "markdown")

        assert output.exists()
        content = output.read_text()
        assert "RootX-BackupHunter" in content
        assert "backup.sql" in content
