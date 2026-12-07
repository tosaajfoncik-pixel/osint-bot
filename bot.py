import telebot
from telebot import types
import requests
import re
import os
import socket
import dns.resolver
import whois
import qrcode
from PIL import Image
from PIL.ExifTags import TAGS
from bs4 import BeautifulSoup
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import io

# ВСТАВЬ СЮДА НОВЫЙ ТОКЕН!
BOT_TOKEN = "9266145572:AAEn3oNieS_qjJ3QGvw5dlxRmX4K-GH-fYw" 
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

SITES = {"VK": "https://vk.com/{}", "Instagram": "https://instagram.com/{}", "Twitter": "https://twitter.com/{}", "TikTok": "https://tiktok.com/@{}", "GitHub": "https://github.com/{}", "Steam": "https://steamcommunity.com/id/{}"}
PHOTO_URL = "https://i.imgur.com/HVfJaho.jpeg"

def get_main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_search = types.InlineKeyboardButton("🕵️ Поиск по нику", callback_data="menu_search")
    btn_phone = types.InlineKeyboardButton("📞 Инфо по номеру", callback_data="menu_phone")
    btn_auto = types.InlineKeyboardButton("🚘 Проверка авто", callback_data="menu_auto")
    btn_domain = types.InlineKeyboardButton("🌐 Инфо по домену", callback_data="menu_domain")
    btn_ip = types.InlineKeyboardButton("📍 Инфо по IP", callback_data="menu_ip")
    btn_tg = types.InlineKeyboardButton("✈️ Пробив TG", callback_data="menu_tg")
    btn_leaks = types.InlineKeyboardButton("📧 Проверка Email", callback_data="menu_leaks")
    btn_qr = types.InlineKeyboardButton("🔲 Создать QR", callback_data="menu_qr")
    btn_help = types.InlineKeyboardButton("💬 Связь с админом", url="https://t.me/f4lout")
    markup.add(btn_search, btn_phone, btn_auto, btn_domain, btn_ip, btn_tg, btn_leaks, btn_qr, btn_help)
    return markup

