from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from app.utils.antispam import checker

class AntiSpamMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = event.from_user
        chat = event.chat if isinstance(event, Message) else getattr(event.message, "chat", None)
        if chat and chat.type != "private":
            return await handler(event, data)
        if user is None:
            return
        allowed, reason = await checker.check_and_process(
            user.id, user.username, user.full_name,
            event.text if isinstance(event, Message) else None)
        if not allowed:
            if isinstance(event, CallbackQuery):
                await event.answer(reason[:200], show_alert=True)
            elif event.text and event.text.startswith("/"):
                await event.answer(reason)
            return
        return await handler(event, data)
