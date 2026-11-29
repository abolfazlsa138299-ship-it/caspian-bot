import os
import json
import logging
import threading
import urllib.request
import base64
import time
from flask import Flask, Response
import telebot
from telebot import types

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9268228114:AAFpg07l6AjXfu5TtdNirukEUZZiLzCBC2Y")
VIP_CHANNEL_LINK = "https://t.me/+kRHTDOtFljQ1NzBk"
ADMIN_ID = 9224931872
DATA_FILE = "data.json"
SUB_DIRECT_URL = "https://caspian-bot-c0b6.onrender.com/sub"
AUDIO_URL = "https://sedatoseda.com/wp-content/uploads/one-two-three-four-3.mp3"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)
data_lock = threading.Lock()

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"users": {}}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"users": {}}

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logging.error(f"Save error: {e}")

# چیدمان دقیق دکمه‌ها طبق عکس ارسالی شما با ساختار استاندارد KeyboardButton
def get_main_keyboard(is_admin=False):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    b_link = types.KeyboardButton("🔗 دریافت لینک دعوت اختصاصی")
    b_claim = types.KeyboardButton("🎁 صندوق دریافت جوایز")
    b_stats = types.KeyboardButton("📊 آمار دعوت و جوایز من")
    b_audio = types.KeyboardButton("🎙 فایل قدردانی")
    b_channel = types.KeyboardButton("⚡️ عضویت در کانال اصلی کاسپین")
    b_support = types.KeyboardButton("🛠 ارتباط با پشتیبانی")
    
    markup.row(b_link)
    markup.row(b_claim)
    markup.row(b_stats, b_audio)
    markup.row(b_channel, b_support)
    
    if is_admin:
        b_admin1 = types.KeyboardButton("🏆 آمار و مدیریت ربات")
        b_admin2 = types.KeyboardButton("🧪 تست ساب‌اسکریپشن (مدیریت)")
        markup.row(b_admin1, b_admin2)
        
    return markup

@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = message.from_user.id
    first_name = message.from_user.first_name or "کاربر گرامی"
    user_str = str(user_id)

    with data_lock:
        data = load_data()
        if user_str not in data["users"]:
            data["users"][user_str] = {
                "invites": 0,
                "invited_by": None,
                "first_name": first_name,
                "claimed_5": False,
                "claimed_10": False
            }
            args = message.text.split()
            if len(args) > 1 and args[1].isdigit():
                ref_id = args[1]
                if ref_id != user_str and ref_id in data["users"]:
                    data["users"][user_str]["invited_by"] = ref_id
                    data["users"][ref_id]["invites"] += 1
                    save_data(data)
                    try:
                        count = data["users"][ref_id]["invites"]
                        bot.send_message(
                            int(ref_id),
                            f"🎉 <b>یک عضو جدید با لینک اختصاصی شما پیوست!</b>\n\n"
                            f"👤 کاربر: <b>{first_name}</b>\n"
                            f"📊 مجموع دعوت‌های معتبر شما: <b>{count} نفر</b>\n\n"
                            f"⚡️ <i>با تشکر از همراهی و حمایت شما از مجموعه کاسپین.</i>"
                        )
                        check_rewards(int(ref_id), count, data)
                    except Exception:
                        pass
        save_data(data)

    welcome_text = (
        "به ربات رسمی جوایز پروکسی کاسپین خوش آمدید! ⚡️\n\n"
        "🎁 <b>طرح دعوت و دریافت فیلترشکن رایگان (بدون قرعه‌کشی):</b>\n"
        "🔹 با دعوت ۵ نفر ⬅️ عضویت دائمی در «کانال اختصاصی VIP»\n"
        "🔹 با دعوت ۱۰ نفر ⬅️ دریافت «ساب‌اسکریپشن هوشمند کاسپین» (آپدیت خودکار)\n\n"
        "👇 <b>جهت استفاده از امکانات، از منوی زیر انتخاب کنید:</b>"
    )
    is_admin = (user_id == ADMIN_ID)
    bot.send_message(user_id, welcome_text, reply_markup=get_main_keyboard(is_admin))

