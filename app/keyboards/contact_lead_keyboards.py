from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, ReplyKeyboardMarkup)

"""
клавиатура для сбора инфо и лиде
"""

comm_offer_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💬 В Telegram", callback_data="tg_chat")],
    [InlineKeyboardButton(text="📞 Хочу звонок", callback_data="call_me")],
    [InlineKeyboardButton(text="🏠 В меню", callback_data="to_main")]
])

req_contact = ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="📞 Поделиться контактом", request_contact=True)]
], resize_keyboard=True)

