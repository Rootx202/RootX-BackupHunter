"""
Setup script for RootX-BackupHunter
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    requirements = [
        line.strip() 
        for line in requirements_path.read_text().splitlines() 
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="rootx-backup-hunter",
    version="1.0.0",
    author="RootX | Bashar AL-Khamousi",
    author_email="bashar@rootx.dev",
    description="Advanced Backup File Discovery Tool for Bug Bounty & Security Research",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Rootx202/RootX-BackupHunter",
    packages=find_packages(),
    package_data={
        "backup_hunter": ["wordlists/*.txt"],
    },
    include_package_data=True,
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "backup-hunter=backup_hunter.cli:main",
            "rootx-backup-hunter=backup_hunter.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "Topic :: Internet :: WWW/HTTP",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    keywords="security, bug-bounty, backup, pentesting, reconnaissance, osint, rootx",
    project_urls={
        "Bug Reports": "https://github.com/Rootx202/RootX-BackupHunter/issues",
        "Source": "https://github.com/Rootx202/RootX-BackupHunter",
        "Documentation": "https://github.com/Rootx202/RootX-BackupHunter/wiki",
    },
)
