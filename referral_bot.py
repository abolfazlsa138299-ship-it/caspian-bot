import html
import json
import os
import threading
import telebot
from flask import Flask, Response
from telebot import types

# ==========================================
# تنظیمات اصلی ربات و کانال کاسپین
# ==========================================
BOT_TOKEN = "9268228114:AAFpg07l6AjXfu5TtdNirukEUZZiLzCBC2Y"
ADMIN_ID = 9224931872
CHANNEL_USERNAME = "@proxy_caspian"
SUPPORT_USERNAME = "@poshtiban_proxy_caspian"
VIP_INVITE_LINK = "https://t.me/+kRHTDOtFljQ1NzBk"
SUB_DIRECT_URL = "https://caspian-bot-c0b6.onrender.com/sub"
AUDIO_FILE_URL = (
    "https://sedatoseda.com/wp-content/uploads/one-two-three-four-3.mp3"
)

DB_FILE = "database.json"

# متن رسمی تیزر تبلیغاتی
PROMO_CAPTION = (
    "دیگه وقتشه با قطعی فیلترشکن و خرید اشتراک‌های گرون خداحافظی کنی! ⚜️\n\n"
    "🌐 مجموعه «پروکسی کاسپین» پروکسی‌های پرسرعت و اختصاصی رو به‌صورت کاملاً رایگان و بدون یک ریال هزینه در اختیارت قرار می‌ده!\n\n"
    "⚡️ کانفیگ‌های اختصاصی و تست‌شده روی همراه اول، ایرانسل، رایتل و مخابرات\n"
    "🎮 پینگ فوق‌العاده پایین (بدون لگ و قطعی)\n"
    "📱 دسترسی به اینستاگرام، یوتیوب و تلگرام\n\n"
    "🎁 <b>طرح ویژه و دائمی کاسپین (بدون قرعه‌کشی):</b>\n\n"
    "▫️ با ۵ دعوت ⬅️ ورود دائمی به «کانال VIP» و دریافت روزانه کانفیگ‌های پرسرعت\n\n"
    "▫️ با ۱۰ دعوت ⬅️ دریافت «ساب‌اسکریپشن هوشمند» (آپدیت خودکار روزانه)\n\n"
    "👇 همین الان عضو شو و از پروکسی‌های کاسپین استفاده کن:\n\n"
    "📢 <b>کانال اصلی:</b>\n@proxy_caspian\n\n"
    "🤖 <b>ربات دریافت جوایز:</b>\n@CaspianProxyBot"
)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)


# ---------------- پایگاه داده ----------------
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "users" not in data:
                    data["users"] = {}
                return data
        except Exception:
            pass
    return {"users": {}, "banner_file_id": None}


def save_db(data):
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving database: {e}")


def get_user(db, user_id):
    str_id = str(user_id)
    if str_id not in db["users"]:
        db["users"][str_id] = {
            "invites": 0,
            "invited_by": None,
            "claimed_vip": False,
            "claimed_sub": False,
        }
        save_db(db)
    return db["users"][str_id]


# ---------------- کیبوردها ----------------
def get_admin_keyboard():
    """کیبورد اختصاصی مدیریت با دکمه تیزر تبلیغاتی"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🏆 آمار و مدیریت ربات", "🧪 تست ساب‌اسکریپشن (مدیریت)")
    markup.row("📢 دریافت تیزر تبلیغاتی")
    markup.row("👤 رفتن به منوی کاربری")
    return markup


def get_user_keyboard(is_admin=False):
    """کیبورد کاربران عادی"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🔗 دریافت لینک دعوت اختصاصی")
    markup.row("🎁 صندوق دریافت جوایز")
    markup.row("📊 آمار دعوت و جوایز من", "🎙 فایل قدردانی")
    markup.row("⚡️ عضویت در کانال اصلی کاسپین", "🛠 ارتباط با پشتیبانی")
    if is_admin:
        markup.row("👑 بازگشت به پنل مدیریت")
    return markup


