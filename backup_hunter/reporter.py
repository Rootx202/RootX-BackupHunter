"""
Report generation for RootX-BackupHunter
"""

import json
import csv
import html
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import asdict

from .core import BackupFinding
from .utils import format_bytes


class ReportGenerator:
    """Generate reports in various formats"""

    def __init__(self, findings: List[BackupFinding], target: str):
        self.findings = findings
        self.target = target
        self.timestamp = datetime.now().isoformat()

    def generate(self, output_path: Path, format_type: str = "json") -> Path:
        """Generate report in specified format"""
        format_type = format_type.lower()

        if format_type == "json":
            return self._generate_json(output_path)
        elif format_type == "csv":
            return self._generate_csv(output_path)
        elif format_type == "html":
            return self._generate_html(output_path)
        elif format_type == "markdown":
            return self._generate_markdown(output_path)
        elif format_type == "txt":
            return self._generate_txt(output_path)
        else:
            raise ValueError(f"Unsupported format: {format_type}")

    def _generate_json(self, output_path: Path) -> Path:
        """Generate JSON report"""
        report = {
            "tool": "RootX-BackupHunter",
            "version": "1.0.0",
            "target": self.target,
            "timestamp": self.timestamp,
            "summary": self._get_summary(),
            "findings": [f.to_dict() for f in self.findings],
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        return output_path

    def _generate_csv(self, output_path: Path) -> Path:
        """Generate CSV report"""
        fieldnames = [
            "url", "status_code", "content_length", "content_length_human",
            "content_type", "severity", "evidence", "timestamp",
        ]

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for finding in self.findings:
                row = finding.to_dict()
                writer.writerow({k: row.get(k, "") for k in fieldnames})

        return output_path

    def _generate_html(self, output_path: Path) -> Path:
        """Generate HTML report"""
        severity_colors = {
            "CRITICAL": "#dc3545",
            "HIGH": "#fd7e14",
            "MEDIUM": "#ffc107",
            "LOW": "#28a745",
            "INFO": "#6c757d",
        }

        findings_html = ""
        for finding in self.findings:
            color = severity_colors.get(finding.severity, "#6c757d")
            findings_html += f"""
            <tr>
                <td><span class="badge" style="background-color: {color}">{finding.severity}</span></td>
                <td><a href="{html.escape(finding.url)}" target="_blank">{html.escape(finding.url)}</a></td>
                <td>{finding.status_code}</td>
                <td>{format_bytes(finding.content_length)}</td>
                <td>{html.escape(finding.content_type)}</td>
                <td>{html.escape(finding.evidence)}</td>
                <td>{finding.timestamp}</td>
            </tr>
            """

        summary = self._get_summary()

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RootX-BackupHunter Report - {html.escape(self.target)}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0a0a0a; color: #e0e0e0; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ text-align: center; padding: 40px 20px; background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border-radius: 10px; margin-bottom: 30px; border: 1px solid #e94560; }}
        .header h1 {{ color: #e94560; font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ color: #a0a0a0; font-size: 1.1em; }}
        .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .summary-card {{ background: #1a1a2e; padding: 20px; border-radius: 10px; border: 1px solid #333; text-align: center; }}
        .summary-card h3 {{ color: #e94560; font-size: 2em; margin-bottom: 5px; }}
        .summary-card p {{ color: #a0a0a0; }}
        .findings {{ background: #1a1a2e; padding: 20px; border-radius: 10px; border: 1px solid #333; }}
        .findings h2 {{ color: #e94560; margin-bottom: 20px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th {{ background: #16213e; padding: 12px; text-align: left; color: #e94560; font-weight: 600; }}
        td {{ padding: 12px; border-bottom: 1px solid #333; }}
        tr:hover {{ background: #16213e; }}
        .badge {{ padding: 4px 12px; border-radius: 4px; color: white; font-weight: bold; font-size: 0.85em; }}
        a {{ color: #00d4ff; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .footer {{ text-align: center; padding: 20px; color: #666; margin-top: 30px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔥 RootX-BackupHunter</h1>
            <p>Backup File Discovery Report</p>
            <p style="margin-top: 10px;">Target: <strong>{html.escape(self.target)}</strong> | Generated: {self.timestamp}</p>
        </div>

        <div class="summary">
            <div class="summary-card">
                <h3>{summary['total_findings']}</h3>
                <p>Total Findings</p>
            </div>
            <div class="summary-card">
                <h3 style="color: #dc3545;">{summary['by_severity']['CRITICAL']}</h3>
                <p>Critical</p>
            </div>
            <div class="summary-card">
                <h3 style="color: #fd7e14;">{summary['by_severity']['HIGH']}</h3>
                <p>High</p>
            </div>
            <div class="summary-card">
                <h3 style="color: #ffc107;">{summary['by_severity']['MEDIUM']}</h3>
                <p>Medium</p>
            </div>
            <div class="summary-card">
                <h3 style="color: #28a745;">{summary['by_severity']['LOW']}</h3>
                <p>Low</p>
            </div>
        </div>

        <div class="findings">
            <h2>📋 Detailed Findings</h2>
            <table>
                <thead>
                    <tr>
                        <th>Severity</th>
                        <th>URL</th>
                        <th>Status</th>
                        <th>Size</th>
                        <th>Content Type</th>
                        <th>Evidence</th>
                        <th>Timestamp</th>
                    </tr>
                </thead>
                <tbody>
                    {findings_html}
                </tbody>
            </table>
        </div>

        <div class="footer">
            <p>Generated by RootX-BackupHunter v1.0.0 | © 2026 RootX Security</p>
        </div>
    </div>
</body>
</html>"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        return output_path

    def _generate_markdown(self, output_path: Path) -> Path:
        """Generate Markdown report"""
        summary = self._get_summary()

        md = f"""# 🔥 RootX-BackupHunter Report

## Target Information
- **Target:** `{self.target}`
- **Generated:** {self.timestamp}
- **Tool:** RootX-BackupHunter v1.0.0

## Summary
| Metric | Count |
|--------|-------|
| Total Findings | {summary['total_findings']} |
| Critical | {summary['by_severity']['CRITICAL']} |
| High | {summary['by_severity']['HIGH']} |
| Medium | {summary['by_severity']['MEDIUM']} |
| Low | {summary['by_severity']['LOW']} |
| Info | {summary['by_severity']['INFO']} |

## Detailed Findings

| Severity | URL | Status | Size | Type | Evidence |
|----------|-----|--------|------|------|----------|
"""

        for finding in self.findings:
            md += f"| {finding.severity} | `{finding.url}` | {finding.status_code} | {format_bytes(finding.content_length)} | {finding.content_type} | {finding.evidence} |\n"

        md += f"""

---
*Generated by RootX-BackupHunter v1.0.0 | © 2026 RootX Security*
"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(md)

        return output_path

    def _generate_txt(self, output_path: Path) -> Path:
        """Generate plain text report"""
        summary = self._get_summary()

        lines = [
            "=" * 70,
            "  🔥 RootX-BackupHunter - Backup File Discovery Report",
            "=" * 70,
            "",
            f"  Target:     {self.target}",
            f"  Generated:  {self.timestamp}",
            f"  Version:    1.0.0",
            "",
            "-" * 70,
            "  SUMMARY",
            "-" * 70,
            f"  Total Findings: {summary['total_findings']}",
            f"  Critical:       {summary['by_severity']['CRITICAL']}",
            f"  High:           {summary['by_severity']['HIGH']}",
            f"  Medium:         {summary['by_severity']['MEDIUM']}",
            f"  Low:            {summary['by_severity']['LOW']}",
            f"  Info:           {summary['by_severity']['INFO']}",
            "",
            "-" * 70,
            "  DETAILED FINDINGS",
            "-" * 70,
            "",
        ]

        for i, finding in enumerate(self.findings, 1):
            lines.extend([
                f"  [{i}] {finding.severity}",
                f"      URL:     {finding.url}",
                f"      Status:  {finding.status_code}",
                f"      Size:    {format_bytes(finding.content_length)}",
                f"      Type:    {finding.content_type}",
                f"      Evidence: {finding.evidence}",
                f"      Time:    {finding.timestamp}",
                "",
            ])

        lines.extend([
            "-" * 70,
            "  Generated by RootX-BackupHunter v1.0.0",
            "  © 2026 RootX Security",
            "=" * 70,
        ])

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path

    def _get_summary(self) -> Dict[str, Any]:
        """Get summary statistics"""
        by_severity = {
            "CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0,
        }

        for finding in self.findings:
            if finding.severity in by_severity:
                by_severity[finding.severity] += 1

        return {
            "total_findings": len(self.findings),
            "by_severity": by_severity,
            "target": self.target,
            "timestamp": self.timestamp,
        }

    def generate_bug_bounty_report(self, 
                                    output_path: Path,
                                    platform: str = "hackerone") -> Path:
        """Generate bug bounty specific report"""

        if platform.lower() == "hackerone":
            return self._generate_hackerone_report(output_path)
        elif platform.lower() == "bugcrowd":
            return self._generate_bugcrowd_report(output_path)
        else:
            return self._generate_generic_bb_report(output_path)

    def _generate_hackerone_report(self, output_path: Path) -> Path:
        """Generate HackerOne formatted report"""

        findings_md = ""
        for finding in self.findings:
            cvss_score = {"CRITICAL": 9.5, "HIGH": 8.0, "MEDIUM": 5.5, "LOW": 3.0}.get(finding.severity, 5.0)
            findings_md += f"""
### {finding.severity}: Backup File Exposed - {finding.url}

**CVSS Score:** {cvss_score}

**Description:**
A backup file was discovered at `{finding.url}` during automated scanning. This file may contain sensitive information including database dumps, configuration files, or source code.

**Evidence:**
- Status Code: {finding.status_code}
- Content Length: {format_bytes(finding.content_length)}
- Content Type: {finding.content_type}
- Evidence: {finding.evidence}

**Impact:**
Exposed backup files can lead to:
- Information Disclosure
- Source Code Exposure
- Database Credential Leakage
- Full Application Compromise

**Remediation:**
1. Remove backup files from production servers
2. Store backups in secure, non-public locations
3. Implement access controls for backup storage
4. Use `.htaccess` or web server config to deny access to backup files
5. Regularly audit for exposed backup files

---
"""

        report = f"""# Backup File Exposure - {self.target}

## Summary
Multiple backup files were discovered on the target server during security assessment. These files may contain sensitive information that could lead to information disclosure or further compromise.

## Findings
{findings_md}

## Tools Used
- RootX-BackupHunter v1.0.0
- Custom security assessment methodology

## Timeline
- Discovery: {self.timestamp}
- Report Generated: {self.timestamp}

## References
- OWASP: Information Disclosure
- CWE-530: Exposure of Backup File to an Unauthorized Control Sphere
"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)

        return output_path

    def _generate_bugcrowd_report(self, output_path: Path) -> Path:
        """Generate Bugcrowd formatted report"""
        # Similar structure with Bugcrowd-specific formatting
        return self._generate_generic_bb_report(output_path)

    def _generate_generic_bb_report(self, output_path: Path) -> Path:
        """Generate generic bug bounty report"""
        return self._generate_markdown(output_path)
