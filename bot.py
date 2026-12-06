import telebot
from telebot import types
import requests
import re
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

BOT_TOKEN = "9266145572:AAF6w6p8eQxPKD3uB0mYHnZBa_7p6dw1xCI"
bot = telebot.TeleBot(BOT_TOKEN)

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_server():
    port = int(os.environ.get("PORT", 8080))
    httpd = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    httpd.serve_forever()

threading.Thread(target=run_server, daemon=True).start()

SITES = {"GitHub": "https://github.com/{}", "Instagram": "https://instagram.com/{}", "Twitter": "https://twitter.com/{}", "VK": "https://vk.com/{}", "TikTok": "https://tiktok.com/@{}}", "Pinterest": "https://pinterest.com/{}"}

def get_main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_search = types.InlineKeyboardButton("🔎 Поиск соцсетей", callback_data="menu_search")
    btn_phone = types.InlineKeyboardButton("📱 Пробив по номеру", callback_data="menu_phone")
    btn_ip = types.InlineKeyboardButton("🌍 IP Инфо", callback_data="menu_ip")
    btn_leaks = types.InlineKeyboardButton("💾 Утечки", callback_data="menu_leaks")
    markup.add(btn_search, btn_phone, btn_ip, btn_leaks)
    return markup

@bot.message_handler(commands=["start"])
def start(m):
    bot.send_message(m.chat.id, "🕵️ Добро пожаловать в Prozvon OSINT.\nВыбери модуль:", reply_markup=get_main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "menu_search":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь никнейм (@durov).")
    elif call.data == "menu_phone":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь номер телефона (например, +79001234567).")
    elif call.data == "menu_ip":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь IP-адрес (8.8.8.8).")
    elif call.data == "menu_leaks":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь email для проверки.")

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    q = m.text.strip()
    
    # 1. Обработка номера телефона
    if re.match(r"^\+?\d{10,15}$", q):
        bot.reply_to(m, "⏳ Анализирую номер...")
        clean_num = re.sub(r"\D", "", q) # Оставляем только цифры
        text = f"📱 Номер: {q}\n\n"
        text += f"🔗 VK: https://vk.com/search?c%5Bq%5D={clean_num}\n"
        text += f"🔗 WhatsApp: https://wa.me/{clean_num}\n"
        text += f"🔗 Telegram: https://t.me/+{clean_num}\n"
        text += f"🔗 Truecaller: https://www.truecaller.com/search/ru/{clean_num}\n"
        bot.reply_to(m, text)
        return

    # 2. Обработка IP
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", q):
        bot.reply_to(m, "⏳ Ищу IP...")
        try:
            r = requests.get(f"http://ip-api.com/json/{q}", timeout=5).json()
            text = f"🌍 IP: {q}\nСтрана: {r.get('country', '-')}\nГород: {r.get('city', '-')}\nISP: {r.get('isp', '-')}"
            bot.reply_to(m, text)
        except:
            bot.reply_to(m, "❌ Ошибка при поиске IP.")
        return

    # 3. Обработка Email (Утечки)
    if "@" in q and "." in q:
        bot.reply_to(m, "⏳ Ищу email...")
        try:
            r = requests.get(f"https://leakcheck.io/api/public?check={q}", timeout=10)
            data = r.json()
            found = data.get("found", 0)
            bot.reply_to(m, f"💾 Email: {q}\nНайдено в утечках: {found}")
        except:
            bot.reply_to(m, "❌ Ошибка API утечек.")
        return

    # 4. Обработка никнейма (Соцсети)
    nick = q.replace("@", "")
    msg = bot.reply_to(m, f"⏳ Ищу профиль {nick}...")
    found = []
    for name, url in SITES.items():
        try:
            r = requests.get(url.format(nick), timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200: found.append(f"{name}: {url.format(nick)}")
        except: pass
    
    if found:
        bot.edit_message_text(f"✅ {nick} найден в:\n\n" + "\n".join(found), m.chat.id, msg.message_id)
    else:
        bot.edit_message_text(f"❌ {nick} не найден в популярных соцсетях.", m.chat.id, msg.message_id)

print("Меню-бот запущен!")
bot.polling(none_stop=True)
