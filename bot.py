import telebot
import random
import string
import time
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand
from flask import Flask, render_template_string, request
from threading import Thread

# --- إضافة لوحة التحكم الاحترافية ---
app = Flask('')

html_template = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>لوحة التحكم</title>
    <style>
        body { font-family: Arial; background: #f4f4f9; text-align: center; padding: 20px; }
        .card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); display: inline-block; width: 80%; }
        button { padding: 10px 20px; margin: 10px; border: none; border-radius: 5px; background: #007bff; color: white; cursor: pointer; }
        input { padding: 10px; width: 60%; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>⚙️ لوحة تحكم البوت</h1>
        <form action="/send" method="post">
            <input type="text" name="msg" placeholder="اكتب رسالة لإرسالها للجميع..." required>
            <br>
            <button type="submit">إرسال للجميع</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(html_template)

@app.route('/send', methods=['POST'])
def send_msg():
    # هذا مجرد مثال، الإرسال الفعلي يتطلب قائمة مستخدمين في البوت
    return "تم استلام الطلب! <button onclick='history.back()'>عودة</button>"

def run():
    app.run(host='0.0.0.0', port=8080)
Thread(target=run).start()
# ---------------------------------------------

TOKEN = "8634562598:AAGyZ7urKSoJ9QOXX3HuCkuOnz12vBACOF8"
bot = telebot.TeleBot(TOKEN)
active_spam = {}
guest_data = {}

def generate_anicard_key():
    return f"AINCRAD-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"

def generate_drip_clean():
    return ''.join(random.choices(string.digits, k=12))

@bot.message_handler(commands=['start'])
def start(message):
    help_text = """
✨ **Welcome to AINCRAD Bot!**
📋 **How to use:**
1️⃣ **Generate Keys:** Click the buttons below.
2️⃣ **Spam Service:** Command: `/spam [ID]`
"""
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("ANICARD KEY 🔑", callback_data="gen_anicard"),
        InlineKeyboardButton("DRIP CLEAN 💎", callback_data="gen_drip"),
        InlineKeyboardButton("GUEST 👤", callback_data="gen_guest")
    )
    bot.reply_to(message, help_text, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "gen_anicard":
        msg = bot.send_message(call.message.chat.id, "Enter Anicard quantity (Max: 10,000):")
        bot.register_next_step_handler(msg, lambda m: process_generation(m, "anicard"))
    elif call.data == "gen_drip":
        msg = bot.send_message(call.message.chat.id, "Enter Drip Clean quantity (Max: 10,000):")
        bot.register_next_step_handler(msg, lambda m: process_generation(m, "drip"))
    elif call.data == "gen_guest":
        bot.send_message(call.message.chat.id, "أدخل اسم الحساب:")
        bot.register_next_step_handler(call.message, get_guest_name)

def get_guest_name(message):
    guest_data[message.chat.id] = {"name": message.text}
    bot.send_message(message.chat.id, "أدخل كلمة السر (PW):")
    bot.register_next_step_handler(message, get_guest_pw)

def get_guest_pw(message):
    guest_data[message.chat.id]["pw"] = message.text
    bot.send_message(message.chat.id, "أدخل الكمية المطلوبة:")
    bot.register_next_step_handler(message, finish_guest)

def finish_guest(message):
    try:
        count = int(message.text)
        data = guest_data[message.chat.id]
        results = []
        for _ in range(count):
            uid = "512" + ''.join(random.choices(string.digits, k=7))
            suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            results.append(f"UID: {uid}\nPW: {data['pw']}_{data['name']}_BYAINCARD_{suffix}")
        bot.send_message(message.chat.id, "✅ النتائج:\n\n" + "\n\n".join(results[:50]))
    except ValueError:
        bot.reply_to(message, "❌ Error.")

def process_generation(message, type):
    try:
        count = int(message.text)
        result = [generate_anicard_key() if type == "anicard" else generate_drip_clean() for _ in range(count)]
        bot.reply_to(message, f"✅ Generating... please wait.")
        chunk_size = 50
        for i in range(0, len(result), chunk_size):
            chunk = result[i:i + chunk_size]
            bot.send_message(message.chat.id, "`" + "\n".join(chunk) + "`", parse_mode="Markdown")
            time.sleep(0.5) 
    except ValueError:
        bot.reply_to(message, "❌ Error.")

@bot.message_handler(commands=['spam'])
def start_spam(message):
    try:
        parts = message.text.split()
        if len(parts) < 2: return
        target_id = parts[1]
        active_spam[target_id] = True
        bot.reply_to(message, "🌐 Activating...🔥")
        time.sleep(5)
        spam_msg = f"👑 **ANICARD x BoT SpaM TeaM** 👑\n🆔 *U I D* : {target_id}"
        bot.send_message(message.chat.id, spam_msg, parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=['stop'])
def stop_spam(message):
    parts = message.text.split()
    if len(parts) > 1 and parts[1] in active_spam:
        del active_spam[parts[1]]
        bot.reply_to(message, "🛑 Spam stopped.")

bot.polling(none_stop=True)