@bot.message_handler(func=lambda msg: msg.text == "🔗 دریافت لینک دعوت اختصاصی")
def handle_link(message):
    user_id = message.from_user.id
    bot_username = bot.get_me().username
    link = f"https://t.me/{bot_username}?start={user_id}"
    text = (
        f"⚜️ <b>لینک دعوت اختصاصی شما:</b>\n\n"
        f"<code>{link}</code>\n\n"
        f"📢 <b>متن آماده جهت فوروارد برای دوستان:</b>\n"
        f"➖➖➖➖➖➖➖➖➖➖\n"
        f"کانفیگ پرسرعت و اختصاصی، هدیه همیشگی مجموعه کاسپین ⚜️\n\n"
        f"دیگه نیازی به خرید فیلترشکن نداری! وارد ربات کاسپین شو و سرورهای رایگان تحویل بگیر:\n"
        f"👇👇\n"
        f"{link}"
    )
    bot.send_message(user_id, text)

@bot.message_handler(func=lambda msg: msg.text == "🎁 صندوق دریافت جوایز")
def handle_claim(message):
    user_id = message.from_user.id
    with data_lock:
        data = load_data()
        invites = data["users"].get(str(user_id), {}).get("invites", 0)

    if invites < 5:
        bot.send_message(
            user_id,
            f"🎁 <b>صندوق جوایز شما:</b>\n\n"
            f"شما تاکنون <b>{invites} نفر</b> را دعوت کرده‌اید.\n"
            f"برای بازگشایی «کانال اختصاصی VIP» به <b>{5 - invites} دعوت دیگر</b> نیاز دارید. ⏳"
        )
    elif 5 <= invites < 10:
        bot.send_message(
            user_id,
            f"🎁 <b>صندوق جوایز فعال شما:</b>\n\n"
            f"✅ <b>۱. لینک ورود به کانال اختصاصی VIP:</b>\n"
            f"🔗 {VIP_CHANNEL_LINK}\n\n"
            f"⏳ <b>۲. ساب‌اسکریپشن هوشمند:</b>\n"
            f"تنها <b>{10 - invites} دعوت دیگر</b> تا دریافت لینک اشتراک خودکار باقی‌مانده است."
        )
    else:
        bot.send_message(
            user_id,
            f"🎁 <b>صندوق جوایز کامل شما:</b>\n\n"
            f"✅ <b>۱. لینک ورود به کانال اختصاصی VIP:</b>\n"
            f"🔗 {VIP_CHANNEL_LINK}\n\n"
            f"✅ <b>۲. لینک ساب‌اسکریپشن هوشمند کاسپین:</b>\n"
            f"<code>{SUB_DIRECT_URL}</code>\n\n"
            f"🌹 <i>با سپاس بی‌کران از حمایت و همراهی همیشگی شما.</i>"
        )

@bot.message_handler(func=lambda msg: msg.text == "📊 آمار دعوت و جوایز من")
def handle_stats(message):
    user_id = message.from_user.id
    with data_lock:
        data = load_data()
        invites = data["users"].get(str(user_id), {}).get("invites", 0)

    text = f"📊 <b>گزارش وضعیت فعالیت شما:</b>\n\n👤 شناسه: <code>{user_id}</code>\n👥 کل دعوت‌های ثبت‌شده: <b>{invites} نفر</b>\n\n🎯 <b>وضعیت جوایز:</b>\n"
    if invites >= 10:
        text += "▫️ کانال اختصاصی VIP: فعال ✅\n▫️ ساب‌اسکریپشن هوشمند: فعال ✅\n\n⚡️ <i>شما به سقف تمام جوایز کاسپین دست یافته‌اید!</i>"
    elif invites >= 5:
        text += f"▫️ کانال اختصاصی VIP: فعال ✅\n▫️ ساب‌اسکریپشن هوشمند: {10 - invites} دعوت باقی‌مانده ⏳"
    else:
        text += f"▫️ کانال اختصاصی VIP: {5 - invites} دعوت باقی‌مانده ⏳\n▫️ ساب‌اسکریپشن هوشمند: {10 - invites} دعوت باقی‌مانده ⏳"
    bot.send_message(user_id, text)

@bot.message_handler(func=lambda msg: msg.text == "🎙 فایل قدردانی")
def handle_audio(message):
    user_id = message.from_user.id
    try:
        bot.send_audio(
            user_id,
            AUDIO_URL,
            caption="🌹 <b>پیام قدردانی مجموعه کاسپین</b> 🌹\n\nصمیمانه از اعتماد و همراهی شما سپاسگزاریم. ⚜️"
        )
    except Exception:
        bot.send_message(user_id, f"🌹 <b>پیام صوتی قدردانی مجموعه کاسپین:</b>\n\n🔗 شنیدن آنلاین:\n{AUDIO_URL}")

