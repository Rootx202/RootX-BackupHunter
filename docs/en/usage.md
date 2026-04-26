# Usage Guide

## Basic Scanning

### Single Target

```bash
python backup_hunter.py -u https://example.com
```

### Multi-Target Scanning

Scan multiple targets from a file:

```bash
python backup_hunter.py -L targets.txt
```

### Multiple Output Formats

```bash
# JSON
python backup_hunter.py -u https://example.com -o report.json

# HTML Dashboard
python backup_hunter.py -u https://example.com -o report.html -f html

# CSV
python backup_hunter.py -u https://example.com -o report.csv -f csv
```

## Advanced Discovery

### Recursive Scanning

Automatically scan discovered directories:

```bash
python backup_hunter.py -u https://example.com -r
```

### Deep Content Analysis

Verify file types using magic numbers to reduce false positives:

```bash
python backup_hunter.py -u https://example.com -da
```

### Secret Extraction

Automatically extract API keys and secrets (AWS, Google, DB Passwords) from found files:

```bash
python backup_hunter.py -u https://example.com -es
```

### Real-time Web Dashboard

Monitor progress and findings via a modern web interface:

```bash
python backup_hunter.py -u https://example.com -db
```

## Advanced Configuration

### High Performance

```bash
python backup_hunter.py -u https://example.com -t 200 -T 5
```

### Stealth Mode

```bash
# Using integrated stealth mode
python backup_hunter.py -u https://example.com -sl -ra

# Manual stealth configuration
python backup_hunter.py -u https://example.com \
  -p http://127.0.0.1:8080 \
  -d 1.5 \
  -a "Mozilla/5.0 ..."
```

## Bug Bounty Mode

### HackerOne Report

```bash
python backup_hunter.py -u https://example.com \
  -b \
  -bp hackerone \
  -o report.md
```

## Maintenance

### Update Wordlists

Keep your wordlists up-to-date with the official repository:

```bash
python backup_hunter.py -up
```

## Docker Usage

```bash
docker run -it rootx/backup-hunter -u https://example.com
```
