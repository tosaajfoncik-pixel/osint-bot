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
    "Steam": "https://steamcommunity.com/id/{}"
}

PHOTO_URL = "https://i.imgur.com/HVfJaho.jpeg"

def get_main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_search = types.InlineKeyboardButton("🔎 Поиск соцсетей", callback_data="menu_search")
    btn_phone = types.InlineKeyboardButton("📱 Номерограм", callback_data="menu_phone")
    btn_auto = types.InlineKeyboardButton("🚗 Автопробив", callback_data="menu_auto")
    btn_domain = types.InlineKeyboardButton("🌐 Домен (WHOIS)", callback_data="menu_domain")
    btn_ip = types.InlineKeyboardButton("🌍 IP Инфо", callback_data="menu_ip")
    btn_tg = types.InlineKeyboardButton("✈️ Telegram ID", callback_data="menu_tg")
    btn_leaks = types.InlineKeyboardButton("💾 Email OSINT", callback_data="menu_leaks")
    btn_help = types.InlineKeyboardButton("❓ Помощь / Связь", url="https://t.me/f4lout")
    markup.add(btn_search, btn_phone, btn_auto, btn_domain, btn_ip, btn_tg, btn_leaks, btn_help)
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
    bot.answer_callback_query(call.id)
    if call.data == "menu_search":
        bot.send_message(call.message.chat.id, "Отправь никнейм (например, @durov).")
    elif call.data == "menu_phone":
        bot.send_message(call.message.chat.id, "Отправь номер телефона (например, +79001234567).")
    elif call.data == "menu_auto":
        bot.send_message(call.message.chat.id, "Отправь VIN-код (17 символов) или госномер (А123ВС77).")
    elif call.data == "menu_domain":
        bot.send_message(call.message.chat.id, "Отправь домен (например, google.com).")
    elif call.data == "menu_ip":
        bot.send_message(call.message.chat.id, "Отправь IP-адрес (например, 8.8.8.8). Я покажу инфо и дам ссылки на карту.")
    elif call.data == "menu_tg":
        bot.send_message(call.message.chat.id, "Отправь Telegram ID (число) или @username для сбора данных.")
    elif call.data == "menu_leaks":
        bot.send_message(call.message.chat.id, "Отправь email для глубокой проверки (репутация, утечки, профили).")

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    q = m.text.strip()
    
    # 1. АВТОПРОБИВ (VIN или Госномер)
    if re.match(r"^[A-Z0-9]{17}$", q, re.IGNORECASE) or re.match(r"^[А-ЯA-Z]\d{3}[А-ЯA-Z]{2}\d{2,3}$", q, re.IGNORECASE):
        text = f"🚗 **Автопробив по:** `{q}`\n\n"
        text += f"1️⃣ **Автотека:**\nhttps://autoteka.ru/search/?q={q}\n\n"
        text += f"2️⃣ **Госуслуги:**\nhttps://www.gosuslugi.ru/10057/1\n\n"
        text += f"3️⃣ **Реестр залогов:**\nhttps://reestr-zalogov.ru/search/index\n\n"
        text += f"4️⃣ **ДТП (ГИБДД):**\nhttps://гибдд.рф/check/auto\n\n"
        text += f"5️⃣ **Угон (ГИБДД):**\nhttps://гибдд.рф/check/auto\n\n"
        text += f"6️⃣ **Ограничения (ФНП):**\nhttps://www.fssp.gov.ru/iss/ip\n\n"
        bot.reply_to(m, text, parse_mode="Markdown")
        return

    # 2. Домены (WHOIS)
    if re.match(r"^[a-zA-Z0-9][a-zA-Z0-9\-]{1,61}[a-zA-Z0-9]\.[a-zA-Z]{2,}$", q):
        bot.reply_to(m, "⏳ Запрашиваю WHOIS...")
        try:
            r = requests.get(f"https://api.whois.vu/?q={q}", timeout=10)
            if r.status_code == 200:
                text = f"🌐 **WHOIS для {q}:**\n\n```\n{r.text[:1200]}\n```"
                bot.reply_to(m, text, parse_mode="Markdown")
            else:
                bot.reply_to(m, f"❌ Не удалось. Проверь вручную: https://www.whois.com/whois/{q}")
        except:
            bot.reply_to(m, f"❌ Ошибка. Проверь вручную: https://www.whois.com/whois/{q}")
        return

    # 3. Номерограм (Номер телефона)
    if re.match(r"^\+?\d{10,15}$", q):
        bot.reply_to(m, "⏳ Анализирую номер...")
        clean_num = re.sub(r"\D", "", q)
        
        text = f"📱 **Номер:** `{q}`\n\n"
        text += f"🔗 **VK:** https://vk.com/search?c%5Bq%5D={clean_num}&c%5Bsection%5D=people\n"
        text += f"🔗 **WhatsApp:** https://wa.me/{clean_num}\n"
        text += f"🔗 **Telegram:** https://t.me/+{clean_num}\n"
        text += f"🔗 **Viber:** viber://chat?number=%2B{clean_num}\n"
        text += f"🔗 **OK.ru:** https://ok.ru/search?st.query={clean_num}\n"
        text += f"🔗 **Avito:** https://www.avito.ru/all?q={clean_num}\n"
        text += f"🔗 **GetContact:** https://getcontact.com/ru/search/{clean_num}\n"
        text += f"🔗 **Truecaller:** https://www.truecaller.com/search/ru/{clean_num}"
        bot.reply_to(m, text, parse_mode="Markdown")
        return

    # 4. IP (с картами)
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", q):
        bot.reply_to(m, "⏳ Собираю полную информацию об IP...")
        try:
            r = requests.get(f"http://ip-api.com/json/{q}?fields=status,message,country,regionName,city,zip,lat,lon,timezone,isp,org,as,proxy,hosting,query", timeout=5).json()
            
            if r.get("status") == "success":
                lat = r.get('lat', 0)
                lon = r.get('lon', 0)
                
                text = f"🌍 **IP Инфо:** `{q}`\n\n"
                text += f"🏳️ **Страна:** {r.get('country', '-')} ({r.get('regionName', '-')})\n"
                text += f"🏙 **Город:** {r.get('city', '-')} (Индекс: {r.get('zip', '-')})\n"
                text += f"📡 **Провайдер (ISP):** {r.get('isp', '-')}\n"
                text += f"🏢 **Организация:** {r.get('org', '-')}\n"
                text += f"🕒 **Часовой пояс:** {r.get('timezone', '-')}\n"
                text += f"📍 **Координаты:** {lat}, {lon}\n\n"
                
                is_proxy = r.get('proxy', False)
                is_hosting = r.get('hosting', False)
                if is_proxy or is_hosting:
                    text += "⚠️ **Внимание:** Это хостинг, прокси или VPN!\n\n"
                else:
                    text += "✅ **Статус:** Обычный IP.\n\n"
                
                text += "🗺 **Посмотреть на карте:**\n"
                text += f"📍 [Яндекс Карты](https://yandex.ru/maps/?pt={lon},{lat}&z=12&l=map)\n"
                text += f"📍 [Google Maps](https://www.google.com/maps?q={lat},{lon})\n"
                text += f"📍 [2ГИС](https://2gis.ru/geo/{lon},{lat})\n\n"
                
                text += f"🔗 **Whois:** https://who.is/whois-ip/ip-address/{q}\n"
                text += f"🔗 **VirusTotal:** https://www.virustotal.com/gui/ip-address/{q}\n"
                text += f"🔗 **Grep:** https://grep.app/search?q={q}"
                
                bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
            else:
                bot.reply_to(m, f"❌ Не удалось найти данные для IP `{q}`.", parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(m, "❌ Ошибка при запросе к базе IP. Попробуй позже.")
        return

    # 5. TELEGRAM ID / ЮЗЕРНЕЙМ
    if re.fullmatch(r"\d{5,12}", q) or q.startswith("@"):
        clean_tg = q.replace("@", "")
        bot.reply_to(m, f"⏳ Пробиваю Telegram: {clean_tg}...")
        
        text = f"✈️ **Telegram-пробив:** `{clean_tg}`\n\n"
        
        if clean_tg.isdigit():
            text += f"🆔 **ID:** `{clean_tg}`\n"
            text += f"🔗 **Ссылка:** tg://user?id={clean_tg}\n\n"
            text += "🔗 **Глубокая проверка (сторонние боты):**\n"
            text += f"• [TeleSINT](https://t.me/telesint_bot?start={clean_tg})\n"
            text += f"• [EyeOfGod](https://t.me/EyeOfGod_bot?start={clean_tg})\n"
            text += f"• [Universal Search](https://t.me/universal_search_bot?start={clean_tg})\n"
        else:
            text += f"👤 **Юзернейм:** @{clean_tg}\n"
            text += f"🔗 **Ссылка:** https://t.me/{clean_tg}\n"
            
            try:
                r = requests.get(f"https://t.me/{clean_tg}", timeout=5)
                if "tgme_page_title" in r.text:
                    title = re.search(r'tgme_page_title[^>]*>([^<]+)', r.text)
                    desc = re.search(r'tgme_page_description[^>]*>([^<]+)', r.text)
                    if title: text += f"📝 **Имя:** {title.group(1)}\n"
                    if desc: text += f"📄 **Описание:** {desc.group(1)[:100]}...\n"
                    text += "✅ Аккаунт существует и открыт.\n"
                else:
                    text += "❌ Аккаунт не найден или скрыт.\n"
            except:
                pass
            
            text += "\n🔗 **Глубокая проверка (сторонние боты):**\n"
            text += f"• [TeleSINT](https://t.me/telesint_bot?start={clean_tg})\n"
            text += f"• [EyeOfGod](https://t.me/EyeOfGod_bot?start={clean_tg})\n"
        
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
        return

    # 6. УЛУЧШЕННЫЙ EMAIL OSINT
    if "@" in q and "." in q:
        bot.reply_to(m, "⏳ Провожу глубокий OSINT по email...")
        
        text = f"📧 **Email OSINT:** `{q}`\n\n"
        
        try:
            r = requests.get(f"https://emailrep.io/{q}", timeout=10)
            if r.status_code == 200:
                data = r.json()
                rep = data.get("reputation", "unknown")
                suspicious = data.get("suspicious", False)
                references = data.get("references", 0)
                
                text += f"📊 **Репутация:** {rep.upper()}\n"
                text += f"⚠️ **Подозрительный:** {'Да' if suspicious else 'Нет'}\n"
                text += f"🔗 **Упоминаний в сети:** {references}\n"
                
                details = data.get("details", {})
                if details.get("disposable"): text += "🗑 **Одноразовый:** Да\n"
                if details.get("credentials_leaked"): text += "🔓 **Пароли утекли:** Да\n"
                if details.get("data_breach"): text += "💾 **В утечках:** Да\n"
                if details.get("profiles"): text += f"👤 **Профили:** {', '.join(details['profiles'])}\n"
                
                text += "\n"
        except:
            pass
        
        text += "🔗 **Глубокая проверка:**\n"
        text += f"• [HaveIBeenPwned](https://haveibeenpwned.com/account/{q}) — проверить утечки\n"
        text += f"• [IntelX](https://intelx.io/?s={q}) — поиск в базах и DarkNet\n"
        text += f"• [Google](https://www.google.com/search?q=%22{q}%22) — упоминания\n"
        text += f"• [Hunter.io](https://hunter.io/search/{q}) — корпоративные связи\n"
        
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
        return

    # 7. Никнейм (Соцсети)
    if "@" in q or re.match(r"^[a-zA-Z0-9_]{3,32}$", q):
        nick = q.replace("@", "")
        bot.reply_to(m, f"⏳ Ищу данные по нику: {nick}...")
        text = f"🔎 Результаты для: `{nick}`\n\n"
        for name, url in SITES.items():
            text += f"🔗 {name}: {url.format(nick)}\n"
        text += f"\n🌐 Google: https://www.google.com/search?q=%22{nick}%22"
        bot.reply_to(m, text, parse_mode="Markdown")
        return

print("Меню-бот запущен!")
bot.polling(none_stop=True)
