from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.fsm.context import FSMContext

from states.user_states import UserState
from keyboards.reply import main_menu
from database import get_user, get_balance, update_balance, create_number_order
from utils.force_join import check_membership, force_join_keyboard
from services.combined_sms import get_countries_for_service, get_number

router = Router()
MAX_NUMBER_PRICE = 5_000_000
FIXED_SERVICES = [
    # (fa, en, ru, code)
    ("واتساپ", "WhatsApp", "WhatsApp", "wa"),
    ("تلگرام", "Telegram", "Telegram", "tg"),
    ("فیسبوک", "Facebook", "Facebook", "fb"),
    ("اپل", "Apple", "Apple", "wx"),
    ("گوگل / جیمیل / یوتیوب", "Google / Gmail / YouTube", "Google / Gmail / YouTube", "go"),
    ("سایر", "Any Other", "Другое", "ot"),
    ("آمازون", "Amazon", "Amazon", "am"),
    ("تیک‌تاک", "TikTok", "TikTok", "tt"),
    ("اینستاگرام + Threads", "Instagram + Threads", "Instagram + Threads", "ig"),
    ("AI Chat", "AI Chat", "AI Chat", "ai"),
    ("Sipay", "Sipay", "Sipay", "sp"),
    ("Vinted", "Vinted", "Vinted", "vr"),
    ("پی‌پال", "PayPal", "PayPal", "ts"),
    ("والمارت", "Walmart", "Walmart", "wr"),
    ("Flipkart", "Flipkart", "Flipkart", "fk"),
    ("Noon", "Noon", "Noon", "no"),
    ("دیسکورد", "Discord", "Discord", "ds"),
    ("نتفلیکس", "Netflix", "Netflix", "nf"),
    ("سیگنال", "Signal", "Signal", "sg"),
    ("اوبر", "Uber", "Uber", "ub"),
    ("Fiverr", "Fiverr", "Fiverr", "cn"),
    ("Oldubil", "Oldubil", "Oldubil", "ol"),
    ("توییتر / X", "Twitter / X", "Twitter / X", "tw"),
    ("MyJio", "MyJio", "MyJio", "ji"),
    ("Paycell", "Paycell", "Paycell", "pc"),
    ("ایمو", "Imo", "Imo", "im"),
    ("وایبر", "Viber", "Viber", "vi"),
    ("Shopee", "Shopee", "Shopee", "sh"),
    ("یاهو", "Yahoo", "Yahoo", "mb"),
    ("لاین", "Line messenger", "Line", "me"),
    ("Wolt", "Wolt", "Wolt", "wl"),
    ("Claude", "Claude", "Claude", "cl"),
    ("Jio", "Jio", "Jio", "jo"),
    ("بامبل", "Bumble", "Bumble", "mo"),
    ("ای‌بی", "eBay", "eBay", "dh"),
    ("اسنپ‌چت", "Snapchat", "Snapchat", "fu"),
    ("وی‌چت", "WeChat", "WeChat", "wb"),
    ("لینکدین", "LinkedIn", "LinkedIn", "tn"),
    ("OurTime", "OurTime", "OurTime", "ou"),
]

def service_label(item, lang="fa"):
    fa, en, ru, code = item
    if lang == "ru":
        return ru
    if lang == "en":
        return en
    return fa