@bot.message_handler(func=lambda msg: msg.text == "⚡️ عضویت در کانال اصلی کاسپین")
def handle_channel(message):
    bot.send_message(
        message.from_user.id,
        "⚡️ <b>کانال رسمی پروکسی و کانفیگ کاسپین:</b>\n\n"
        "جهت دریافت تازه‌ترین پروکسی‌ها و اخبار سرورها، در کانال ما عضو شوید:\n\n"
        "👉 @proxy_caspian\n"
        "👉 @proxy_caspian"
    )

@bot.message_handler(func=lambda msg: msg.text == "🛠 ارتباط با پشتیبانی")
def handle_support(message):
    text = (
        "🛠 <b>پشتیبانی رسمی مجموعه کاسپین</b>\n\n"
        "در صورت بروز هرگونه مشکل یا سوال، با پشتیبان اختصاصی کاسپین در ارتباط باشید:\n\n"
        "👨‍💻 <b>آیدی پشتیبانی تلگرام:</b>\n"
        "👉 @poshtiban_proxy_caspian\n\n"
        "⚡️ <i>پیام شما در سریع‌ترین زمان ممکن پاسخ داده خواهد شد.</i>"
    )
    bot.send_message(message.from_user.id, text)

@bot.message_handler(func=lambda msg: msg.from_user.id == ADMIN_ID and msg.text == "🏆 آمار و مدیریت ربات")
def admin_stats(message):
    data = load_data()
    users = data.get("users", {})
    s1 = sum(1 for u in users.values() if 1 <= u.get("invites", 0) <= 4)
    s2 = sum(1 for u in users.values() if 5 <= u.get("invites", 0) <= 9)
    s3 = sum(1 for u in users.values() if u.get("invites", 0) >= 10)
    report = (
        f"👑 <b>پنل آمار مدیریت کاسپین:</b>\n\n"
        f"👥 کل کاربران: <b>{len(users)} نفر</b>\n"
        f"▫️ در حال تلاش VIP (۱ تا ۴): <b>{s1} نفر</b>\n"
        f"▫️ برندگان VIP (۵ تا ۹): <b>{s2} نفر</b>\n"
        f"▫️ برندگان ساب‌اسکریپشن (۱۰+): <b>{s3} نفر</b>"
    )
    bot.send_message(ADMIN_ID, report)

@bot.message_handler(func=lambda msg: msg.from_user.id == ADMIN_ID and msg.text == "🧪 تست ساب‌اسکریپشن (مدیریت)")
def admin_sub_test(message):
    bot.send_message(
        ADMIN_ID,
        f"👑 <b>لینک ساب‌اسکریپشن هوشمند کاسپین:</b>\n\n"
        f"<code>{SUB_DIRECT_URL}</code>\n\n"
        f"این لینک را مستقیماً در V2RayNG یا NPV Tunnel وارد کنید."
    )

def check_rewards(user_id, count, data):
    u = str(user_id)
    if count >= 5 and not data["users"][u].get("claimed_5", False):
        data["users"][u]["claimed_5"] = True
        bot.send_message(
            user_id,
            f"🎉 <b>تبریک فراوان! شما به ۵ دعوت موفق رسیدید.</b>\n\n"
            f"لینک عضویت در کانال اختصاصی تقدیم شما:\n{VIP_CHANNEL_LINK}"
        )
    if count >= 10 and not data["users"][u].get("claimed_10", False):
        data["users"][u]["claimed_10"] = True
        bot.send_message(
            user_id,
            f"👑 <b>تبریک ویژه! شما به ۱۰ دعوت رسیدید.</b>\n\n"
            f"لینک ساب‌اسکریپشن هوشمند و دائمی شما:\n<code>{SUB_DIRECT_URL}</code>"
        )

@app.route("/")
def index():
    return "Caspian Bot is Online ⚡️"

@app.route("/sub")
def serve_sub():
    try:
        url = "https://raw.githubusercontent.com/abolfazlsa138299-ship-it/caspian-bot/main/sub.txt"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read().decode("utf-8").strip()
        b64 = base64.b64encode(content.encode("utf-8")).decode("utf-8")
        return Response(b64, mimetype="text/plain; charset=utf-8")
    except Exception as e:
        return f"Error: {e}", 500

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    # ۱. استارت وب سرور
    threading.Thread(target=run_flask, daemon=True).start()
    
    # ۲. رفع قطعی تلگرام: حذف وبهوک‌های قبلی
    try:
        bot.remove_webhook()
        time.sleep(1)
    except Exception as e:
        logging.warning(f"Could not remove webhook: {e}")
        
    logging.info("Starting Caspian Bot Polling...")
    bot.infinity_polling(skip_pending=True)
