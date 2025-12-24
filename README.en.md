# Henry - Telegram Speech-to-Text Bot

**[🇩🇪 Deutsche Version](README.md)** | **🇬🇧 English Version**

A Telegram bot that automatically transcribes voice messages to text using OpenAI Whisper.

## Features

- 🎤 **Automatic transcription** of voice messages and audio files
- 🔄 **Retry function** for re-transcribing
- 🌍 **Multilingual** (default: German)
- 🎧 **Channel/Group support** - monitors multiple chats simultaneously
- 🐳 **Docker-ready** with Podman/Docker Compose
- 🧠 **Whisper Medium Model** for accurate results

## Requirements

- Docker or Podman
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Min. 2 GB free storage (for Whisper model)

## Installation

### 1. Clone repository

```bash
git clone https://github.com/B0rbor4d/telegram-stt.git
cd telegram-stt
```

### 2. Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` and add your values:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
WHISPER_MODEL=medium
CHANNEL_IDS=-1234567890
```

**Finding Channel IDs:**
1. Forward a message from the channel to [@userinfobot](https://t.me/userinfobot)
2. The bot will show you the chat ID

### 3. Start bot

**With Podman:**
```bash
podman-compose up -d
```

**With Docker:**
```bash
docker-compose up -d
```

### 4. Add bot to channel/group

**For channels:**
1. Add the bot as administrator
2. Give it "Post Messages" permission

**For groups:**
1. Add the bot to the group
2. Bot doesn't need admin rights

## Usage

### Automatic transcription

Simply send a voice message in the channel/group - the bot will transcribe automatically!

### Manual greeting

If the bot doesn't greet automatically:
```
/start
```

### Retry function

Each transcription has a 🔄 button to retry.

## Model selection

Change `WHISPER_MODEL` in `.env`:

| Model | Accuracy | Speed | RAM |
|-------|----------|-------|-----|
| `tiny` | ⭐⭐ | ⚡⚡⚡⚡ | ~1 GB |
| `small` | ⭐⭐⭐ | ⚡⚡⚡ | ~2 GB |
| `medium` | ⭐⭐⭐⭐ | ⚡⚡ | ~5 GB |
| `large` | ⭐⭐⭐⭐⭐ | ⚡ | ~10 GB |

**Recommendation:** `medium` for best balance between accuracy and speed.

## View logs

```bash
podman-compose logs -f telegram-bot
```

## Troubleshooting

### Bot doesn't respond

1. Check if container is running:
   ```bash
   podman-compose ps
   ```

2. Check logs:
   ```bash
   podman-compose logs telegram-bot
   ```

3. Verify bot token:
   ```bash
   cat .env
   ```

### "Permission denied" in channels

- Bot needs **administrator rights** with "Post Messages" in channels
- In groups, normal rights are sufficient

### Whisper doesn't load

- Ensure enough RAM is available
- Try a smaller model (`small` or `tiny`)

## Technical details

- **Python:** 3.10
- **Whisper:** OpenAI Whisper (CPU-only)
- **Telegram API:** python-telegram-bot 20.7
- **Audio conversion:** ffmpeg

## Development

### Structure

```
telegram-stt/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── dockerfile          # Docker image definition
├── docker-compose.yaml # Container orchestration
└── data/               # Temporary audio files
```

### Rebuild bot

```bash
podman-compose down
podman-compose build --no-cache
podman-compose up -d
```

## License

MIT License

## Credits

- OpenAI Whisper for speech-to-text
- python-telegram-bot for Telegram API
