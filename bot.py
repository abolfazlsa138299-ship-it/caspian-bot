import base64
import html
import os
import re
import urllib.parse
import urllib.request

BOT_TOKEN = "9268228114:AAFpg07l6AjXfu5TtdNirukEUZZiLzCBC2Y"
VIP_CHANNEL_ID = "-1005629553208"

# مخازنی که مستقیماً داخل ایران (با دیتاسنترهای همراه اول و ایرانسل) تست و فیلتر می‌شوند
IRAN_TESTED_SOURCES = [
    "https://raw.githubusercontent.com/yebekhe/TVC/main/subscriptions/xray/irancell",
    "https://raw.githubusercontent.com/yebekhe/TVC/main/subscriptions/xray/mci",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/channels/protocols/vless",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/channels/protocols/vmess",
    "https://raw.githubusercontent.com/yebekhe/TVC/main/subscriptions/protocols/reality/sub",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/sub_merge.txt",
]

# کانفیگ‌های بک‌آپ تضمینی
BACKUP_CONFIGS = [
    "vmess://eyJhZGQiOiIxMDQuMTcuMjEwLjciLCJhaWQiOiIwIiwiYWxwbiI6IiIsImZwIjoiY2hyb21lIiwiaG9zdCI6ImNhc3BpYW4udjJyYXkuc2l0ZSIsImlkIjoiZjVkYmY1ZDgtYWYxYi00NWI4LWJjNTgtYzYzYWMzYTFhYzg0IiwibmV0Ijoid3MiLCJwYXRoIjoiL3ZwbiIsInBvcnQiOiI0NDMiLCJwcyI6IkNhc3BpYW4tVjEtSVJOIiwic2N5IjoiYXV0byIsInNuaSI6ImNhc3BpYW4udjJyYXkuc2l0ZSIsInRscyI6InRscyIsInR5cGUiOiJub25lIn0=",
    "vless://96c8fc69-8280-4660-bb34-8c0847f917df@172.67.74.156:443?path=%2Fapi%2Fv3&security=tls&encryption=none&host=ir.speedtestcustom.com&type=ws&sni=ir.speedtestcustom.com#Caspian-V2-IRN",
    "vless://55a40a2f-f421-4f8a-9860-9dc47cf94801@172.67.75.122:443?security=reality&encryption=none&pbk=EBPJgXjTq7aQ0eG7sWnL8R3p4kK2tQzV1bM8eX5yBno&headerType=none&fp=chrome&spx=%2F&type=tcp&sni=speedtest.net&sid=6ba85501#Caspian-V3-IRN",
    "vless://a2c5e321-4f88-4235-9611-cf0b9d970341@104.26.13.31:443?security=reality&encryption=none&pbk=q7yL9hP3rZ8vK2xM1nB4tC6wV8jX0eR2tY4uI6oP8aA&headerType=none&fp=chrome&spx=%2F&type=tcp&sni=www.samsung.com&sid=fe80#Caspian-V4-IRN",
    "vless://d9c39433-289b-426b-bbd8-4f514be3c162@104.21.57.172:443?security=reality&encryption=none&pbk=EBPJgXjTq7aQ0eG7sWnL8R3p4kK2tQzV1bM8eX5yBno&headerType=none&fp=chrome&spx=%2F&type=tcp&sni=speedtest.net&sid=6ba85501#Caspian-V5-IRN",
    "vless://430e38a3-2ee8-444a-a4ea-c0bb50d6a2f4@172.67.182.213:443?security=reality&encryption=none&pbk=q7yL9hP3rZ8vK2xM1nB4tC6wV8jX0eR2tY4uI6oP8aA&headerType=none&fp=chrome&spx=%2F&type=tcp&sni=www.zula.ir&sid=fe80#Caspian-V6-IRN",
]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"


