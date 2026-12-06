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

SITES = {
    "VK": "https://vk.com/{}",
    "Instagram": "https://instagram.com/{}",
    "Twitter": "https://twitter.com/{}",
    "TikTok": "https://tiktok.com/@{}",
    "GitHub": "https://github.com/{}",
    "Pinterest": "https://pinterest.com/{}"
}

# Прямая ссылка на картинку
PHOTO_URL = "https://i.imgur.com/HVfJaho.jpeg"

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
    caption = "💀 Добро пожаловать в **Приват такопи**.\nВыбери модуль:"
    try:
        bot.send_photo(m.chat.id, PHOTO_URL, caption=caption, parse_mode="Markdown", reply_markup=get_main_menu())
    except:
        bot.send_message(m.chat.id, caption, parse_mode="Markdown", reply_markup=get_main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "menu_search":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь никнейм (например, @durov), и я выдам ссылки на его профили.")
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
    
    if re.match(r"^\+?\d{10,15}$", q):
        bot.reply_to(m, "⏳ Анализирую номер...")
        clean_num = re.sub(r"\D", "", q)
        text = f"📱 Номер: {q}\n\n"
        text += f"🔗 VK: https://vk.com/search?c%5Bq%5D={clean_num}\n"
        text += f"🔗 WhatsApp: https://wa.me/{clean_num}\n"
        text += f"🔗 Telegram: https://t.me/+{clean_num}\n"
        text += f"🔗 Truecaller: https://www.truecaller.com/search/ru/{clean_num}\n"
        bot.reply_to(m, text)
        return

    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", q):
        bot.reply_to(m, "⏳ Ищу IP...")
        try:
            r = requests.get(f"http://ip-api.com/json/{q}", timeout=5).json()
            text = f"🌍 IP: {q}\nСтрана: {r.get('country', '-')}\nГород: {r.get('city', '-')}\nISP: {r.get('isp', '-')}"
            bot.reply_to(m, text)
        except:
            bot.reply_to(m, "❌ Ошибка при поиске IP.")
        return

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

    if "@" in q or re.match(r"^[a-zA-Z0-9_]{3,32}$", q):
        nick = q.replace("@", "")
        bot.reply_to(m, f"⏳ Ищу данные по нику: {nick}...")
        
        text = f"🔎 Результаты для: {nick}\n\n"
        
        for name, url in SITES.items():
            text += f"🔗 {name}: {url.format(nick)}\n"
            
        text += f"\n🌐 Поиск в Google:\nhttps://www.google.com/search?q=%22{nick}%22\n"
        text += f"🌐 Поиск в Yandex:\nhttps://yandex.ru/search/?text=%22{nick}%22\n"
        
        try:
            r = requests.get(f"https://t.me/{nick}", timeout=5)
            if "tgme_page_title" in r.text:
                text += f"\n✈️ Telegram: Аккаунт существует (https://t.me/{nick})\n"
            else:
                text += f"\n✈️ Telegram: Аккаунт не найден\n"
        except:
            pass
            
        bot.reply_to(m, text)
        return

print("Меню-бот запущен!")
bot.polling(none_stop=True)
