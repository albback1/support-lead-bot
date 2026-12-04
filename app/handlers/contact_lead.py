from aiogram import Bot, F, Router

from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import app.keyboards.contact_lead_keyboards as lead_kb
import app.keyboards.start_keyboards as start_kb

from config import GROUP_ID_LEAD
from app.texts import ContactTexts

lead_router = Router()

@lead_router.callback_query(F.data == 'comm_offer')
async def get_comm_offer(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(text=ContactTexts.HOW, reply_markup=lead_kb.comm_offer_menu)



@lead_router.message(Command("contact"))
async def command_contact(message: Message):
    await message.answer(
        text=ContactTexts.HOW, 
        reply_markup=lead_kb.comm_offer_menu
    )

@lead_router.callback_query(F.data == 'call_me')
async def get_call(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(text=ContactTexts.SHARE_PHONE, reply_markup=lead_kb.req_contact)

@lead_router.message(F.content_type == 'contact')
async def get_contact(message: Message, bot: Bot):
    contact = message.contact
    if contact.user_id != message.from_user.id:
        await message.answer("Поделитесь своим собственным контактом.")
        return
    phone_number = contact.phone_number
    first_name = contact.first_name 
    last_name = contact.last_name or ""
    await bot.send_message(
        chat_id=GROUP_ID_LEAD,
        text=(
            f"Новый контакт для связи по телефону:\n{first_name} {last_name}\n"
            f"Телефон: {phone_number}"
        )
    )
    await message.answer(text=ContactTexts.THX_PHONE, reply_markup=start_kb.main_menu)

@lead_router.callback_query(F.data == 'tg_chat')
async def get_telegram_contact(callback: CallbackQuery, bot: Bot):
    await callback.answer()
    user_name = callback.from_user.username or f"user ID {callback.from_user.id}"
    first_name = callback.from_user.first_name 
    last_name = callback.from_user.last_name or ""
    await bot.send_message(
        chat_id=GROUP_ID_LEAD,
        text=(
            f"Новый контакт для связи в Telegram:\n{first_name} {last_name}\n"
            f"Telegram: @{user_name}\n\n"
            "Свяжитесь с нами, если у пользователя закрыты сообщения."
        )
    )
    await callback.message.edit_text(text=ContactTexts.THX_TG, reply_markup=start_kb.main_menu)
