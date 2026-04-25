# Installation Guide

## System Requirements

- Python 3.8 or higher
- pip package manager
- 2GB RAM minimum
- Internet connection

## Installation Methods

### Method 1: pip (Recommended)

```bash
pip install rootx-backup-hunter
```

### Method 2: From Source

```bash
git clone https://github.com/Rootx202/RootX-BackupHunter.git
cd RootX-BackupHunter
pip install -e .
```

### Method 3: Docker

```bash
docker pull rootx/backup-hunter:latest
```

## Verification

```bash
backup-hunter --version
```

## Troubleshooting

### Permission Denied

```bash
pip install --user rootx-backup-hunter
```

### Module Not Found

```bash
pip install --upgrade pip
pip install -r requirements.txt
```
