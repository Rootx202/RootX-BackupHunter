# Installation Guide

## System Requirements

- Python 3.8 or higher
- pip package manager
- 2GB RAM minimum
- Internet connection

## Installation Methods

### Method 1: From Source (Recommended)

```bash
git clone https://github.com/Rootx202/RootX-BackupHunter.git
cd RootX-BackupHunter
python -m venv venv
.\venv\Scripts\activate  #for windows
source venv/bin/activate  #for linux
pip install -r requirements.txt
```

### Method 3: Docker

```bash
docker pull rootx/backup-hunter:latest
```

## Verification

```bash
backup-hunter --version
```

### Permission Denied

If you encounter permission issues, use the `--user` flag:

```bash
pip install --user -r requirements.txt
```

### Module Not Found

```bash
pip install --upgrade pip
pip install -r requirements.txt
```
