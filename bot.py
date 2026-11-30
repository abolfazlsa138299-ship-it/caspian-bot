import html
import json
import re
import urllib.parse
import urllib.request

BOT_TOKEN = "9268228114:AAFpg07l6AjXfu5TtdNirukEUZZiLzCBC2Y"
CHANNEL_ID = "@proxy_caspian"
SOURCE_CHANNEL = "iRoProxy"


def clean_proxy_url(raw_url):
    """تمیز کردن انواع لینک‌های پروکسی (MTProto و Socks5)"""
    try:
        raw_url = html.unescape(raw_url).strip()
        parsed = urllib.parse.urlparse(raw_url)
        # تبدیل پارامترها به حروف کوچک تا هیچ پارامتری از دست نره
        qs = {
            k.lower(): v
            for k, v in urllib.parse.parse_qs(parsed.query).items()
        }

        server = qs.get("server", [""])[0].strip()
        port = qs.get("port", [""])[0].strip()
        secret = qs.get("secret", [""])[0].strip()

        if server and port and secret:
            return f"https://t.me/proxy?server={server}&port={port}&secret={secret}"

        # در صورتی که پروکسی socks5 باشه
        user = qs.get("user", [""])[0].strip()
        password = qs.get("pass", [""])[0].strip()
        if server and port:
            if user:
                return f"https://t.me/socks?server={server}&port={port}&user={user}&pass={password}"
            return f"https://t.me/socks?server={server}&port={port}"
    except Exception as e:
        pass
    return None


def fetch_iroproxy_proxies():
    """استخراج تمام پروکسی‌های کانال iRoProxy با الگوهای مختلف"""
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

        # پوشش تمام انواع لینک‌های پروکسی (t.me, telegram.me, tg://)
        raw_links = re.findall(
            r'(?:https?://(?:t\.me|telegram\.me)/(?:proxy|socks)\?[^\s"\'<>]+|tg://(?:proxy|socks)\?[^\s"\'<>]+)',
            content,
            re.IGNORECASE,
        )

        print(f"DEBUG: Found {len(raw_links)} raw link candidates.")

        collected = []
        seen = set()

        for link in reversed(raw_links):
            cleaned = clean_proxy_url(link)
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                collected.append(cleaned)
                if len(collected) == 17:
                    break

        return list(reversed(collected))

    except Exception as e:
        print(f"Error fetching from @{SOURCE_CHANNEL}: {e}")
        return []


def create_keyboard(proxies):
    keyboard = []

    # ردیف ۱: ۲ دکمه اول
    row1 = []
    if len(proxies) >= 1:
        row1.append({"text": "Connect 1", "url": proxies[0]})
    if len(proxies) >= 2:
        row1.append({"text": "Connect 2", "url": proxies[1]})
    if row1:
        keyboard.append(row1)

    # ردیف‌های بعدی: ۳ تایی
    remaining = proxies[2:]
    for i in range(0, len(remaining), 3):
        chunk = remaining[i : i + 3]
        row = []
        for idx, proxy_url in enumerate(chunk):
            btn_num = 3 + i + idx
            row.append({"text": f"Connect {btn_num}", "url": proxy_url})
        keyboard.append(row)

    # دکمه عضویت کاسپین در پایین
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
            resp_data = json.loads(res.read().decode("utf-8"))
            if resp_data.get("ok"):
                print("SUCCESS: Post successfully sent to Caspian Channel!")
            else:
                print(f"TELEGRAM API ERROR: {resp_data}")
    except Exception as e:
        print(f"FAILED TO SEND: {e}")


def main():
    print(f"Fetching proxies exclusively from @{SOURCE_CHANNEL}...")
    proxies = fetch_iroproxy_proxies()

    if not proxies:
        print("RESULT: No fresh proxies found right now.")
        return

    print(f"RESULT: Extracted {len(proxies)} valid proxies. Posting now...")
    send_to_channel(proxies)


if __name__ == "__main__":
    main()
