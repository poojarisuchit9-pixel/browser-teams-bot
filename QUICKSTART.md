# Quick Start Guide

Get started with Teams Interview Bot in 5 minutes!

## TL;DR

```bash
# 1. Setup
./scripts/setup.sh  # or scripts\setup.bat on Windows

# 2. Configure
nano .env  # Add your Teams email and password

# 3. Run
python main.py
```

## Detailed Quick Start

### 1. Install (2 minutes)

**Linux/Mac:**
```bash
git clone <repository-url>
cd browser-teams-bot
./scripts/setup.sh
```

**Windows:**
```batch
git clone <repository-url>
cd browser-teams-bot
scripts\setup.bat
```

### 2. Configure (2 minutes)

Edit `.env` file:

```bash
# Required
TEAMS_EMAIL=your.email@company.com
TEAMS_PASSWORD=your_password
MEETING_LINK=https://teams.microsoft.com/l/meetup-join/...

# Optional (for AI follow-ups)
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Run (1 minute)

```bash
# Activate environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Run bot
python main.py
```

## What Happens

1. ✅ Bot logs into Teams
2. ✅ Joins your meeting
3. ✅ Starts recording
4. ✅ Asks interview questions from `config/questions.json`
5. ✅ Waits for responses
6. ✅ (Optional) Generates AI follow-up questions
7. ✅ Transcribes the audio
8. ✅ Saves everything to database and files
9. ✅ Leaves meeting

## Output Files

After running, you'll find:

```
data/
├── recordings/
│   └── interview_20240115_143022_abc123.wav
├── transcripts/
│   ├── transcript_20240115_143022_abc123.json
│   └── transcript_20240115_143022_abc123.txt
├── reports/
│   └── summary_20240115_143022_abc123.txt
└── interviews.db  (SQLite database)

logs/
└── bot.log
```

## Customization

### Change Interview Questions

Edit `config/questions.json`:

```json
{
  "questions": [
    {
      "id": "q1",
      "question": "Your custom question here",
      "time_limit_seconds": 180
    }
  ]
}
```

### Use Different Whisper Model

In `.env`:
```bash
WHISPER_MODEL=small  # Options: tiny, base, small, medium, large
```

Bigger = More accurate but slower

### Disable Follow-up Questions

In `.env`:
```bash
ENABLE_FOLLOW_UP_QUESTIONS=false
```

### Run in Headless Mode (Production)

In `.env`:
```bash
HEADLESS_MODE=true
```

## First Time Tips

1. **Test with yourself first**: Create a meeting, join from another device, run the bot
2. **Watch it run**: Keep `HEADLESS_MODE=false` to see what's happening
3. **Check logs**: `tail -f logs/bot.log` to monitor in real-time
4. **Small model first**: Use `WHISPER_MODEL=tiny` for fast testing
5. **Get API keys later**: Bot works without LLM, just no AI follow-ups

## Troubleshooting

**Login fails?**
- Check credentials in `.env`
- Disable 2FA temporarily or complete MFA manually when prompted

**No audio recorded?**
- Run `python main.py --list-devices`
- May need virtual audio cable for system audio

**Transcription slow?**
- Use smaller model: `WHISPER_MODEL=tiny`
- Or disable and do later: skip transcription step

**Questions not sending?**
- Check `config/questions.json` format
- Look for errors in `logs/bot.log`

## Next Steps

1. Read full [README.md](README.md) for detailed documentation
2. Check [SETUP_GUIDE.md](SETUP_GUIDE.md) for advanced setup
3. Review [LICENSE](LICENSE) for legal requirements
4. Customize for your needs!

## Need Help?

- 📖 Full docs: [README.md](README.md)
- 🔧 Setup issues: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- 🐛 Report bugs: GitHub Issues
- 💬 Questions: GitHub Discussions

---

**Happy Interviewing! 🎉**

Remember: Always get consent before recording!
