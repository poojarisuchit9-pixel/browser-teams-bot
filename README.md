# Teams Interview Bot with Transcription

A comprehensive, production-ready automation tool for conducting interviews via Microsoft Teams with real-time transcription, LLM-powered follow-up questions, and detailed reporting.

## ⚠️ Important Legal Disclaimer

**This software is intended for EDUCATIONAL and AUTHORIZED USE ONLY.**

- ✅ You MUST obtain explicit consent from all participants before recording any meeting
- ✅ You MUST comply with all local, state, and federal laws regarding recording and data privacy
- ✅ You MUST have proper authorization to use this software in your organization
- ❌ DO NOT use this software to violate privacy rights or Microsoft Teams Terms of Service
- ❌ DO NOT use this for unauthorized surveillance or data collection

**By using this software, you accept full responsibility for ensuring legal and ethical use.**

---

## 🌟 Features

### 1. Browser Automation
- ✅ Automated login to Microsoft Teams (username/password)
- ✅ MFA support (manual completion with wait time)
- ✅ Automatic meeting joining from meeting links
- ✅ Persistent session management
- ✅ Graceful error handling and recovery

### 2. Interview Management
- ✅ Load questions from structured JSON files
- ✅ Automated question delivery via chat
- ✅ Configurable timing and pauses
- ✅ LLM-powered dynamic follow-up questions (Claude/GPT)
- ✅ Category-based question organization
- ✅ Introduction and closing messages

### 3. Audio Recording & Transcription
- ✅ Real-time audio recording during meetings
- ✅ High-quality WAV format support
- ✅ OpenAI Whisper integration for transcription
- ✅ Word-level timestamps
- ✅ Speaker diarization support
- ✅ Multiple transcription service options

### 4. Intelligent Follow-Up Questions
- ✅ Claude (Anthropic) integration
- ✅ OpenAI GPT integration
- ✅ Context-aware question generation
- ✅ Keyword-based probing
- ✅ Configurable follow-up limits

### 5. Data Storage & Reporting
- ✅ SQLite database for structured storage
- ✅ JSON export of all interview data
- ✅ Transcript archives (JSON + plain text)
- ✅ Automated interview summaries via LLM
- ✅ Session metadata tracking

### 6. Configuration & Security
- ✅ Environment variable support (.env)
- ✅ YAML configuration files
- ✅ Secure credential handling
- ✅ Comprehensive logging
- ✅ Audit trails

---

## 📋 Table of Contents