def get_promo_inline_keyboard():
    """دکمه شیشه‌ای عریض و کشیده مخصوص تیزر تبلیغاتی"""
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "⚡️ پیوستن به کانال پروکسی کاسپین ⚡️",
            url="https://t.me/proxy_caspian",
        )
    )
    return markup


# ---------------- استارت و عضویت ----------------
@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = message.from_user.id
    db = load_db()
    user_data = get_user(db, user_id)

    args = message.text.split()
    if len(args) > 1 and args[1].isdigit():
        inviter_id = args[1]
        if inviter_id != str(user_id) and user_data["invited_by"] is None:
            user_data["invited_by"] = inviter_id
            if inviter_id in db["users"]:
                db["users"][inviter_id]["invites"] += 1
                try:
                    bot.send_message(
                        int(inviter_id),
                        f"🎉 <b>یک کاربر با لینک اختصاصی شما عضو شد!</b>\n"
                        f"تعداد کل دعوت‌های شما: <b>{db['users'][inviter_id]['invites']}</b> نفر",
                    )
                except Exception:
                    pass
            save_db(db)

    if user_id == ADMIN_ID:
        text = (
            "👑 <b>درود مدیر گرامی؛ به پنل مدیریت پروکسی کاسپین خوش آمدید.</b>\n\n"
            "از کلیدهای زیر برای کنترل ربات و دریافت تیزر تبلیغاتی استفاده کنید:"
        )
        bot.send_message(
            user_id, text, reply_markup=get_admin_keyboard(), parse_mode="HTML"
        )
    else:
        text = (
            "⚡️ <b>به ربات رسمی پروکسی کاسپین خوش آمدید!</b>\n\n"
            "با دعوت از دوستانتان به اینترنت آزاد، جوایز ویژه دریافت کنید:\n\n"
            "🎁 <b>۵ دعوت</b> ⬅️ لینک ورود دائمی به «کانال VIP کاسپین»\n"
            "🎁 <b>۱۰ دعوت</b> ⬅️ دریافت «ساب‌اسکریپشن هوشمند روزانه»\n\n"
            "👇 یکی از گزینه‌های زیر را انتخاب نمایید:"
        )
        bot.send_message(
            user_id, text, reply_markup=get_user_keyboard(), parse_mode="HTML"
        )


# ---------------- بخش مدیریت و تیزر تبلیغاتی ----------------
@bot.message_handler(func=lambda msg: msg.text == "📢 دریافت تیزر تبلیغاتی")
def handle_admin_promo(message):
    if message.from_user.id != ADMIN_ID:
        return
    db = load_db()
    banner_id = db.get("banner_file_id")

    if banner_id:
        bot.send_photo(
            message.chat.id,
            banner_id,
            caption=PROMO_CAPTION,
            reply_markup=get_promo_inline_keyboard(),
            parse_mode="HTML",
        )
    else:
        bot.send_message(
            message.chat.id,
            "📸 <b>پوستر در حافظه ربات تنظیم نشده است!</b>\n\n"
            "مدیر گرامی، لطفاً همین الان عکس پوستر را داخل چت بفرستید (Send Photo) تا برای همیشه در ربات ذخیره شود.",
            parse_mode="HTML",
        )


@bot.message_handler(
    content_types=["photo"], func=lambda msg: msg.from_user.id == ADMIN_ID
)
def handle_admin_banner_save(message):
    """ذخیره خودکار عکس ارسالی ادمین به عنوان پوستر تبلیغاتی دائمی"""
    file_id = message.photo[-1].file_id
    db = load_db()
    db["banner_file_id"] = file_id
    save_db(db)

    bot.send_message(
        message.chat.id,
        "✅ <b>پوستر تبلیغاتی با بالاترین کیفیت ثبت شد!</b>\n\n"
        "پیش‌نمایش تیزر کامل شما:",
        parse_mode="HTML",
    )
    bot.send_photo(
        message.chat.id,
        file_id,
        caption=PROMO_CAPTION,
        reply_markup=get_promo_inline_keyboard(),
        parse_mode="HTML",
    )


