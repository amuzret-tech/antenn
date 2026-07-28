from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ChatMemberStatus
from config import FORCE_JOIN_CHANNEL, FORCE_JOIN_ENABLED


async def check_membership(bot: Bot, user_id: int) -> bool:
    if not FORCE_JOIN_ENABLED:
        return True
    try:
        member = await bot.get_chat_member(
            chat_id=f"@{FORCE_JOIN_CHANNEL}",
            user_id=user_id,
        )
        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
            ChatMemberStatus.RESTRICTED,
        )
    except Exception as e:
        print(f"Force join check error: {e}")
        return False


def force_join_keyboard(lang: str = "fa") -> InlineKeyboardMarkup:
    texts = {
        "fa": {"join": "📢 عضویت در کانال", "check": "✅ عضو شدم — بررسی کن"},
        "en": {"join": "📢 Join Channel", "check": "✅ I Joined — Verify"},
        "ru": {"join": "📢 Подписаться", "check": "✅ Я подписался — Проверить"},
    }
    t = texts.get(lang, texts["fa"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["join"], url=f"https://t.me/{FORCE_JOIN_CHANNEL}")],
        [InlineKeyboardButton(text=t["check"], callback_data="check_force_join")],
    ])


# یک دیکشنری اصلی
JOIN_MESSAGES = {
    "fa": (
        "🔐 <b>عضویت اجباری</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "برای استفاده از ربات باید در کانال رسمی ما عضو باشید.\n\n"
        "1️⃣ روی دکمه <b>«عضویت در کانال»</b> بزنید\n"
        "2️⃣ عضو کانال شوید\n"
        "3️⃣ برگردید و <b>«عضو شدم»</b> را بزنید\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "پس از تأیید عضویت، منوی ربات فعال می‌شود."
    ),
    "en": (
        "🔐 <b>Mandatory Join</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "You must join our official channel to use this bot.\n\n"
        "1️⃣ Tap <b>Join Channel</b>\n"
        "2️⃣ Join the channel\n"
        "3️⃣ Come back and tap <b>I Joined</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "After verification, the bot menu will unlock."
    ),
    "ru": (
        "🔐 <b>Обязательная подписка</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "Для использования бота нужно подписаться на канал.\n\n"
        "1️⃣ Нажмите <b>Подписаться</b>\n"
        "2️⃣ Подпишитесь\n"
        "3️⃣ Вернитесь и нажмите <b>Я подписался</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "После проверки меню бота откроется."
    ),
}

# اسم‌های قدیمی = همان دیکشنری (بدون ارور)
FJ_MESSAGES = JOIN_MESSAGES
MESSAGES = JOIN_MESSAGES