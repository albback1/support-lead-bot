from aiogram import F, Router

from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.enums import ChatType

import app.keyboards.admin_keyboards as admin_kb
import app.database.requests as rq

from config import ADMIN_ID

admin_router = Router()


@admin_router.message(Command("admin"), F.from_user.id == ADMIN_ID)
async def start_admin(message: Message):
    await message.answer(f"{message.from_user.first_name}, ты админ! 🛡️")

@admin_router.message(Command("ban"))
async def ban_user(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        parts = message.text.split(maxsplit=2)
        tg_id = int(parts[1])
        reason = parts[2] if len(parts) > 2 else "Нарушение правил"
        
        await rq.ban_user_auto(tg_id=tg_id, reason=reason)
        
        await message.reply(f"✅ Пользователь {tg_id} забанен на 7 дней")
        
    except (IndexError, ValueError):
        await message.reply("Формат: /ban ID [причина] или /unban ID")

@admin_router.message(Command("unban"))
async def unban_user(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    try:
        tg_id = int(message.text.split()[1])
        
        await rq.ban_user_man(tg_id=tg_id)
        
        await message.reply(f"✅ Пользователь {tg_id} разбанен")
        
    except (IndexError, ValueError):
        await message.reply("Формат: /ban ID [причина] или /unban ID")