@bot.message_handler(func=lambda msg: msg.text == "🏆 آمار و مدیریت ربات")
def handle_admin_stats(message):
    if message.from_user.id != ADMIN_ID:
        return
    db = load_db()
    users = db["users"]
    total_users = len(users)
    vips = sum(1 for u in users.values() if u["invites"] >= 5)
    subs = sum(1 for u in users.values() if u["invites"] >= 10)
    in_progress = total_users - vips

    text = (
        "👑 <b>پنل آمار مدیریت کاسپین:</b>\n\n"
        f"👥 <b>کل کاربران:</b> {total_users} نفر\n"
        f"▫️ در حال تلاش (۱ تا ۴): {in_progress} نفر\n"
        f"▫️ برندگان VIP (۵ تا ۹): {vips - subs} نفر\n"
        f"▫️ برندگان ساب‌اسکریپشن (۱۰+): {subs} نفر"
    )
    bot.send_message(message.chat.id, text, reply_markup=get_admin_keyboard())


@bot.message_handler(
    func=lambda msg: msg.text == "🧪 تست ساب‌اسکریپشن (مدیریت)"
)
def handle_admin_test_sub(message):
    if message.from_user.id != ADMIN_ID:
        return
    text = (
        f"👑 <b>لینک ساب‌اسکریپشن هوشمند کاسپین:</b>\n\n"
        f"<code>{SUB_DIRECT_URL}</code>\n\n"
        "این لینک را مستقیماً در NPV Tunnel یا V2RayNG وارد کنید."
    )
    bot.send_message(message.chat.id, text, reply_markup=get_admin_keyboard())


@bot.message_handler(func=lambda msg: msg.text == "👤 رفتن به منوی کاربری")
def handle_switch_to_user(message):
    if message.from_user.id == ADMIN_ID:
        bot.send_message(
            message.chat.id,
            "منوی کاربران عادی فعال شد:",
            reply_markup=get_user_keyboard(is_admin=True),
        )


@bot.message_handler(func=lambda msg: msg.text == "👑 بازگشت به پنل مدیریت")
def handle_switch_to_admin(message):
    if message.from_user.id == ADMIN_ID:
        bot.send_message(
            message.chat.id,
            "به پنل مدیریت بازگشتید:",
            reply_markup=get_admin_keyboard(),
        )


# ---------------- بخش کاربران عادی ----------------
@bot.message_handler(
    func=lambda msg: msg.text == "🔗 دریافت لینک دعوت اختصاصی"
)
def handle_get_link(message):
    user_id = message.from_user.id
    bot_info = bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"

    share_text = (
        "🔥 اینترنت نامحدود و رایگان با پروکسی کاسپین!\n\n"
        "کانفیگ‌های اختصاصی و پرسرعت برای همراه اول، ایرانسل و مخابرات ⚡️\n\n"
        "روی لینک زیر بزن و کانفیگ اختصاصی‌ت رو دریافت کن:\n"
        f"{ref_link}"
    )
    share_url = f"https://t.me/share/url?url={ref_link}&text={share_text}"

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "🚀 اشتراک‌گذاری سریع برای دوستان", url=share_url
        )
    )

    msg = (
        "🔗 <b>لینک اختصاصی دعوت شما آماده است:</b>\n\n"
        f"<code>{ref_link}</code>\n\n"
        "💡 <i>لینک بالا را برای دوستانتان بفرستید تا با ثبت هر دعوت، به جوایز نزدیک‌تر شوید.</i>"
    )
    bot.send_message(
        message.chat.id,
        msg,
        reply_markup=markup,
        disable_web_page_preview=True,
    )


