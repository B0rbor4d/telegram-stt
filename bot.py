import os
import logging
from telegram import Update, ChatMemberUpdated, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, ChatMemberHandler, CommandHandler, CallbackQueryHandler, filters, ContextTypes
import ffmpeg
import whisper

# Logging konfigurieren
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Globale Variable für Whisper Modell
MODEL = None

def load_whisper_model():
    """Lädt das Whisper Modell beim Start"""
    global MODEL
    try:
        model_name = os.getenv("WHISPER_MODEL", "small")
        logger.info(f"Lade Whisper Modell: {model_name}")
        MODEL = whisper.load_model(model_name)
        logger.info("Whisper Modell erfolgreich geladen!")
    except Exception as e:
        logger.error(f"Fehler beim Laden des Whisper Modells: {e}")
        raise

async def send_greeting(chat_id, context):
    """Sendet Begrüßungsnachricht"""
    try:
        await context.bot.send_message(
            chat_id=chat_id,
            text="🎧 *Henry zur Stelle, ich hör jetzt zu!*",
            parse_mode="Markdown"
        )
        logger.info(f"Begrüßung gesendet an Chat: {chat_id}")
    except Exception as e:
        logger.error(f"Fehler beim Senden der Begrüßung an {chat_id}: {e}")

async def post_init(application):
    """Wird nach dem Start des Bots ausgeführt"""
    # Hole Channel-IDs aus Environment
    channel_ids_str = os.getenv("CHANNEL_IDS", "")
    if channel_ids_str:
        channel_ids = [cid.strip() for cid in channel_ids_str.split(",") if cid.strip()]
        logger.info(f"Sende Begrüßung an {len(channel_ids)} Channel(s)")

        # Erstelle einen minimalen Context für send_greeting
        class SimpleContext:
            def __init__(self, bot):
                self.bot = bot

        context = SimpleContext(application.bot)

        for channel_id in channel_ids:
            try:
                await send_greeting(channel_id, context)
            except Exception as e:
                logger.error(f"Fehler beim Begrüßen von {channel_id}: {e}")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /start Command"""
    try:
        await send_greeting(update.effective_chat.id, context)
    except Exception as e:
        logger.error(f"Fehler in start_command: {e}")

async def greet_on_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sendet Begrüßungsnachricht, wenn Bot zu einem Chat hinzugefügt wird"""
    try:
        result = update.my_chat_member
        if not result:
            return

        # Prüfe ob der Bot hinzugefügt wurde (Status: left -> member/administrator)
        old_status = result.old_chat_member.status
        new_status = result.new_chat_member.status

        was_member = old_status in ["member", "administrator"]
        is_member = new_status in ["member", "administrator"]

        # Bot wurde neu hinzugefügt
        if not was_member and is_member:
            chat = result.chat
            logger.info(f"Bot wurde zu '{chat.title or chat.id}' hinzugefügt")
            await send_greeting(chat.id, context)
    except Exception as e:
        logger.error(f"Fehler in greet_on_join: {e}")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Unterstütze sowohl normale Nachrichten als auch Channel Posts
    message = update.message or update.channel_post
    if not message:
        return

    try:
        logger.info(f"Verarbeite Audio von Chat: {message.chat.title or message.chat.id}")

        # Hole file_id von Audio oder Voice Nachricht
        file_id = message.audio.file_id if message.audio else message.voice.file_id

        new_file = await context.bot.get_file(file_id)
        temp_path = f"/app/data/{file_id}.tmp"
        wav_path = f"/app/data/{file_id}.wav"

        # Download direkt zum Pfad
        await new_file.download_to_drive(temp_path)

        # Konvertiere zu WAV (16kHz mono) für Whisper
        (
            ffmpeg.input(temp_path)
                .output(wav_path, ar=16000, ac=1, acodec="pcm_s16le")
                .run(overwrite_output=True, quiet=True)
        )

        logger.info(f"Transkribiere Audio...")
        # Transkription mit Whisper
        result = MODEL.transcribe(wav_path, language="de")  # Deutsch

        # Erstelle "Nochmal versuchen"-Button
        # Speichere die Message-Info für Retry
        retry_data = f"retry_{message.chat.id}_{message.message_id}"
        retry_button = InlineKeyboardButton("🔄 Nochmal versuchen", callback_data=retry_data)
        keyboard = InlineKeyboardMarkup([[retry_button]])

        # Sende Transkription als Antwort auf die Sprachnachricht
        await message.reply_text(
            f"🎤 *Transkription:*\n\n{result['text']}",
            parse_mode="Markdown",
            reply_markup=keyboard
        )

        logger.info(f"Transkription erfolgreich gesendet")

    except Exception as e:
        logger.error(f"Fehler in handle_audio: {e}")
        # Sende Fehlermeldung an den Chat
        if message:
            try:
                await message.reply_text(f"⚠️ Fehler bei der Transkription: {str(e)}")
            except Exception:
                pass
    finally:
        # Aufräumen der temporären Dateien
        try:
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.remove(temp_path)
            if 'wav_path' in locals() and os.path.exists(wav_path):
                os.remove(wav_path)
        except Exception as e:
            logger.error(f"Fehler beim Aufräumen: {e}")

