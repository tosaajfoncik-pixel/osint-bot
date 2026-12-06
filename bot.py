import telebot
from telebot import types
import requests
import re

BOT_TOKEN = "9266145572:AAF6w6p8eQxPKD3uB0mYHnZBa_7p6dw1xCI"
bot = telebot.TeleBot(BOT_TOKEN)

SITES = {"GitHub": "https://github.com/{}", "Instagram": "https://instagram.com/{}", "Twitter": "https://twitter.com/{}", "VK": "https://vk.com/{}", "TikTok": "https://tiktok.com/@{}", "Pinterest": "https://pinterest.com/{}"}

def get_main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_search = types.InlineKeyboardButton("🔎 Поиск соцсетей", callback_data="menu_search")
    btn_ip = types.InlineKeyboardButton("🌍 IP Инфо", callback_data="menu_ip")
    btn_leaks = types.InlineKeyboardButton("💾 Проверка утечек", callback_data="menu_leaks")
    btn_help = types.InlineKeyboardButton("❓ Помощь", callback_data="menu_help")
    markup.add(btn_search, btn_ip, btn_leaks, btn_help)
    return markup

@bot.message_handler(commands=["start"])
def start(m):
    bot.send_message(m.chat.id, "🕵️ Добро пожаловать в Prozvon OSINT.
Выбери нужный модуль в меню ниже:", reply_markup=get_main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "menu_search":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь мне никнейм (например, @durov), и я проверю его по соцсетям.")
    elif call.data == "menu_ip":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь мне IP-адрес (например, 8.8.8.8), и я найду его местоположение.")
    elif call.data == "menu_leaks":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Отправь email или номер телефона, и я проверю его в публичных базах утечек.")
    elif call.data == "menu_help":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "📖 Справка:

1. Поиск соцсетей: отправь ник.
2. IP Инфо: отправь IP.
3. Утечки: отправь email/номер.

Бот использует только открытые API.")

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    q = m.text.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", q):
        bot.reply_to(m, "⏳ Ищу IP...")
        try:
            r = requests.get(f"http://ip-api.com/json/{q}", timeout=5).json()
            text = f"🌍 IP: {q}
Страна: {r.get("country", "-")}
Город: {r.get("city", "-")}
ISP: {r.get("isp", "-")}"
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
            bot.reply_to(m, f"💾 Email: {q}
Найдено в утечках: {found}")
        except:
            bot.reply_to(m, "❌ Ошибка API утечек.")
        return
    nick = q.replace("@", "")
    msg = bot.reply_to(m, f"⏳ Ищу профиль {nick}...")
    found = []
    for name, url in SITES.items():
        try:
            r = requests.get(url.format(nick), timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200: found.append(name)
        except: pass
    if found:
        bot.edit_message_text(f"✅ {nick} найден в:
" + "
".join(found), m.chat.id, msg.message_id)
    else:
        bot.edit_message_text(f"❌ {nick} не найден в популярных соцсетях.", m.chat.id, msg.message_id)

print("Меню-бот запущен!")
bot.polling(none_stop=True)
