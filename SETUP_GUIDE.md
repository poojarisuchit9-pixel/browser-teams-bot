# Setup Guide - Teams Interview Bot

This guide provides detailed step-by-step instructions for setting up the Teams Interview Bot.

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.8 or higher installed
- [ ] Git installed (to clone the repository)
- [ ] Microsoft Teams account with login credentials
- [ ] Meeting link or ability to schedule a Teams meeting
- [ ] (Optional) Anthropic API key for Claude
- [ ] (Optional) OpenAI API key for GPT
- [ ] Administrator access to install software
- [ ] At least 5GB free disk space

## Step-by-Step Setup

### 1. Install Python

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer and **check "Add Python to PATH"**
3. Verify: `python --version`

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

#### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.11
```

### 2. Clone the Repository

```bash
git clone <repository-url>
cd browser-teams-bot
```

### 3. Run Setup Script

#### Linux/Mac
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

#### Windows
```batch
scripts\setup.bat
```

This script will:
- Create a virtual environment
- Install all Python dependencies
- Install Playwright browsers
- Create necessary directories
- Copy `.env.example` to `.env`

### 4. Configure Environment Variables

Edit the `.env` file with your actual credentials:

```bash
# Use your favorite text editor
nano .env        # Linux/Mac
notepad .env     # Windows
```

**Required Settings:**
```bash
TEAMS_EMAIL=your.email@company.com
TEAMS_PASSWORD=YourSecurePassword123
MEETING_LINK=https://teams.microsoft.com/l/meetup-join/...
```

**Optional but Recommended:**
```bash
# For AI-powered follow-up questions
ANTHROPIC_API_KEY=sk-ant-...
# or
OPENAI_API_KEY=sk-...

# Transcription model (tiny is fastest, large is most accurate)
WHISPER_MODEL=base
```

### 5. Configure Interview Questions

Edit `config/questions.json` with your actual interview questions:

```bash
nano config/questions.json
```

Example question format:
```json
{
  "id": "q1",
  "category": "technical",
  "question": "Tell me about your experience with Python",
  "time_limit_seconds": 180,
  "follow_up_enabled": true,
  "keywords_to_probe": ["frameworks", "projects", "challenges"]
}
```

### 6. Test Audio Devices

List available audio input devices:

```bash
python main.py --list-devices
```

**Important**: For system audio capture, you may need to install virtual audio cables:

#### Windows
1. Download [VB-Cable](https://vb-audio.com/Cable/)
2. Install and restart
3. Set VB-Cable as default playback device
4. Set VB-Cable as recording device in bot config

#### Linux (PulseAudio)
```bash
# Install PulseAudio
sudo apt install pulseaudio pavucontrol

# Load loopback module
pactl load-module module-loopback
```

#### macOS
1. Install [BlackHole](https://github.com/ExistentialAudio/BlackHole)
2. Create Multi-Output Device in Audio MIDI Setup
3. Configure bot to use BlackHole as input

### 7. First Test Run

#### Option 1: Dry Run (Without Joining Meeting)

Edit `.env` temporarily:
```bash
# Comment out meeting link to test login only
# MEETING_LINK=
```

Run:
```bash
python main.py
```

This will:
- Test Teams login
- Verify credentials
- Check browser automation

#### Option 2: Full Test Run

Schedule a test meeting with yourself:
1. Create a Teams meeting
2. Copy the meeting link
3. Add to `.env`
4. Run: `python main.py`

### 8. Verify Setup

After running, check:

- [ ] `logs/bot.log` exists and contains logs
- [ ] `data/recordings/` contains .wav file
- [ ] `data/transcripts/` contains transcript JSON
- [ ] `data/interviews.db` database created
- [ ] No error messages in console

## Common Setup Issues

### Issue: "Python not found"

**Solution**:
```bash
# Add Python to PATH
# Windows: Edit Environment Variables
# Linux/Mac: Add to ~/.bashrc or ~/.zshrc
export PATH="/usr/local/bin/python3:$PATH"
```

### Issue: "playwright install failed"

**Solution**:
```bash
# Install system dependencies (Linux)
sudo apt install libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 \
  libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 \
  libxfixes3 libxrandr2 libgbm1 libasound2

# Retry installation
playwright install chromium
```

### Issue: "ModuleNotFoundError"

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Can't record audio"

**Solution**:
- Install virtual audio cable (see Step 6)
- Check device permissions
- Run `python main.py --list-devices`
- Update device index in config

### Issue: "Whisper model download fails"

**Solution**:
```bash
# Manually download model
python -c "import whisper; whisper.load_model('base')"

# Or use smaller model
# In .env: WHISPER_MODEL=tiny
```

## Next Steps

Once setup is complete:

1. **Test with a practice interview**
   - Schedule a meeting with a colleague
   - Run the bot
   - Review transcripts and recordings

2. **Customize questions**
   - Add your specific interview questions
   - Test follow-up question generation

3. **Configure production settings**
   - Set `HEADLESS_MODE=true` for production
   - Configure error notifications
   - Set up backup strategy

4. **Security hardening**
   - Encrypt `.env` file
   - Set up database encryption
   - Configure access controls

## Getting API Keys

### Anthropic Claude API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Navigate to API Keys
4. Create new key
5. Copy to `.env`: `ANTHROPIC_API_KEY=sk-ant-...`

### OpenAI API Key

1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign up or log in
3. Navigate to API keys
4. Create new secret key
5. Copy to `.env`: `OPENAI_API_KEY=sk-...`

## Support

If you encounter issues:

1. Check `logs/bot.log` for detailed error messages
2. Review the [README.md](README.md) Troubleshooting section
3. Open a GitHub issue with:
   - Error message
   - Log excerpts
   - System information
   - Steps to reproduce

---

**You're all set! Run `python main.py` to start your first interview bot session.**
