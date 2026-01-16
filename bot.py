import telebot
from telebot import types
from gtts import gTTS
import os
from datetime import datetime

# ================== НАСТРОЙКИ ==================

TOKEN = "8365843612:AAERhrxm9z4oR7x7nyi1nF1ZWm2DtJzKM1I"
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 5705852362
CHANNEL_USERNAME = "@ViralVoiceBotAi"

# Храним выбранный голос
user_voice = {}

# ================== ГОЛОСА ==================

VOICES = {
    "deep":    {"name": "🎙 Мужской — Глубокий", "tld": "com"},
    "neutral": {"name": "🗣 Мужской — Нейтральный", "tld": "co.uk"},
    "soft":    {"name": "🌸 Женский — Мягкий", "tld": "com.au"},
    "energy":  {"name": "⚡ Женский — Энергичный", "tld": "ca"},
    "s1mple":  {"name": "🎮 Симпл — CS2 киберспорт", "tld": "ie"},
}

# ================== ФУНКЦИИ ==================

def is_subscribed(user_id):
    if user_id == ADMIN_ID:
        return True
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

def voice_menu():
    kb = types.InlineKeyboardMarkup()
    for key, v in VOICES.items():
        kb.add(types.InlineKeyboardButton(v["name"], callback_data=f"voice_{key}"))
    return kb

def generate_tts(text, voice_key):
    voice = VOICES[voice_key]
    tts = gTTS(text=text, lang="ru", tld=voice["tld"])
    filename = f"voice_{datetime.now().timestamp()}.mp3"
    tts.save(filename)
    return filename

# ================== ОБРАБОТЧИКИ ==================

@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.from_user.id

    if not is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            "❌ Чтобы пользоваться ботом, подпишись на канал:\n"
            "👉 https://t.me/ViralVoiceBotAi\n\n"
            "После подписки нажми /start"
        )
        return

    bot.send_message(
        message.chat.id,
        "🎤 *ViralVoice — бета-тест*\n\n"
        "Выбери голос для озвучки:",
        parse_mode="Markdown",
        reply_markup=voice_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("voice_"))
def choose_voice(call):
    voice_key = call.data.replace("voice_", "")
    user_voice[call.from_user.id] = voice_key
    bot.answer_callback_query(call.id)
    bot.send_message(
        call.message.chat.id,
        f"✅ Выбран голос: *{VOICES[voice_key]['name']}*\n\n"
        "Теперь отправь текст — я сделаю mp3 🎧",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda m: True)
def handle_text(message):
    user_id = message.from_user.id

    if not is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            "❌ Подпишись на канал, чтобы пользоваться ботом:\n"
            "👉 https://t.me/ViralVoiceBotAi"
        )
        return

    voice_key = user_voice.get(user_id, "s1mple")
    text = message.text.strip()

    if not text:
        return

    try:
        file = generate_tts(text, voice_key)
        with open(file, "rb") as audio:
            bot.send_audio(message.chat.id, audio)
        os.remove(file)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка генерации ❌\n{e}")

# ================== ЗАПУСК ==================

print("ViralVoice запущен ✅")
bot.infinity_polling()