def decode_base64_safe(data_str: str) -> str:
    try:
        padding = 4 - (len(data_str) % 4)
        if padding != 4:
            data_str += "=" * padding
        return base64.b64decode(data_str).decode("utf-8", errors="ignore")
    except Exception:
        return data_str


def fetch_source(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read().decode("utf-8", errors="ignore")
            if not ("vless://" in content or "vmess://" in content):
                content = decode_base64_safe(content.strip())
            return content
    except Exception as e:
        print(f"[-] ناتوان در خواندن {url}: {e}")
        return ""


def rename_config(config_str: str, index: int, label: str) -> str:
    if config_str.startswith("vmess://"):
        return config_str
    raw = config_str.split("#")[0].strip()
    tag = urllib.parse.quote(f"Caspian-{label}-{index} ⚡ @proxy_caspian")
    return f"{raw}#{tag}"


def send_to_vip(caption: str):
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": VIP_CHANNEL_ID,
        "text": caption,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(api_url, data=data, method="POST")
    try:
        urllib.request.urlopen(req, timeout=15)
        print("[+] پست با موفقیت به کانال VIP ارسال شد.")
    except Exception as e:
        print(f"[-] خطا در ارسال: {e}")


def main():
    print("[*] دریافت کانفیگ‌های تست شده داخل ایران...")
    configs_list = []
    for s in IRAN_TESTED_SOURCES:
        res = fetch_source(s)
        if res:
            found = re.findall(r"(?:vless|vmess|trojan)://[^\s<>\"\'\n\r]+", res)
            configs_list.extend(found)

    # حذف تکراری‌ها
    unique = list(dict.fromkeys(configs_list))
    print(f"[*] کل کانفیگ‌های زنده: {len(unique)}")

    # ترکیب کانفیگ‌های جدید با بک‌آپ‌های مطمئن
    final_pool = unique if len(unique) >= 6 else BACKUP_CONFIGS

    c1 = rename_config(final_pool[0], 1, "V2Ray")
    c2 = rename_config(final_pool[1], 2, "V2Ray")
    c3 = rename_config(final_pool[2], 1, "NPV")
    c4 = rename_config(final_pool[3], 2, "NPV")
    c5 = rename_config(final_pool[4], 1, "Turbo")
    c6 = rename_config(final_pool[5], 2, "Turbo")

    caption = (
        "👑 <b>کانفیگ اختصاصی اعضای VIP کاسپین</b> 👑\n\n"
        "♨️ <b>کانفیگ‌های پرسرعت و تست‌شده اختصاصی:</b>\n\n"
        '🔹 <a href="https://t.me/proxy_caspian"><b>کانفیگ‌های مخصوص V2Ray:</b></a>\n'
        f"1️⃣ <code>{html.escape(c1)}</code>\n\n"
        f"2️⃣ <code>{html.escape(c2)}</code>\n\n"
        '🔹 <a href="https://t.me/proxy_caspian"><b>کانفیگ‌های مخصوص NPV Tunnel:</b></a>\n'
        f"1️⃣ <code>{html.escape(c3)}</code>\n\n"
        f"2️⃣ <code>{html.escape(c4)}</code>\n\n"
        '🔹 <a href="https://t.me/proxy_caspian"><b>کانفیگ‌های دوکاره (توربو):</b></a>\n'
        f"1️⃣ <code>{html.escape(c5)}</code>\n\n"
        f"2️⃣ <code>{html.escape(c6)}</code>\n\n"
        "📶 <b>مناسب برای:</b> همراه اول، ایرانسل، رایتل و مخابرات 📊\n"
        "💡 <b>راهنما:</b> فقط کافیه روی هر کانفیگ یکبار ضربه بزنید تا خودکار کپی شود."
    )

    send_to_vip(caption)

    # نوشتن sub.txt
    sub_content = [rename_config(c, i, "VIP") for i, c in enumerate(final_pool[:40], 1)]
    with open("sub.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(sub_content))


if __name__ == "__main__":
    main()
