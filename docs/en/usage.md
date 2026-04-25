# Usage Guide

## Basic Scanning

### Single Target

```bash
backup-hunter -u https://example.com
```

### Multiple Output Formats

```bash
# JSON
backup-hunter -u https://example.com -o report.json

# HTML Dashboard
backup-hunter -u https://example.com -o report.html -f html

# CSV
backup-hunter -u https://example.com -o report.csv -f csv
```

## Advanced Scanning

### High Performance

```bash
backup-hunter -u https://example.com -t 200 --timeout 5
```

### Stealth Mode

```bash
backup-hunter -u https://example.com \
  --proxy http://127.0.0.1:8080 \
  --delay 1.5 \
  --user-agent "Mozilla/5.0 ..."
```

### Smart Detection

```bash
backup-hunter -u https://example.com --smart
```

## Bug Bounty Mode

### HackerOne Report

```bash
backup-hunter -u https://example.com \
  --bug-bounty \
  --bb-platform hackerone \
  -o report.md
```

## Custom Wordlists

```bash
backup-hunter -u https://example.com -w custom.txt
```

## Docker Usage

```bash
docker run -it rootx/backup-hunter -u https://example.com
```