async def handle_retry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für den Retry-Button"""
    query = update.callback_query
    await query.answer()

    try:
        # Parse callback_data: "retry_chat_id_message_id"
        parts = query.data.split("_")
        if len(parts) != 3 or parts[0] != "retry":
            return

        chat_id = int(parts[1])
        message_id = int(parts[2])

        # Hole die ursprüngliche Audio-Nachricht
        original_message = await context.bot.forward_message(
            chat_id=query.message.chat_id,
            from_chat_id=chat_id,
            message_id=message_id
        )

        # Lösche die weitergeleitete Nachricht und verarbeite die Original-Message
        # Erstelle einen temporären Update für handle_audio
        if original_message.voice or original_message.audio:
            # Lösche alte Transkription
            await query.message.delete()

            # Erstelle neuen "Processing"-Status
            processing_msg = await query.message.reply_text("⏳ Transkribiere erneut...")

            # Verarbeite Audio
            file_id = original_message.audio.file_id if original_message.audio else original_message.voice.file_id
            new_file = await context.bot.get_file(file_id)
            temp_path = f"/app/data/{file_id}_retry.tmp"
            wav_path = f"/app/data/{file_id}_retry.wav"

            await new_file.download_to_drive(temp_path)

            # Konvertiere zu WAV
            (
                ffmpeg.input(temp_path)
                    .output(wav_path, ar=16000, ac=1, acodec="pcm_s16le")
                    .run(overwrite_output=True, quiet=True)
            )

            # Transkription
            result = MODEL.transcribe(wav_path, language="de")

            # Aktualisiere Message mit neuer Transkription
            retry_data = f"retry_{chat_id}_{message_id}"
            retry_button = InlineKeyboardButton("🔄 Nochmal versuchen", callback_data=retry_data)
            keyboard = InlineKeyboardMarkup([[retry_button]])

            await processing_msg.edit_text(
                f"🎤 *Transkription:*\n\n{result['text']}",
                parse_mode="Markdown",
                reply_markup=keyboard
            )

            # Lösche weitergeleitete Message
            await original_message.delete()

            # Cleanup
            try:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
            except Exception as e:
                logger.error(f"Fehler beim Aufräumen: {e}")

    except Exception as e:
        logger.error(f"Fehler in handle_retry: {e}")
        await query.message.reply_text(f"⚠️ Fehler beim erneuten Versuchen: {str(e)}")

def main():
    """Startet den Bot"""
    # Bot Token aus Umgebungsvariable
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN nicht gesetzt!")
        return

    # Whisper Modell laden
    load_whisper_model()

    # Bot Application erstellen
    application = Application.builder().token(token).post_init(post_init).build()

    # Handler für /start Command registrieren
    application.add_handler(CommandHandler("start", start_command))

    # Handler für Begrüßung beim Beitritt registrieren
    application.add_handler(ChatMemberHandler(greet_on_join, ChatMemberHandler.MY_CHAT_MEMBER))

    # Handler für Retry-Button registrieren
    application.add_handler(CallbackQueryHandler(handle_retry, pattern=r"^retry_"))

    # Handler für Sprachnachrichten und Audio in Gruppen/Kanälen registrieren
    # Dieser Handler verarbeitet sowohl normale Nachrichten als auch Channel Posts
    audio_filter = filters.VOICE | filters.AUDIO
    application.add_handler(MessageHandler(audio_filter, handle_audio))

    # Bot starten
    logger.info("Bot gestartet und überwacht Kanäle/Gruppen für Sprachnachrichten...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
