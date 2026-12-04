import re
from aiogram import F, Router
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
from aiogram.types import Message
from config import GROUP_ID_CHAT

group_router = Router()

@group_router.message(F.chat.id == GROUP_ID_CHAT, F.reply_to_message)
async def send_message_answer(message: Message):
    original = message.reply_to_message
    # Only replies to this bot's own messages in the configured support group.
    if (not original or not original.from_user or
            original.from_user.id != message.bot.id or not original.text):
        return
    match = re.search(r"\n#id([1-9][0-9]*)$", original.text)
    if not match:
        return
    try:
        await message.copy_to(int(match.group(1)))
    except (TelegramForbiddenError, TelegramBadRequest):
        await message.reply("Не удалось доставить ответ пользователю.")
