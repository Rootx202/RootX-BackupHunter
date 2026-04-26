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
- 📊 **Real-time Dashboard**: Monitor scan progress and findings via a modern web interface.
- 🔍 **Deep Analysis**: Verifies file magic numbers and extracts secrets (API keys, passwords) automatically.
- 🔄 **Recursive Scanning**: Automatically scans subdirectories discovered during the process.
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
source venv/bin/activate  #for linux
.\venv\Scripts\activate   #for windows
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
| `-u`, `--url` | The target URL to scan (Base URL). | `-u https://target.com` |
| `-L`, `--list` | File containing a list of target URLs (one per line). | `-L targets.txt` |
| `-c`, `--status-codes` | HTTP codes to consider as a "find" (Default: 200, 301, 302, 403). | `-c 200 403` |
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
| `--fr`, `--follow-redirects` | Follow HTTP 3xx redirects. | `--fr` |
| `-k`, `--verify-ssl` | Enable SSL certificate verification. | `-k` |

### Wordlist & Discovery
| Option | Description | Example |
|--------|-------------|---------|
| `-w`, `--wordlist` | Path to a custom wordlist file. | `-w paths.txt` |
| `-s`, `--smart` | **(Default)** Enable smart variation generation. | `-s` |
| `-ns`, `--no-smart` | Disable smart mode (only scan wordlist). | `-ns` |

### Advanced Options
| Option | Description | Example |
|--------|-------------|---------|
| `-r`, `--recursive` | Enable recursive scanning when directories are found. | `-r` |
| `-da`, `--deep-analysis` | Verify file types using magic numbers to reduce false positives. | `-da` |
| `-es`, `--extract-secrets` | Automatically extract API keys and secrets (AWS, Google, etc). | `-es` |
| `-db`, `--dashboard` | Launch a real-time web dashboard (http://127.0.0.1:8000). | `-db` |
| `-up`, `--update` | Update wordlists from the official GitHub repository. | `-up` |

### Output & Reporting
| Option | Description | Example |
|--------|-------------|---------|
| `-o`, `--output` | Save results to a specific file. | `-o results.json` |
| `-f`, `--format` | Output format (`json`, `csv`, `html`, `md`, `txt`). | `-f html` |
| `-b`, `--bug-bounty` | Generate a professional bug bounty report. | `-b` |
| `-bp`, `--bb-platform` | Platform format (`hackerone`, `bugcrowd`). | `-bp hackerone` |
| `-v`, `--verbose` | Enable detailed output for every request. | `-v` |
| `-V`, `--version` | Show tool version information. | `-V` |
| `-nb`, `--no-banner` | Hide the startup ASCII art banner. | `-nb` |

### Stealth & Protection
| Option | Description | Example |
|--------|-------------|---------|
| `-ra`, `--random-agent` | Rotate User-Agent for every single request. | `-ra` |
| `-sl`, `--stealth` | **Stealth Mode**: Enables random UA + random delays + jitter. | `-sl` |

---

## 💡 Practical Examples

### 1. Professional Bug Bounty Workflow
Scan a target with deep analysis, secret extraction, and recursive scanning, all monitored via the live dashboard:
```bash
python backup_hunter.py -u https://example.com -r -da -es -db
```

### 2. Multi-Target Mass Recon
Scan a list of domains and save individual reports for each target:
```bash
python backup_hunter.py -L targets.txt -o reports/
```

### 3. Stealthy Evasion (WAF Bypass)
Use stealth mode with randomized delays and random User-Agents:
```bash
python backup_hunter.py -u https://example.com -sl -ra
```

### 4. Custom Filtered Scan
Find files larger than 1MB with specific status codes:
```bash
python backup_hunter.py -u https://example.com -m 1048576 -c 200
```

---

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
