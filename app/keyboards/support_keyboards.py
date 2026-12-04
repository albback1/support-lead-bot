from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, ReplyKeyboardMarkup)

"""
клавиатура чатика
"""
support_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="➡️ Продолжить", callback_data="support_continue")],
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="to_main")]
])

support_stop = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="✋ Завершить чат")],
], resize_keyboard=True, is_persistent=True) 