MESSAGES = {
    "fa": {
        "choose_service": "📱 سرویس را انتخاب کنید:",
        "choose_country": "🌍 کشور را انتخاب کنید:",
        "loading_countries": "🔄 در حال دریافت کشورها و قیمت‌ها از Grizzly...",
        "loading_number": "🔄 در حال دریافت شماره...",
        "coming_soon": "⏳ به زودی...",
        "back": "🔙 بازگشت",
        "no_balance": "❌ موجودی کافی نیست.\nموجودی: {balance:,} تومان",
        "order_success": (
            "✅ <b>سفارش ثبت شد</b>\n\n"
            "📱 <code>{phone}</code>\n"
            "🆔 <code>{activation_id}</code>\n"
            "🌍 {country}\n"
            "💰 {price:,} تومان"
        ),
        "order_error": "❌ {error}",
        "confirm": "✅ تأیید خرید",
        "cancel": "❌ انصراف",
        "banned": "🚫 حساب مسدود است.",
        "invalid_price": "❌ قیمت نامعتبر",
        "join_required": "🔒 ابتدا عضو کانال شوید.",
        "deduct_error": "❌ خطا در کسر موجودی",
        "no_countries": "❌ کشوری با موجودی برای این سرویس نیست.",
        "page": "صفحه {page}",
    },
    "en": {
        "choose_service": "📱 Choose a service:",
        "choose_country": "🌍 Choose a country:",
        "loading_countries": "🔄 Loading countries & prices...",
        "loading_number": "🔄 Getting number...",
        "coming_soon": "⏳ Coming soon...",
        "back": "🔙 Back",
        "no_balance": "❌ Insufficient balance: {balance:,}",
        "order_success": (
            "✅ <b>Order placed</b>\n\n"
            "📱 <code>{phone}</code>\n"
            "🆔 <code>{activation_id}</code>\n"
            "🌍 {country}\n"
            "💰 {price:,} Toman"
        ),
        "order_error": "❌ {error}",
        "confirm": "✅ Confirm",
        "cancel": "❌ Cancel",
        "banned": "🚫 Banned",
        "invalid_price": "❌ Invalid price",
        "join_required": "🔒 Join the channel first.",
        "deduct_error": "❌ Balance error",
        "no_countries": "❌ No countries in stock.",
        "page": "Page {page}",
    },
    "ru": {
        "choose_service": "📱 Выберите сервис:",
        "choose_country": "🌍 Выберите страну:",
        "loading_countries": "🔄 Загрузка стран и цен...",
        "loading_number": "🔄 Получение номера...",
        "coming_soon": "⏳ Скоро...",
        "back": "🔙 Назад",
        "no_balance": "❌ Недостаточно средств: {balance:,}",
        "order_success": (
            "✅ <b>Заказ создан</b>\n\n"
            "📱 <code>{phone}</code>\n"
            "🆔 <code>{activation_id}</code>\n"
            "🌍 {country}\n"
            "💰 {price:,} Toman"
        ),
        "order_error": "❌ {error}",
        "confirm": "✅ Подтвердить",
        "cancel": "❌ Отмена",
        "banned": "🚫 Заблокирован",
        "invalid_price": "❌ Неверная цена",
        "join_required": "🔒 Сначала подписка.",
        "deduct_error": "❌ Ошибка баланса",
        "no_countries": "❌ Нет стран с наличием.",
        "page": "Стр. {page}",
    },
}


def _short(text, n=20):
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def services_reply_keyboard(lang="fa"):
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    rows = []
    row = []
    for name, _code in FIXED_SERVICES:
        label = name if len(name) <= 20 else name[:18] + "…"
        row.append(KeyboardButton(text=label))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([KeyboardButton(text=msg["back"])])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def service_code_from_label(text):
    t = (text or "").strip()
    for name, code in FIXED_SERVICES:
        short = name if len(name) <= 20 else name[:18] + "…"
        if t == name or t == short:
            return code
    return None