@bot.message_handler(commands=["start"])
def start(m):
    caption = "💀 Добро пожаловать в **Приват такопи**.\nВыбери модуль или отправь фото для EXIF-анализа:"
    try: 
        bot.send_photo(m.chat.id, PHOTO_URL, caption=caption, parse_mode="Markdown", reply_markup=get_main_menu())
    except: 
        bot.send_message(m.chat.id, caption, parse_mode="Markdown", reply_markup=get_main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    bot.answer_callback_query(call.id)
    if call.data == "menu_search": bot.send_message(call.message.chat.id, "Отправь никнейм (например, @durov).")
    elif call.data == "menu_phone": bot.send_message(call.message.chat.id, "Отправь номер телефона (например, +79001234567).")
    elif call.data == "menu_auto": bot.send_message(call.message.chat.id, "Отправь VIN-код (17 символов) или госномер.")
    elif call.data == "menu_domain": bot.send_message(call.message.chat.id, "Отправь домен (например, google.com). Я сделаю DNS и WHOIS запрос.")
    elif call.data == "menu_ip": bot.send_message(call.message.chat.id, "Отправь IP-адрес (например, 8.8.8.8).")
    elif call.data == "menu_tg": bot.send_message(call.message.chat.id, "Отправь Telegram ID (число) или @username.")
    elif call.data == "menu_leaks": bot.send_message(call.message.chat.id, "Отправь email для проверки.")
    elif call.data == "menu_qr": bot.send_message(call.message.chat.id, "Отправь текст или ссылку, и я сгенерирую QR-код.")

# --- EXIF АНАЛИЗ ФОТО ---
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    bot.reply_to(m, "⏳ Скачиваю фото и ищу метаданные...")
    try:
        file_info = bot.get_file(m.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        image = Image.open(io.BytesIO(downloaded_file))
        exif_data = image._getexif()
        
        if not exif_data:
            bot.reply_to(m, "❌ В этом фото нет метаданных EXIF (Telegram сжимает фото).")
            return
            
        text = "📸 **EXIF-Анализ фото:**\n\n"
        lat, lon = None, None
        
        for tag, value in exif_data.items():
            tag_name = TAGS.get(tag, tag)
            if tag_name == "Make": text += f"📱 **Производитель:** {value}\n"
            if tag_name == "Model": text += f"📱 **Модель:** {value}\n"
            if tag_name == "DateTimeOriginal": text += f"🕒 **Дата съемки:** {value}\n"
            if tag_name == "GPSInfo": 
                def convert_to_degrees(value):
                    d, m, s = value
                    return float(d) + (float(m) / 60.0) + (float(s) / 3600.0)
                gps_data = {TAGS.get(k): v for k, v in exif_data[tag].items()}
                if 'GPSLatitude' in gps_data and 'GPSLongitude' in gps_data:
                    lat = convert_to_degrees(gps_data['GPSLatitude'])
                    if gps_data.get('GPSLatitudeRef') == 'S': lat = -lat
                    lon = convert_to_degrees(gps_data['GPSLongitude'])
                    if gps_data.get('GPSLongitudeRef') == 'W': lon = -lon
                    
        if lat and lon:
            text += f"\n📍 **Координаты:** {lat}, {lon}\n"
            text += f"🗺 [Яндекс Карты](https://yandex.ru/maps/?pt={lon},{lat}&z=15&l=map)\n"
            text += f"🗺 [Google Maps](https://www.google.com/maps?q={lat},{lon})"
        else:
            text += "\n📍 *GPS-координаты не найдены.*"
            
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
    except Exception as e:
        bot.reply_to(m, f"❌ Ошибка при чтении фото: {e}")

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    q = m.text.strip()
    
    # 1. АВТОПРОБИВ
    if re.match(r"^[A-Z0-9]{17}$", q, re.IGNORECASE) or re.match(r"^[А-ЯA-Z]\d{3}[А-ЯA-Z]{2}\d{2,3}$", q, re.IGNORECASE):
        text = f"🚗 **Автопробив по:** `{q}`\n\n1️⃣ **Автотека:**\nhttps://autoteka.ru/search/?q={q}\n\n2️⃣ **Госуслуги:**\nhttps://www.gosuslugi.ru/10057/1\n\n3️⃣ **Реестр залогов:**\nhttps://reestr-zalogov.ru/search/index\n\n4️⃣ **ГИБДД:**\nhttps://гибдд.рф/check/auto\n\n5️⃣ **ФНП:**\nhttps://www.fssp.gov.ru/iss/ip"
        bot.reply_to(m, text, parse_mode="Markdown")
        return

    # 2. ДОМЕН (DNS + WHOIS)
    if re.match(r"^[a-zA-Z0-9][a-zA-Z0-9\-]{1,61}[a-zA-Z0-9]\.[a-zA-Z]{2,}$", q):
        bot.reply_to(m, "⏳ Запрашиваю DNS и WHOIS...")
        text = f"🌐 **Домен:** `{q}`\n\n"
        try:
            resolver = dns.resolver.Resolver(configure=False)
            resolver.nameservers = ['8.8.8.8', '8.8.4.4']
            result = resolver.resolve(q, 'A')
            text += "📡 **IP-адреса (DNS):**\n"
            for ipval in result: text += f"• `{ipval.to_text()}`\n"
        except: text += "📡 **IP-адреса (DNS):** Не найдены\n"
        
        try:
            w = whois.whois(q)
            text += f"\n👤 **Владелец:** {w.get('org', w.get('name', 'Скрыто'))}\n"
            text += f"📅 **Создан:** {w.get('creation_date', 'Неизвестно')}\n"
            text += f"🗓 **Истекает:** {w.get('expiration_date', 'Неизвестно')}\n"
        except: text += "\n❌ WHOIS данные недоступны."
        
        bot.reply_to(m, text, parse_mode="Markdown")
        return

    # 3. НОМЕРОГРАМ
    if re.match(r"^\+?\d{10,15}$", q):
        bot.reply_to(m, "⏳ Анализирую номер...")
        clean_num = re.sub(r"\D", "", q)
        text = f"📱 **Номер:** `{q}`\n\n"
        text += f"🔗 **VK:** https://vk.com/search?c%5Bq%5D={clean_num}&c%5Bsection%5D=people\n"
        text += f"🔗 **WhatsApp:** https://wa.me/{clean_num}\n"
        text += f"🔗 **Telegram:** https://t.me/+{clean_num}\n"
        text += f"🔗 **Viber:** viber://chat?number=%2B{clean_num}\n"
        text += f"🔗 **OK.ru:** https://ok.ru/search?st.query={clean_num}\n"
        text += f"🔗 **GetContact:** https://getcontact.com/ru/search/{clean_num}\n"
        text += f"🔗 **Truecaller:** https://www.truecaller.com/search/ru/{clean_num}"
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
        return

    # 4. IP
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", q):
        bot.reply_to(m, "⏳ Собираю полную информацию об IP...")
        try:
            r = requests.get(f"http://ip-api.com/json/{q}?fields=status,message,country,regionName,city,zip,lat,lon,timezone,isp,org,as,proxy,hosting,query", timeout=5).json()
            if r.get("status") == "success":
                lat = r.get('lat', 0); lon = r.get('lon', 0)
                text = f"🌍 **IP Инфо:** `{q}`\n\n"
                text += f"🏳️ **Страна:** {r.get('country', '-')} ({r.get('regionName', '-')})\n"
                text += f"🏙 **Город:** {r.get('city', '-')} (Индекс: {r.get('zip', '-')})\n"
                text += f"📡 **Провайдер (ISP):** {r.get('isp', '-')}\n"
                text += f"🏢 **Организация:** {r.get('org', '-')}\n"
                text += f"🕒 **Часовой пояс:** {r.get('timezone', '-')}\n"
                text += f"📍 **Координаты:** {lat}, {lon}\n\n"
                if r.get('proxy') or r.get('hosting'): text += "⚠️ **Внимание:** Это хостинг или VPN!\n\n"
                text += "🗺 **Посмотреть на карте:**\n"
                text += f"📍 [Яндекс Карты](https://yandex.ru/maps/?pt={lon},{lat}&z=12&l=map)\n"
                text += f"📍 [Google Maps](https://www.google.com/maps?q={lat},{lon})\n"
                text += f"📍 [2ГИС](https://2gis.ru/geo/{lon},{lat})"
                bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
            else:
                bot.reply_to(m, f"❌ Не удалось найти данные для IP `{q}`.", parse_mode="Markdown")
        except: bot.reply_to(m, "❌ Ошибка при запросе к базе IP.")
        return

    # 5. TELEGRAM ID
    if re.fullmatch(r"\d{5,12}", q) or q.startswith("@"):
        clean_tg = q.replace("@", "")
        bot.reply_to(m, f"⏳ Пробиваю Telegram: {clean_tg}...")
        text = f"✈️ **Telegram-пробив:** `{clean_tg}`\n\n"
        if clean_tg.isdigit():
            text += f"🆔 **ID:** `{clean_tg}`\n🔗 **Ссылка:** tg://user?id={clean_tg}\n\n"
        else:
            text += f"👤 **Юзернейм:** @{clean_tg}\n🔗 **Ссылка:** https://t.me/{clean_tg}\n"
            try:
                r = requests.get(f"https://t.me/{clean_tg}", timeout=5)
                if "tgme_page_title" in r.text:
                    title = re.search(r'tgme_page_title[^>]*>([^<]+)', r.text)
                    if title: text += f"📝 **Имя:** {title.group(1)}\n"
                    text += "✅ Аккаунт существует.\n"
                else: text += "❌ Аккаунт не найден или скрыт.\n"
            except: pass
        text += "\n🔗 **Проверить:**\n"
        text += f"• [TeleSINT](https://t.me/telesint_bot?start={clean_tg})\n• [EyeOfGod](https://t.me/EyeOfGod_bot?start={clean_tg})"
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
        return

    # 6. EMAIL OSINT
    if "@" in q and "." in q:
        bot.reply_to(m, "⏳ Провожу глубокий OSINT по email...")
        text = f"📧 **Email OSINT:** `{q}`\n\n"
        try:
            r = requests.get(f"https://emailrep.io/{q}", timeout=10)
            if r.status_code == 200:
                data = r.json()
                text += f"📊 **Репутация:** {data.get('reputation', 'unknown').upper()}\n"
                text += f"⚠️ **Подозрительный:** {'Да' if data.get('suspicious') else 'Нет'}\n"
                text += f"🔗 **Упоминаний:** {data.get('references', 0)}\n"
                details = data.get("details", {})
                if details.get("disposable"): text += "🗑 **Одноразовый:** Да\n"
                if details.get("credentials_leaked"): text += "🔓 **Пароли утекли:** Да\n"
                if details.get("profiles"): text += f"👤 **Профили:** {', '.join(details['profiles'])}\n"
                text += "\n"
        except: pass
        text += "🔗 **Проверить:**\n"
        text += f"• [HaveIBeenPwned](https://haveibeenpwned.com/account/{q})\n• [IntelX](https://intelx.io/?s={q})\n• [Hunter.io](https://hunter.io/search/{q})"
        bot.reply_to(m, text, parse_mode="Markdown", disable_web_page_preview=True)
        return

    # 7. ГЕНЕРАТОР QR-КОДА
    if q.startswith("menu_qr") or (len(q) > 2 and not q.startswith("@")):
        try:
            qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
            qr.add_data(q)
            qr.make(fit=True)
            img = qr.make_image(fill='black', back_color='white')
            
            bio = io.BytesIO()
            bio.name = 'qrcode.png'
            img.save(bio, 'PNG')
            bio.seek(0)
            
            bot.send_photo(m.chat.id, bio, caption=f"🔲 QR-код для: `{q}`", parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(m, f"❌ Ошибка генерации QR: {e}")
        return

    # 8. НИКНЕЙМ
    if re.match(r"^[a-zA-Z0-9_]{3,32}$", q):
        nick = q.replace("@", "")
        bot.reply_to(m, f"⏳ Ищу данные по нику: {nick}...")
        text = f"🔎 Результаты для: `{nick}`\n\n"
        for name, url in SITES.items():
            text += f"🔗 {name}: {url.format(nick)}\n"
        text += f"\n🌐 Google: https://www.google.com/search?q=%22{nick}%22"
        bot.reply_to(m, text, parse_mode="Markdown")
        return

print("Мега-бот запущен!")
bot.polling(none_stop=True)
