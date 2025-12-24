# Henry - Telegram Speech-to-Text Bot

**🇩🇪 Deutsche Version** | **[🇬🇧 English Version](README.en.md)**

Ein Telegram-Bot, der automatisch Sprachnachrichten in Text transkribiert. Nutzt OpenAI Whisper für hochwertige Transkriptionen.

## Features

- 🎤 **Automatische Transkription** von Sprachnachrichten und Audio-Dateien
- 🔄 **Retry-Funktion** zum erneuten Transkribieren
- 🌍 **Mehrsprachig** (Standard: Deutsch)
- 🎧 **Kanal-/Gruppen-Support** - überwacht mehrere Chats gleichzeitig
- 🐳 **Docker-ready** mit Podman/Docker Compose
- 🧠 **Whisper Medium Modell** für genaue Ergebnisse

## Voraussetzungen

- Docker oder Podman
- Telegram Bot Token (von [@BotFather](https://t.me/botfather))
- Min. 2 GB freier Speicher (für Whisper-Modell)

## Installation

### 1. Repository klonen

```bash
git clone https://github.com/B0rbor4d/telegram-stt.git
cd telegram-stt
```

### 2. Konfiguration

Kopiere die `.env.example` zu `.env`:

```bash
cp .env.example .env
```

Bearbeite `.env` und füge deine Werte ein:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
WHISPER_MODEL=medium
CHANNEL_IDS=-1234567890
```

**Channel-IDs herausfinden:**
1. Forwarde eine Nachricht aus dem Kanal zu [@userinfobot](https://t.me/userinfobot)
2. Der Bot zeigt dir die Chat-ID

### 3. Bot starten

**Mit Podman:**
```bash
podman-compose up -d
```

**Mit Docker:**
```bash
docker-compose up -d
```

### 4. Bot zu Kanal/Gruppe hinzufügen

**Für Kanäle:**
1. Füge den Bot als Administrator hinzu
2. Gib ihm die Berechtigung "Post Messages"

**Für Gruppen:**
1. Füge den Bot zur Gruppe hinzu
2. Bot braucht keine Admin-Rechte

## Verwendung

### Automatische Transkription

Sende einfach eine Sprachnachricht im Kanal/Gruppe - der Bot transkribiert automatisch!

### Manuelle Begrüßung

Falls der Bot sich nicht automatisch meldet:
```
/start
```

### Retry-Funktion

Jede Transkription hat einen 🔄-Button zum erneuten Versuchen.

## Modell-Auswahl

Ändere `WHISPER_MODEL` in der `.env`:

| Modell | Genauigkeit | Geschwindigkeit | RAM |
|--------|-------------|-----------------|-----|
| `tiny` | ⭐⭐ | ⚡⚡⚡⚡ | ~1 GB |
| `small` | ⭐⭐⭐ | ⚡⚡⚡ | ~2 GB |
| `medium` | ⭐⭐⭐⭐ | ⚡⚡ | ~5 GB |
| `large` | ⭐⭐⭐⭐⭐ | ⚡ | ~10 GB |

**Empfehlung:** `medium` für beste Balance zwischen Genauigkeit und Geschwindigkeit.

## Logs anzeigen

```bash
podman-compose logs -f telegram-bot
```

## Troubleshooting

### Bot antwortet nicht

1. Prüfe ob Container läuft:
   ```bash
   podman-compose ps
   ```

2. Checke Logs:
   ```bash
   podman-compose logs telegram-bot
   ```

3. Prüfe Bot-Token:
   ```bash
   cat .env
   ```

### "Permission denied" in Kanälen

- Bot braucht **Administrator-Rechte** mit "Post Messages" in Kanälen
- In Gruppen reichen normale Rechte

### Whisper lädt nicht

- Stelle sicher, dass genug RAM verfügbar ist
- Versuche ein kleineres Modell (`small` oder `tiny`)

## Technische Details

- **Python:** 3.10
- **Whisper:** OpenAI Whisper (CPU-only)
- **Telegram API:** python-telegram-bot 20.7
- **Audio-Konvertierung:** ffmpeg

## Entwicklung

### Struktur

```
telegram-stt/
├── bot.py              # Hauptbot-Code
├── requirements.txt    # Python-Dependencies
├── dockerfile          # Docker Image Definition
├── docker-compose.yaml # Container-Orchestrierung
└── data/               # Temporäre Audio-Dateien
```

### Bot neu bauen

```bash
podman-compose down
podman-compose build --no-cache
podman-compose up -d
```

## Lizenz

MIT License

## Credits

- OpenAI Whisper für Speech-to-Text
- python-telegram-bot für Telegram API
