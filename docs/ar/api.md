# توثيق API

## Python API

### الاستخدام الأساسي

```python
import asyncio
from backup_hunter.config import HunterConfig
from backup_hunter.scanner import AsyncScanner
from backup_hunter.reporter import ReportGenerator

async def scan_target(url):
    config = HunterConfig(
        target=url,
        threads=50,
        timeout=10,
    )

    scanner = AsyncScanner(config)
    findings = await scanner.run(smart_mode=True)

    return findings

# تشغيل الفحص
findings = asyncio.run(scan_target("https://example.com"))

# توليد التقرير
reporter = ReportGenerator(findings, "https://example.com")
reporter.generate(Path("report.json"), "json")
```

### خيارات الإعداد

```python
from backup_hunter.config import HunterConfig

config = HunterConfig(
    target="https://example.com",
    threads=100,           # عدد الخيوط المتزامنة
    timeout=10,            # مهلة الطلب
    delay=0.5,             # التأخير بين الطلبات
    proxy="http://proxy:8080",
    user_agent="Custom Agent",
    follow_redirects=False,
    verify_ssl=False,
    status_codes=[200, 301, 302, 403],
    output_format="json",
)
```

### Callbacks مخصصة

```python
async def main():
    config = HunterConfig(target="https://example.com")
    scanner = AsyncScanner(config)

    def on_finding(finding):
        print(f"Found: {finding.url}")

    scanner.add_callback(on_finding)
    findings = await scanner.run()
```
