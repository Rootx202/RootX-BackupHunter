# دليل الاستخدام

## الفحص الأساسي

### هدف واحد

```bash
backup-hunter -u https://example.com
```

### صيغ الإخراج المتعددة

```bash
# JSON
backup-hunter -u https://example.com -o report.json

# لوحة HTML تفاعلية
backup-hunter -u https://example.com -o report.html -f html

# CSV
backup-hunter -u https://example.com -o report.csv -f csv
```

## الفحص المتقدم

### أداء عالي

```bash
backup-hunter -u https://example.com -t 200 --timeout 5
```

### وضع التخفي

```bash
backup-hunter -u https://example.com \
  --proxy http://127.0.0.1:8080 \
  --delay 1.5 \
  --user-agent "Mozilla/5.0 ..."
```

### الكشف الذكي

```bash
backup-hunter -u https://example.com --smart
```

## وضع Bug Bounty

### تقرير HackerOne

```bash
backup-hunter -u https://example.com \
  --bug-bounty \
  --bb-platform hackerone \
  -o report.md
```

## قوائم الكلمات المخصصة

```bash
backup-hunter -u https://example.com -w custom.txt
```

## استخدام Docker

```bash
docker run -it rootx/backup-hunter -u https://example.com
```