def countries_keyboard(rows, service, page=0, per_page=6, lang="fa"):
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    start = page * per_page
    chunk = rows[start:start + per_page]
    buttons = []

    for r in chunk:
        flag = r.get("flag") or "🏳️"
        name = _short(str(r.get("name") or ""), 14)
        price = f"{int(r['price_toman']):,}"
        cid = str(r["country_id"])
        cb = f"numc_{service}_{cid}_{int(r['price_toman'])}"
        buttons.append([
            InlineKeyboardButton(text=f"{flag} {name}", callback_data=cb),
            InlineKeyboardButton(text=f"{price} ت", callback_data=cb),
            InlineKeyboardButton(text=f"#{cid}", callback_data=cb),
        ])

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"nump_{service}_{page - 1}"))
    nav.append(InlineKeyboardButton(text=msg["page"].format(page=page + 1), callback_data="noop"))
    if start + per_page < len(rows):
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"nump_{service}_{page + 1}"))
    buttons.append(nav)
    buttons.append([InlineKeyboardButton(text=msg["back"], callback_data="num_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


async def _safe_edit_or_send(message: Message, wait_msg: Message, text: str, **kwargs):
    """اول edit؛ اگر تلگرام نداد، پیام جدید"""
    try:
        await wait_msg.edit_text(text, **kwargs)
        return wait_msg
    except Exception:
        try:
            await wait_msg.delete()
        except Exception:
            pass
        return await message.answer(text, **kwargs)


# ---------- ورود ----------
@router.message(F.text.contains("شماره مجازی"))
@router.message(F.text.contains("Virtual Number"))
@router.message(F.text.contains("Виртуальный"))
async def buy_number_menu(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])

    user = await get_user(message.from_user.id)
    if user and user.get("is_banned"):
        return await message.answer(msg["banned"])
    if not await check_membership(message.bot, message.from_user.id):
        return await message.answer(msg["join_required"], reply_markup=force_join_keyboard(lang))

    await message.answer("⏳", reply_markup=ReplyKeyboardRemove())
    await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
    await state.set_state(UserState.waiting_for_action)


# ---------- انتخاب سرویس ----------
@router.message(UserState.waiting_for_action)
async def service_chosen_by_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    text = (message.text or "").strip()

    if text in (msg["back"], "🔙 بازگشت", "🔙 Back", "🔙 Назад"):
        await message.answer("منوی اصلی:", reply_markup=main_menu(lang))
        await state.set_state(UserState.main_menu)
        return

    if "شماره مجازی" in text or "Virtual Number" in text or "Виртуальный" in text:
        await message.answer("⏳", reply_markup=ReplyKeyboardRemove())
        await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
        return

    service_code = service_code_from_label(text)
    if not service_code:
        await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
        return

    user = await get_user(message.from_user.id)
    if user and user.get("is_banned"):
        return await message.answer(msg["banned"])
    if not await check_membership(message.bot, message.from_user.id):
        return await message.answer(msg["join_required"], reply_markup=force_join_keyboard(lang))

    wait = await message.answer(msg["loading_countries"], reply_markup=ReplyKeyboardRemove())

    try:
        rows = await get_countries_for_service(service_code, lang=lang)
    except Exception as e:
        await _safe_edit_or_send(message, wait, msg["order_error"].format(error=str(e)))
        await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
        return

    if not rows:
        await _safe_edit_or_send(message, wait, msg["no_countries"])
        await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
        return

    if len(rows) == 1 and rows[0].get("error"):
        await _safe_edit_or_send(
            message, wait, msg["order_error"].format(error=rows[0]["error"])
        )
        await message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
        return

    await state.update_data(selected_service=service_code, country_rows=rows, country_page=0)

    body = (
        f"🌍 <b>{msg['choose_country']}</b>\n"
        f"🔹 <code>{service_code}</code> — <b>{len(rows)}</b>\n\n"
        f"<code>نام</code> · <code>قیمت</code> · <code>کد</code>"
    )
    await _safe_edit_or_send(
        message,
        wait,
        body,
        reply_markup=countries_keyboard(rows, service_code, 0, lang=lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "num_menu")
async def back_to_services(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("⏳", reply_markup=ReplyKeyboardRemove())
    await callback.message.answer(msg["choose_service"], reply_markup=services_reply_keyboard(lang))
    await state.set_state(UserState.waiting_for_action)
    await callback.answer()


@router.callback_query(F.data == "noop")
async def noop_cb(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(F.data.startswith("nump_"))
async def countries_page(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    if len(parts) < 3:
        return await callback.answer("!", show_alert=True)

    service_code = parts[1]
    try:
        page = int(parts[2])
    except ValueError:
        page = 0

    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    rows = data.get("country_rows") or []

    if not rows:
        try:
            rows = await get_countries_for_service(service_code, lang=lang)
            await state.update_data(country_rows=rows)
        except Exception as e:
            return await callback.answer(str(e)[:120], show_alert=True)

    await state.update_data(country_page=page)
    text = (
        f"🌍 <b>{msg['choose_country']}</b>\n"
        f"🔹 <code>{service_code}</code> — {msg['page'].format(page=page + 1)}"
    )
    try:
        await callback.message.edit_text(
            text,
            reply_markup=countries_keyboard(rows, service_code, page, lang=lang),
            parse_mode="HTML",
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=countries_keyboard(rows, service_code, page, lang=lang),
            parse_mode="HTML",
        )
    await callback.answer()


@router.callback_query(F.data.startswith("numc_"))
async def select_country(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])

    parts = callback.data.split("_")
    if len(parts) < 4:
        return await callback.answer("!", show_alert=True)

    service_code = parts[1]
    country_id = parts[2]
    try:
        price_toman = int(parts[3])
    except ValueError:
        return await callback.answer(msg["invalid_price"], show_alert=True)

    rows = data.get("country_rows") or []
    country_name, flag = country_id, "🏳️"
    for r in rows:
        if str(r.get("country_id")) == str(country_id):
            country_name = r.get("name") or country_id
            flag = r.get("flag") or "🏳️"
            price_toman = int(r.get("price_toman") or price_toman)
            break

    if price_toman <= 0 or price_toman > MAX_NUMBER_PRICE:
        return await callback.answer(msg["invalid_price"], show_alert=True)

    try:
        await callback.message.edit_text(msg["loading_number"])
    except Exception:
        await callback.message.answer(msg["loading_number"])
    await callback.answer()

    result = await get_number(service_code, country_id)
    if not isinstance(result, dict) or result.get("error"):
        err = result.get("error", "?") if isinstance(result, dict) else str(result)
        try:
            await callback.message.edit_text(msg["order_error"].format(error=err))
        except Exception:
            await callback.message.answer(msg["order_error"].format(error=err))
        return

    phone = result.get("phone") or "—"
    activation_id = str(result.get("id") or "—")

    await state.update_data(
        selected_service=service_code,
        country_id=country_id,
        country_name=f"{flag} {country_name}",
        phone=phone,
        price=price_toman,
        provider="grizzly",
        activation_id=activation_id,
    )

    text = (
        f"{flag} <b>{country_name}</b>\n"
        f"📱 <code>{phone}</code>\n"
        f"💰 <b>{price_toman:,}</b> تومان\n"
        f"🔹 <code>{service_code}</code> / #{country_id}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=msg["confirm"], callback_data="num_confirm"),
            InlineKeyboardButton(text=msg["cancel"], callback_data="num_cancel"),
        ],
        [InlineKeyboardButton(text=msg["back"], callback_data="num_menu")],
    ])
    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "num_confirm")
async def confirm_number_order(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    msg = MESSAGES.get(lang, MESSAGES["fa"])
    user_id = callback.from_user.id

    existing = await get_user(user_id)
    if existing and existing.get("is_banned"):
        await callback.message.edit_text(msg["banned"])
        await state.clear()
        return await callback.answer()
    if not await check_membership(callback.bot, user_id):
        await callback.message.edit_text(msg["join_required"])
        await state.clear()
        return await callback.answer()

    price = float(data.get("price") or 0)
    phone = data.get("phone") or ""
    activation_id = data.get("activation_id") or ""
    service_code = data.get("selected_service") or "tg"
    country_name = data.get("country_name") or "—"

    if price <= 0 or price > MAX_NUMBER_PRICE:
        await callback.message.edit_text(msg["invalid_price"])
        await state.clear()
        return await callback.answer()

    balance = await get_balance(user_id)
    if balance < price:
        await callback.message.edit_text(msg["no_balance"].format(balance=int(balance)))
        return await callback.answer()

    ok = await update_balance(
        user_id,
        -price,
        "order",
        description=f"شماره {phone} ({service_code})",
    )
    if not ok:
        await callback.message.edit_text(msg["deduct_error"])
        await state.clear()
        return await callback.answer()

    try:
        await create_number_order(
            user_id=user_id,
            service_type=service_code,
            provider="grizzly",
            phone=phone,
            activation_id=activation_id,
            price=price,
        )
    except Exception as e:
        await update_balance(user_id, price, "refund", "برگشت وجه - خطای ثبت")
        await callback.message.edit_text(msg["order_error"].format(error=str(e)))
        await state.clear()
        return await callback.answer()

    try:
        await callback.message.edit_text(
            msg["order_success"].format(
                phone=phone,
                activation_id=activation_id,
                country=country_name,
                price=int(price),
            ),
            parse_mode="HTML",
        )
    except Exception:
        await callback.message.answer(
            msg["order_success"].format(
                phone=phone,
                activation_id=activation_id,
                country=country_name,
                price=int(price),
            ),
            parse_mode="HTML",
        )
    await state.set_state(UserState.main_menu)
    await callback.answer()


@router.callback_query(F.data.in_(["num_cancel", "num_back"]))
async def cancel_number(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    try:
        await callback.message.edit_text("❌")
    except Exception:
        pass
    await callback.message.answer("منوی اصلی:", reply_markup=main_menu(lang))
    await state.set_state(UserState.main_menu)
    await callback.answer()


@router.message(F.text.contains("سشن"))
@router.message(F.text.contains("Session"))
@router.message(F.text.contains("сесс"))
@router.message(F.text.contains("استارز"))
@router.message(F.text.contains("Stars"))
@router.message(F.text.contains("Звезд"))
@router.message(F.text.contains("پرمیوم"))
@router.message(F.text.contains("Premium"))
@router.message(F.text.contains("Премиум"))
async def soon(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("language", "fa")
    await message.answer(MESSAGES[lang]["coming_soon"], reply_markup=main_menu(lang))