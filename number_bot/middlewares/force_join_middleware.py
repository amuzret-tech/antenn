from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot
from aiogram.types import Message, CallbackQuery, TelegramObject, ReplyKeyboardRemove

from utils.force_join import check_membership, force_join_keyboard, JOIN_MESSAGES
from database import get_user


# این callbackها بدون چک رد می‌شوند
ALLOW_CALLBACKS = {"check_force_join"}


class ForceJoinMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        bot: Bot = data["bot"]
        user = None
        lang = "fa"

        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user
            # دکمه «عضو شدم» را بلاک نکن
            if event.data in ALLOW_CALLBACKS:
                return await handler(event, data)
            if event.data and event.data.startswith("check_force_join"):
                return await handler(event, data)

        if not user:
            return await handler(event, data)

        # زبان کاربر
        try:
            db_user = await get_user(user.id)
            if db_user and db_user.get("language"):
                lang = db_user["language"]
        except Exception:
            pass

        is_member = await check_membership(bot, user.id)
        if is_member:
            return await handler(event, data)

        # عضو نیست → منو را بردار و پیام جوین بفرست
        text = JOIN_MESSAGES.get(lang, JOIN_MESSAGES["fa"])
        kb = force_join_keyboard(lang)

        if isinstance(event, Message):
            await event.answer(
                text,
                reply_markup=ReplyKeyboardRemove(),
                parse_mode="HTML",
            )
            await event.answer(
                "⬇️",
                reply_markup=kb,
            )
            return None

        if isinstance(event, CallbackQuery):
            await event.answer("❌ ابتدا در کانال عضو شوید.", show_alert=True)
            try:
                await event.message.answer(
                    text,
                    reply_markup=ReplyKeyboardRemove(),
                    parse_mode="HTML",
                )
                await event.message.answer("⬇️", reply_markup=kb)
            except Exception:
                pass
            return None

        return await handler(event, data)