- [Requirements](#-requirements)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Advanced Features](#-advanced-features)
- [Troubleshooting](#-troubleshooting)
- [Development](#-development)
- [FAQ](#-faq)

---

## 🔧 Requirements

### System Requirements
- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended for Whisper transcription)
- **Disk Space**: 5GB free space (for models and recordings)

### Required Accounts/API Keys
- Microsoft Teams account with meeting access
- (Optional) Anthropic API key for Claude
- (Optional) OpenAI API key for GPT
- (Optional) Azure Cognitive Services key

---

## 🚀 Installation

### Linux/Mac

```bash
# Clone the repository
git clone <repository-url>
cd browser-teams-bot

# Run setup script
chmod +x scripts/setup.sh
./scripts/setup.sh

# The script will:
# - Create a virtual environment
# - Install all dependencies
# - Install Playwright browsers
# - Create necessary directories
# - Copy .env.example to .env
```

### Windows

```batch
# Clone the repository
git clone <repository-url>
cd browser-teams-bot

# Run setup script
scripts\setup.bat

# The script will:
# - Create a virtual environment
# - Install all dependencies
# - Install Playwright browsers
# - Create necessary directories
# - Copy .env.example to .env
```

### Manual Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Create directories
mkdir -p data/{recordings,transcripts,reports,backups} logs

# Copy environment template
cp .env.example .env
```

---

## ⚙️ Configuration

### 1. Environment Variables (.env)

Edit the `.env` file with your credentials:

```bash
# Microsoft Teams Credentials
TEAMS_EMAIL=your_email@company.com
TEAMS_PASSWORD=your_password_here

# Meeting Configuration
MEETING_LINK=https://teams.microsoft.com/l/meetup-join/...

# LLM Configuration (choose one or both)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# Transcription Service
TRANSCRIPTION_SERVICE=whisper
WHISPER_MODEL=base  # Options: tiny, base, small, medium, large

# Database
DB_TYPE=sqlite
DB_PATH=./data/interviews.db
```

### 2. Interview Questions (config/questions.json)

Customize your interview questions:

```json
{
  "interview_metadata": {
    "position": "Senior Software Engineer",
    "duration_minutes": 45
  },
  "questions": [
    {
      "id": "q1",
      "category": "technical",
      "question": "Describe your experience with distributed systems",
      "time_limit_seconds": 180,
      "follow_up_enabled": true,
      "keywords_to_probe": ["architecture", "scale", "challenges"]
    }
  ]
}
```

### 3. System Configuration (config/config.yaml)

Advanced settings for browser, audio, and transcription:

```yaml
browser:
  headless: false  # Set to true for production
  timeout: 30000

audio:
  recording:
    sample_rate: 16000
    channels: 1

transcription:
  real_time: true
  speaker_diarization: true
```

---

## 🎯 Usage

### Basic Usage

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Run the bot
python main.py
```

### Advanced Options

```bash
# List available audio devices
python main.py --list-devices

# Use custom config file
python main.py --config path/to/config.yaml

# Use custom environment file
python main.py --env path/to/.env
```

### Quick Run (Linux/Mac)

```bash
./scripts/run.sh
```

---

## 📁 Project Structure

```
browser-teams-bot/
├── main.py                    # Main entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── LICENSE                   # License and disclaimer
├── README.md                 # This file
│
├── config/
│   ├── config.yaml           # System configuration
│   └── questions.json        # Interview questions
│
├── src/
│   ├── __init__.py
│   │
│   ├── config/               # Configuration management
│   │   ├── __init__.py
│   │   └── config_manager.py
│   │
│   ├── bot/                  # Browser automation
│   │   ├── __init__.py
│   │   └── teams_bot.py
│   │
│   ├── audio/                # Audio recording
│   │   ├── __init__.py
│   │   └── recorder.py
│   │
│   ├── transcription/        # Transcription service
│   │   ├── __init__.py
│   │   └── transcriber.py
│   │
│   ├── interview/            # Interview management
│   │   ├── __init__.py
│   │   ├── interview_manager.py
│   │   └── llm_client.py
│   │
│   └── storage/              # Database & storage
│       ├── __init__.py
│       └── database.py
│
├── scripts/
│   ├── setup.sh              # Linux/Mac setup
│   ├── setup.bat             # Windows setup
│   └── run.sh                # Quick run script
│
├── data/                     # Data directory
│   ├── recordings/           # Audio recordings
│   ├── transcripts/          # Transcriptions
│   ├── reports/              # Interview reports
│   └── backups/              # Database backups
│
├── logs/                     # Application logs
│   └── bot.log
│
└── tests/                    # Test files (future)
```

---

## 🎨 Advanced Features

### 1. Custom Questions

Create custom question sets for different positions:

```bash
cp config/questions.json config/questions_backend.json
# Edit questions_backend.json for backend roles
```

### 2. Multiple LLM Providers

The bot automatically uses Claude if available, falls back to GPT:

```python
# Priority: Anthropic Claude > OpenAI GPT
# Configure both for redundancy
```

### 3. Audio Device Selection

List and select specific audio input devices:

```bash
python main.py --list-devices
# Note the device index, then update config.yaml
```

### 4. Database Queries

Access stored data programmatically:

```python
from src.storage import Database

db = Database(config)
sessions = db.list_sessions(limit=10)
questions = db.get_session_questions(session_id)
```

### 5. Custom Transcription Services

Extend the transcriber for Azure or other services:

```python
# src/transcription/transcriber.py
def _transcribe_with_azure(self, audio_file):
    # Implement Azure Speech Service
    pass
```

---

## 🔍 Troubleshooting

### Common Issues

#### 1. Login Fails

**Problem**: Bot can't log in to Teams

**Solutions**:
- Verify credentials in `.env`
- Check for MFA prompts (bot waits 60 seconds)
- Disable headless mode to see what's happening: `HEADLESS_MODE=false`
- Check if account requires additional verification

#### 2. Can't Join Meeting

**Problem**: Bot joins but gets stuck

**Solutions**:
- Ensure meeting link is correct and active
- Check meeting permissions (public vs. private)
- Verify bot name isn't blocked by organization policy
- Try joining manually first to test

#### 3. No Audio Recording

**Problem**: Recording file is empty or fails

**Solutions**:
- List audio devices: `python main.py --list-devices`
- Install virtual audio cable (VB-Cable on Windows, PulseAudio on Linux)
- Configure loopback recording for system audio
- Check permissions for audio capture

#### 4. Transcription Fails

**Problem**: Whisper fails or produces poor results

**Solutions**:
- Check if enough RAM available (especially for larger models)
- Try smaller model: `WHISPER_MODEL=tiny`
- Ensure audio file is valid WAV format
- Check GPU/CUDA availability for faster processing

#### 5. LLM API Errors

**Problem**: Follow-up questions not working

**Solutions**:
- Verify API keys in `.env`
- Check API quota and billing
- Review error logs in `logs/bot.log`
- Disable follow-ups: `ENABLE_FOLLOW_UP_QUESTIONS=false`

### Debug Mode

Enable detailed logging:

```bash
# In .env
LOG_LEVEL=DEBUG
HEADLESS_MODE=false
```

---

## 🛠️ Development

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Code Style

```bash
# Format code
black src/

# Lint code
flake8 src/
```

### Adding New Features

1. **New Question Types**: Edit `config/questions.json`
2. **New Transcription Services**: Extend `src/transcription/transcriber.py`
3. **New Database Backends**: Extend `src/storage/database.py`
4. **Custom Bot Actions**: Extend `src/bot/teams_bot.py`

---

## ❓ FAQ

### Q: Is this legal to use?

**A**: Only if you have explicit consent from all meeting participants and comply with your local laws. Many jurisdictions require two-party or all-party consent for recording. Consult with legal counsel before use.

### Q: Does this work with all Teams meetings?

**A**: It works with most standard Teams meetings, but may have issues with:
- Meetings requiring special permissions
- Heavily restricted organizational policies
- Lobby/waiting room enabled meetings
- Enterprise accounts with advanced security

### Q: Can this record video?

**A**: Currently, this bot focuses on audio transcription. Video recording would require significant additional complexity and storage.

### Q: How accurate is the transcription?

**A**: Whisper is highly accurate (~95%+) for clear audio in English. Accuracy depends on:
- Audio quality
- Speaker accent and clarity
- Background noise
- Model size (larger = more accurate but slower)

### Q: Can I use this for production interviews?

**A**: With appropriate modifications, yes. Ensure you:
- Have legal authorization and consent
- Implement proper security measures
- Add error handling for production scenarios
- Test thoroughly with your specific Teams setup
- Consider fallback mechanisms

### Q: What about privacy and data security?

**A**: This tool stores recordings and transcripts locally by default. You should:
- Encrypt sensitive data
- Implement access controls
- Comply with GDPR/CCPA if applicable
- Secure your database
- Delete recordings after processing if required

### Q: Can the bot ask questions verbally?

**A**: Currently, the bot sends questions via chat. True voice synthesis would require:
- Text-to-speech integration
- Virtual audio device configuration
- More complex audio routing

This is possible but adds significant complexity.

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**IMPORTANT**: The license includes specific disclaimers about authorized use, legal compliance, and liability limitations. Read carefully before use.

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

## 📧 Support

For issues, questions, or contributions:

- **Issues**: Open a GitHub issue
- **Discussions**: Use GitHub Discussions
- **Security**: Report security issues privately

---

## 🙏 Acknowledgments

- **Playwright**: Browser automation framework
- **OpenAI Whisper**: Speech recognition model
- **Anthropic Claude**: LLM for follow-up questions
- **SQLAlchemy**: Database ORM

---

## 📚 Additional Resources

- [Microsoft Teams API Documentation](https://docs.microsoft.com/en-us/graph/teams-concept-overview)
- [Playwright Documentation](https://playwright.dev/)
- [Whisper Documentation](https://github.com/openai/whisper)
- [Anthropic Claude API](https://docs.anthropic.com/)

---

## 🔄 Changelog

### Version 1.0.0 (Initial Release)
- ✅ Complete browser automation for Teams
- ✅ Audio recording and transcription
- ✅ LLM-powered follow-up questions
- ✅ SQLite database storage
- ✅ Comprehensive logging and reporting
- ✅ Cross-platform support (Windows/Linux/Mac)

---

**Made with ❤️ for ethical and authorized interview automation**
