# Contributing to RootX-BackupHunter

Thank you for your interest in contributing! We welcome contributions from the community.

## How to Contribute

### Reporting Bugs

- Use the GitHub Issues tab
- Include steps to reproduce
- Include error messages and logs
- Include your environment details

### Suggesting Features

- Open a GitHub Issue with the "feature request" label
- Describe the feature and its use case
- Explain why it would be valuable

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest tests/`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Development Setup

```bash
git clone https://github.com/Rootx202/RootX-BackupHunter.git
cd RootX-BackupHunter
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e ".[dev]"
```

## Code Style

- Follow PEP 8
- Use Black for formatting
- Use meaningful variable names
- Add docstrings to functions

## Testing

```bash
pytest tests/
pytest tests/ --cov=backup_hunter
```

## Wordlist Contributions

We welcome new wordlist entries! Please:
- Ensure entries are relevant
- Avoid duplicates
- Include comments for context

## Code of Conduct

- Be respectful
- Be constructive
- Help others learn

## Questions?

Join our Telegram: [@rootx.202](https://t.me/rootx.202)
