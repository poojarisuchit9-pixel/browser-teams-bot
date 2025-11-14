# Contributing to Teams Interview Bot

Thank you for considering contributing to the Teams Interview Bot project! This document provides guidelines for contributions.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Remember this is an open-source project

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version)
   - Relevant log excerpts

### Suggesting Features

1. Check if the feature has been suggested
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Potential implementation approach
   - Any concerns or drawbacks

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Commit with clear messages
7. Push to your fork
8. Open a Pull Request

### Coding Standards

- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and small
- Write clear, self-documenting code

### Testing

- Add tests for new features
- Ensure existing tests pass
- Run: `pytest tests/`

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/browser-teams-bot.git
cd browser-teams-bot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies including dev tools
pip install -r requirements.txt
pip install pytest pytest-asyncio black flake8

# Install pre-commit hooks (optional)
pip install pre-commit
pre-commit install
```

## Areas for Contribution

We welcome contributions in these areas:

1. **Browser Automation**: Improve Teams interaction reliability
2. **Audio Processing**: Better audio capture methods
3. **Transcription**: Support for more services (Azure, Deepgram, etc.)
4. **LLM Integration**: Additional providers, better prompts
5. **Database**: MongoDB, PostgreSQL support
6. **Testing**: Unit tests, integration tests
7. **Documentation**: Tutorials, examples, translations
8. **Error Handling**: Better recovery mechanisms
9. **UI**: Web interface for configuration and monitoring
10. **Performance**: Optimization and efficiency improvements

## Commit Message Format

Use clear, descriptive commit messages:

```
feat: Add support for Azure transcription service
fix: Resolve audio recording timeout issue
docs: Update setup guide for macOS
test: Add tests for interview manager
refactor: Simplify bot login flow
```

## Questions?

Feel free to open an issue with the "question" label or start a discussion.

Thank you for contributing! 🎉
