import sys

# RootX-BackupHunter
# Advanced Backup File Discovery Tool for Bug Bounty & Security Research

# Ensure UTF-8 output for Windows consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except (AttributeError, Exception):
        pass

from backup_hunter.cli import main

if __name__ == "__main__":
    main()