@bot.message_handler(func=lambda msg: msg.text == "🎁 صندوق دریافت جوایز")
def handle_rewards(message):
    user_id = message.from_user.id
    db = load_db()
    u = get_user(db, user_id)
    invites = u["invites"]

    text = f"🎁 <b>صندوق جوایز اختصاصی شما:</b>\n\nتعداد دعوت‌های موفق: <b>{invites}</b> نفر\n\n"

    if invites >= 5:
        text += f"✅ <b>کانال VIP باز شد:</b>\n👉 {VIP_INVITE_LINK}\n\n"
    else:
        text += f"🔒 <b>کانال VIP:</b> نیاز به ۵ دعوت (هنوز {5 - invites} دعوت مانده)\n\n"

    if invites >= 10:
        text += (
            f"✅ <b>ساب‌اسکریپشن هوشمند روزانه فعال شد:</b>\n\n"
            f"<code>{SUB_DIRECT_URL}</code>\n\n"
            f"<i>این لینک را کپی کرده و در V2Ray یا NPV Tunnel وارد کنید.</i>"
        )
    else:
        text += f"🔒 <b>ساب‌اسکریپشن هوشمند:</b> نیاز به ۱۰ دعوت (هنوز {10 - invites} دعوت مانده)"

    bot.send_message(
        message.chat.id, text, disable_web_page_preview=True, parse_mode="HTML"
    )


@bot.message_handler(func=lambda msg: msg.text == "📊 آمار دعوت و جوایز من")
def handle_my_stats(message):
    user_id = message.from_user.id
    db = load_db()
    u = get_user(db, user_id)
    invites = u["invites"]

    vip_status = "✅ دریافت شده" if invites >= 5 else "❌ قفل"
    sub_status = "✅ دریافت شده" if invites >= 10 else "❌ قفل"

    text = (
        "📊 <b>کارنامه و وضعیت حساب شما:</b>\n\n"
        f"👤 شناسه کاربری: <code>{user_id}</code>\n"
        f"👥 کل افراد دعوت شده: <b>{invites}</b> نفر\n"
        f"▫️ وضعیت عضویت VIP: {vip_status}\n"
        f"▫️ وضعیت ساب‌اسکریپشن: {sub_status}"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(func=lambda msg: msg.text == "🎙 فایل قدردانی")
def handle_audio(message):
    bot.send_chat_action(message.chat.id, "upload_voice")
    try:
        bot.send_voice(
            message.chat.id,
            AUDIO_FILE_URL,
            caption="🎙 <b>پیام صوتی قدردانی مجموعه کاسپین از همراهی شما ❤️</b>",
        )
    except Exception:
        bot.send_audio(
            message.chat.id,
            AUDIO_FILE_URL,
            caption="🎙 <b>پیام صوتی قدردانی مجموعه کاسپین از همراهی شما ❤️</b>",
        )


@bot.message_handler(
    func=lambda msg: msg.text == "⚡️ عضویت در کانال اصلی کاسپین"
)
def handle_main_channel(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "📢 ورود به کانال اصلی کاسپین",
            url=f"https://t.me/{CHANNEL_USERNAME.replace('@', '')}",
        )
    )
    bot.send_message(
        message.chat.id,
        "برای دریافت جدیدترین پروکسی‌ها و اطلاعیه‌ها عضو کانال اصلی ما باشید:",
        reply_markup=markup,
    )


@bot.message_handler(func=lambda msg: msg.text == "🛠 ارتباط با پشتیبانی")
def handle_support(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "💬 پیام به پشتیبانی کاسپین",
            url=f"https://t.me/{SUPPORT_USERNAME.replace('@', '')}",
        )
    )
    bot.send_message(
        message.chat.id,
        "برای پاسخگویی به سؤالات یا گزارش هرگونه مشکل با تیم پشتیبانی در ارتباط باشید:",
        reply_markup=markup,
    )


# ---------------- سرور ساب‌اسکریپشن ----------------
@app.route("/")
def home():
    return "Caspian Bot & Sub Server is Running!"


@app.route("/sub")
def serve_sub():
    if os.path.exists("sub.txt"):
        with open("sub.txt", "r", encoding="utf-8") as f:
            content = f.read()
        return Response(content, mimetype="text/plain; charset=utf-8")
    return Response(
        "No configs available yet.", mimetype="text/plain; charset=utf-8"
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    threading.Thread(
        target=lambda: app.run(
            host="0.0.0.0", port=port, use_reloader=False, threaded=True
        ),
        daemon=True,
    ).start()
    print("Caspian Referral Bot is Running...")
    bot.infinity_polling(timeout=20, long_polling_timeout=15)
