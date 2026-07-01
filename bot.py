import telebot
import random
import string
import time
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand
from flask import Flask, render_template_string, request
from threading import Thread

# --- إضافة دالة اللوحة والـ Flask (بدون تغيير أي شيء آخر) ---
app = Flask('')

def load_users():
    if os.path.exists('users.txt'):
        with open('users.txt', 'r') as f:
            return set(line.strip() for line in f)
    return set()

def save_user(user_id):
    with open('users.txt', 'a') as f:
        f.write(str(user_id) + '\n')

user_list = load_users()

html_template = """
<!DOCTYPE html>
<html>
<body>
    <h1>🤖 لوحة التحكم</h1>
    <p>عدد المستخدمين: {{ user_count }}</p>
    <form action="/send" method="post">
        <input type="text" name="msg" placeholder="رسالة للجميع..." required>
        <button type="submit">إرسال للكل</button>
    </form>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(html_template, user_count=len(user_list))

@app.route('/send', methods=['POST'])
def send_msg():
    msg = request.form.get('msg')
    for chat_id in user_list:
        try: bot.send_message(chat_id, msg)
        except: pass
    return "تم الإرسال! <a href='/'>عودة</a>"

def run():
    app.run(host='0.0.0.0', port=8080)

t = Thread(target=run)
t.start()
# ----------------------------------------------------

TOKEN = "8634562598:AAGyZ7urKSoJ9QOXX3HuCkuOnz12vBACOF8"
bot = telebot.TeleBot(TOKEN)

# تخزين السبام النشط والـ Guest
active_spam = {}
guest_data = {}

def generate_anicard_key():
    return f"AINCRAD-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"

def generate_drip_clean():
    return ''.join(random.choices(string.digits, k=12))

@bot.message_handler(commands=['start'])
def start(message):
    if str(message.chat.id) not in user_list:
        user_list.add(str(message.chat.id))
        save_user(message.chat.id)
    help_text = """
✨ **Welcome to AINCRAD Bot!**
📋 **How to use:**
1️⃣ **Generate Keys:** Click the buttons below...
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
        bot.send_message(call.message.chat.id, "مرحباً بك في نظام GUEST، أدخل اسم الحساب:")
        bot.register_next_step_handler(call.message, get_guest_name)

def get_guest_name(message):
    guest_data[message.chat.id] = {"name": message.text}
    bot.send_message(message.chat.id, "الآن أدخل كلمة السر (PW):")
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
        bot.reply_to(message, "❌ Error: Please enter a valid number.")

def process_generation(message, type):
    try:
        count = int(message.text)
        if count > 10000:
            bot.reply_to(message, "❌ Error: Maximum is 10,000!")
            return
        result = [generate_anicard_key() if type == "anicard" else generate_drip_clean() for _ in range(count)]
        title = "ANICARD KEYS" if type == "anicard" else "DRIP CLEAN CODES"
        bot.reply_to(message, f"✅ Generating {title}... please wait.")
        chunk_size = 50
        for i in range(0, len(result), chunk_size):
            chunk = result[i:i + chunk_size]
            bot.send_message(message.chat.id, "`" + "\n".join(chunk) + "`", parse_mode="Markdown")
            time.sleep(0.5) 
    except ValueError:
        bot.reply_to(message, "❌ Error: Please enter a valid number.")

@bot.message_handler(commands=['spam'])
def start_spam(message):
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "Usage: /spam [ID]")
            return
        target_id = parts[1]
        if not target_id.isdigit() or not (8 <= len(target_id) <= 12):
            bot.reply_to(message, "❌ Invalid ID format. Must be 8-12 digits.")
            return
        if target_id in active_spam:
            bot.reply_to(message, f"⚠️ Spam is already active for ID: {target_id}")
            return
        active_spam[target_id] = True
        bot.reply_to(message, "🌐 Activating search engines...🔥")
        time.sleep(5)
        sender_name = message.from_user.first_name
        spam_msg = f"👑 **ANICARD x BoT SpaM TeaM** 👑\n🛑 *S T O P* : {target_id}\n👤 *P L A Y E R* : {sender_name}\n🆔 *U I D* : {target_id}\n🌐 *R E G I O N* : ME\n🚀 *G O F U C K E D* : {target_id}"
        bot.send_message(message.chat.id, spam_msg, parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=['stop'])
def stop_spam(message):
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "Usage: /stop [ID]")
        return
    target_id = parts[1]
    if target_id in active_spam:
        del active_spam[target_id]
        bot.reply_to(message, f"🛑 Spam stopped for ID: {target_id}")
    else:
        bot.reply_to(message, "❌ No active spam found for this ID.")

commands = [BotCommand("start", "Talk To Baka"), BotCommand("spam", "Start spam service"), BotCommand("stop", "Stop spam service")]
bot.set_my_commands(commands)
print("Bot is running...")
bot.polling(none_stop=True)
