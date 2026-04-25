<div align="center">

# 🔥 RootX-BackupHunter

**Advanced Backup File Discovery Tool for Bug Bounty & Security Research**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Docker](https://img.shields.io/badge/docker-available-blue.svg)](https://hub.docker.com/r/rootx/backup-hunter)

<p align="center">
  <img src="https://img.shields.io/badge/RootX-Security-red?style=for-the-badge&logo=shield&logoColor=white" alt="RootX Security">
</p>

</div>

---

## 📋 Table of Contents

- [Features](#-features)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Command Line Options](#-command-line-options)
  - [Targeting Options](#targeting-options)
  - [Performance & Timing](#performance--timing)
  - [Request Customization](#request-customization)
  - [Wordlist & Discovery](#wordlist--discovery)
  - [Output & Reporting](#output--reporting)
  - [Stealth & Protection](#stealth--protection)
- [Practical Examples](#-practical-examples)
- [Docker Usage](#-docker-usage)
- [Contributing](#-contributing)
- [Connect with Author](#-connect-with-author)

---

## ✨ Features

- 🚀 **Async Engine**: Blazing fast concurrent scanning using `aiohttp` and `asyncio`.
- 🧠 **Smart Discovery**: Automatically generates thousands of backup variations (e.g., `.bak`, `_old`, `.zip`).
- 📁 **Massive Wordlists**: Includes curated lists for common paths, databases, source code, and archives.
- 🎯 **CMS Detection**: Specialized patterns for WordPress, Joomla, Drupal, Laravel, and Django.
- 🛡️ **Stealth System**: Integrated User-Agent rotation and randomized delays to bypass WAFs.
- 📊 **Rich Output**: Generates beautiful HTML dashboards, JSON, CSV, and Markdown reports.
- 🐛 **Bug Bounty Ready**: One-click generation of professional HackerOne/Bugcrowd reports.

---

## 📦 Installation

### 1. Requirements
Ensure you have **Python 3.8+** installed.

### 2. Install via Clone
```bash
git clone https://github.com/Rootx202/RootX-BackupHunter.git
cd RootX-BackupHunter
python -m venv venv
source venv/bin/activate for linux and macos
venv\Scripts\activate for windows
pip install -r requirements.txt
```

---

## 🚀 Quick Start

Basic scan with default settings:
```bash
python backup_hunter.py -u https://example.com
```

---

## 🛠️ Command Line Options

### Targeting Options
| Option | Description | Example |
|--------|-------------|---------|
| `-u`, `--url` | **(Required)** The target URL to scan. | `-u https://target.com` |
| `--status-codes` | HTTP codes to consider as a "find" (Default: 200, 301, 302, 403). | `--status-codes 200 403` |
| `-m`, `--min-size` | Minimum content length (bytes) to report. | `-m 500` |

### Performance & Timing
| Option | Description | Example |
|--------|-------------|---------|
| `-t`, `--threads` | Number of concurrent requests (Default: 50). | `-t 100` |
| `-T`, `--timeout` | Seconds to wait for each request (Default: 10). | `-T 5` |
| `-d`, `--delay` | Fixed delay (seconds) between requests. | `-d 0.5` |

### Request Customization
| Option | Description | Example |
|--------|-------------|---------|
| `-a`, `--user-agent` | Set a custom User-Agent string. | `-a "MyCustomBot/1.0"` |
| `-p`, `--proxy` | Route traffic through a proxy (HTTP/SOCKS). | `-p http://127.0.0.1:8080` |
| `-l`, `--follow-redirects` | Follow HTTP 3xx redirects. | `-l` |
| `-k`, `--verify-ssl` | Enable SSL certificate verification. | `-k` |

### Wordlist & Discovery
| Option | Description | Example |
|--------|-------------|---------|
| `-w`, `--wordlist` | Path to a custom wordlist file. | `-w paths.txt` |
| `-s`, `--smart` | **(Default)** Enable smart variation generation. | `-s` |
| `-ns`, `--no-smart` | Disable smart mode (only scan wordlist). | `-ns` |

### Output & Reporting
| Option | Description | Example |
|--------|-------------|---------|
| `-o`, `--output` | Save results to a specific file. | `-o results.json` |
| `-f`, `--format` | Output format (`json`, `csv`, `html`, `md`, `txt`). | `-f html` |
| `-b`, `--bug-bounty` | Generate a professional bug bounty report. | `-b` |
| `-bp`, `--bb-platform` | Platform format (`hackerone`, `bugcrowd`). | `-bp hackerone` |
| `-v`, `--verbose` | Enable detailed output for every request. | `-v` |
| `-nb`, `--no-banner` | Hide the startup ASCII art banner. | `-nb` |

### Stealth & Protection
| Option | Description | Example |
|--------|-------------|---------|
| `-ra`, `--random-agent` | Rotate User-Agent for every single request. | `-ra` |
| `-sl`, `--stealth` | **Stealth Mode**: Enables random UA + random delays + low threads. | `-sl` |

---

## 💡 Practical Examples

### 1. High Speed Recon
Scan with 200 threads and save results to an interactive HTML dashboard:
```bash
python backup_hunter.py -u https://example.com -t 200 -f html -o dashboard.html
```

### 2. Stealthy Evasion
Bypass WAFs and rate limits using Stealth Mode and random User-Agents:
```bash
python backup_hunter.py -u https://example.com -sl -ra
```

### 3. Bug Bounty Hunting
Generate a HackerOne-ready report for found backup files:
```bash
python backup_hunter.py -u https://example.com -b -bp hackerone -o report.md
```

### 4. Custom Wordlist Scan
Only scan specific paths from your own file without smart variations:
```bash
python backup_hunter.py -u https://example.com -w my_paths.txt -ns
```

### 5. Proxy & Burp Suite Integration
Route all scanning traffic through Burp Suite for manual analysis:
```bash
python backup_hunter.py -u https://example.com -p http://127.0.0.1:8080 -k
```

---

## 🐳 Docker Usage

Build the image:
```bash
docker build -t rootx/backup-hunter .
```

Run a scan:
```bash
docker run -it --rm rootx/backup-hunter -u https://example.com
```

---

## 🤝 Contributing

We welcome contributions! Please feel free to:
1. Fork the project.
2. Create your feature branch.
3. Commit your changes.
4. Push to the branch.
5. Open a Pull Request.

---

## 🔗 Connect with Author

<div align="center">
  <a href="https://github.com/Rootx202"><img src="https://img.shields.io/badge/GitHub-Rootx202-181717?style=for-the-badge&logo=github"></a>
  <a href="https://t.me/rootx.202"><img src="https://img.shields.io/badge/Telegram-rootx.202-2CA5E0?style=for-the-badge&logo=telegram"></a>
  <a href="https://tiktok.com/@rootx.202"><img src="https://img.shields.io/badge/TikTok-@rootx.202-000000?style=for-the-badge&logo=tiktok"></a>
  <a href="https://tiktok.com/@redteam.academy"><img src="https://img.shields.io/badge/TikTok-@redteam.academy-000000?style=for-the-badge&logo=tiktok"></a>
</div>

---

<div align="center">

**Made with 🔥 by RootX Security | Bashar AL-Khamousi**

⭐ Star this repository if you find it helpful!

</div>
