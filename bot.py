import html
import json
import re
import urllib.request

# ==========================================
# تنظیمات اختصاصی کانال و ربات کاسپین
# ==========================================
BOT_TOKEN = "9268228114:AAFpg07l6AjXfu5TtdNirukEUZZiLzCBC2Y"
CHANNEL_ID = "@proxy_caspian"
SOURCE_CHANNEL = "iRoProxy"


def extract_proxies(text_content):
    """استخراج مستقیم و ضدگلوله پروکسی‌ها بدون تأثیرپذیری از باگ‌های وب"""
    # رمزگشایی کدهای HTML و کاراکترهای &amp;
    text = html.unescape(text_content)
    text = html.unescape(text).replace("&amp;", "&")

    # پیدا کردن تمامی لینک‌های پروکسی
    pattern = r'(?:https?://(?:t\.me|telegram\.me)/(?:proxy|socks)\?[^\s"\'<>]+|tg://(?:proxy|socks)\?[^\s"\'<>]+)'
    raw_links = re.findall(pattern, text, re.IGNORECASE)

    collected = []
    seen = set()

    for link in raw_links:
        # استخراج دقیق مشخصات سرور، پورت و سکرت
        server_m = re.search(r"[?&]server=([^&\"\'\s#]+)", link, re.I)
        port_m = re.search(r"[?&]port=([^&\"\'\s#]+)", link, re.I)
        secret_m = re.search(r"[?&]secret=([^&\"\'\s#]+)", link, re.I)

        if server_m and port_m and secret_m:
            server = server_m.group(1).strip()
            port = port_m.group(1).strip()
            secret = secret_m.group(1).strip()

            clean_url = (
                f"https://t.me/proxy?server={server}&port={port}&secret={secret}"
            )
            if clean_url not in seen:
                seen.add(clean_url)
                collected.append(clean_url)

        elif server_m and port_m:
            # پروکسی‌های Socks5
            server = server_m.group(1).strip()
            port = port_m.group(1).strip()
            user_m = re.search(r"[?&]user=([^&\"\'\s#]+)", link, re.I)
            pass_m = re.search(r"[?&]pass=([^&\"\'\s#]+)", link, re.I)
            user = user_m.group(1).strip() if user_m else ""
            pwd = pass_m.group(1).strip() if pass_m else ""

            if user:
                clean_url = f"https://t.me/socks?server={server}&port={port}&user={user}&pass={pwd}"
            else:
                clean_url = f"https://t.me/socks?server={server}&port={port}"

            if clean_url not in seen:
                seen.add(clean_url)
                collected.append(clean_url)

    return collected


def fetch_latest_post_proxies():
    """دریافت پروکسی‌های آخرین پست منتشر شده کانال iRoProxy"""
    url = f"https://t.me/s/{SOURCE_CHANNEL}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            content = response.read().decode("utf-8")

        # تفکیک پست‌ها برای استخراج دقیق از جدیدترین پست
        messages = content.split("tgme_widget_message_wrap")

        # جستجو از آخرین پست به سمت قبل
        for msg in reversed(messages):
            proxies = extract_proxies(msg)
            if proxies:
                print(
                    f"SUCCESS: Extracted {len(proxies)} proxies from the latest post!"
                )
                return proxies[:17]  # حداکثر ۱۷ پروکسی

        # در صورتی که ساختار پیام‌ها یکسره بود
        all_proxies = extract_proxies(content)
        if all_proxies:
            return all_proxies[-17:]

        return []

    except Exception as e:
        print(f"Error fetching from @{SOURCE_CHANNEL}: {e}")
        return []


def create_keyboard(proxies):
    """چیدمان دکمه‌ها: ۲ دکمه بالا، ردیف‌های ۳ تایی، و دکمه عضویت کاسپین"""
    keyboard = []

    # ردیف ۱: ۲ دکمه اول
    row1 = []
    if len(proxies) >= 1:
        row1.append({"text": "Connect 1", "url": proxies[0]})
    if len(proxies) >= 2:
        row1.append({"text": "Connect 2", "url": proxies[1]})
    if row1:
        keyboard.append(row1)

    # ردیف‌های بعد: ۳ تایی
    remaining = proxies[2:]
    for i in range(0, len(remaining), 3):
        chunk = remaining[i : i + 3]
        row = []
        for idx, proxy_url in enumerate(chunk):
            btn_num = 3 + i + idx
            row.append({"text": f"Connect {btn_num}", "url": proxy_url})
        keyboard.append(row)

    # دکمه عریض پایین برای عضویت
    keyboard.append(
        [
            {
                "text": "⚡️ عضویت در کانال کاسپین ⚡️",
                "url": "https://t.me/proxy_caspian",
            }
        ]
    )

    return {"inline_keyboard": keyboard}


def send_to_channel(proxies):
    """ارسال مستقیم به کانال کاسپین"""
    text = (
        "⚡️ <b>پروکسی‌های پرسرعت و ضد فیلتر کاسپین</b>\n\n"
        "▫️ پینگ پایین و اتصال فوری\n"
        "▫️ مناسب همراه اول، ایرانسل، رایتل و وای فای\n"
        "▫️ بدون افت سرعت در دانلود و تماشای ویدیو\n\n"
        "💡 برای اتصال روی دکمه‌های زیر کلیک کنید:\n\n"
        "🆔 @proxy_caspian"
    )

    reply_markup = create_keyboard(proxies)

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": reply_markup,
        "disable_web_page_preview": True,
    }

    send_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        send_url, data=data, headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            res_json = json.loads(res.read().decode("utf-8"))
            if res_json.get("ok"):
                print("SUCCESS: Post published to Caspian Channel!")
            else:
                print(f"Telegram API Error: {res_json}")
    except Exception as e:
        print(f"Failed to send to Telegram: {e}")


def main():
    print(f"Checking for latest proxies from @{SOURCE_CHANNEL}...")
    proxies = fetch_latest_post_proxies()

    if not proxies:
        print("RESULT: No valid proxies found.")
        return

    print(
        f"RESULT: Found {len(proxies)} clean proxies. Sending to Caspian Channel..."
    )
    send_to_channel(proxies)


if __name__ == "__main__":
    main()
