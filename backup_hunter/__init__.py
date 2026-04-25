"""
RootX-BackupHunter
Advanced Backup File Discovery Tool for Bug Bounty & Security Research

Author: RootX | Bashar AL-Khamousi (Rootx202)
Version: 1.0.0
License: MIT
"""

__version__ = "1.0.0"
__author__ = "RootX | Bashar AL-Khamousi"
__license__ = "MIT"
__title__ = "RootX-BackupHunter"
__description__ = "Advanced Backup File Discovery Tool for Bug Bounty & Security Research"

from .core import BackupHunter, BackupFinding
from .scanner import AsyncScanner
from .wordlist import WordlistManager
from .reporter import ReportGenerator

__all__ = [
    "BackupHunter",
    "BackupFinding", 
    "AsyncScanner",
    "WordlistManager",
    "ReportGenerator",
]
