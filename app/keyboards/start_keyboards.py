from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

"""
общая клавиатура
"""

accept_pdn = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📄 О демонстрации", callback_data="demo_info")],
    [InlineKeyboardButton(text="✅ Продолжить демо", callback_data="consent")]
 ])

main_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📦 Каталог", callback_data="catalog")],
    [InlineKeyboardButton(text="ℹ️ О демонстрации", callback_data="demo_info")],
    [InlineKeyboardButton(text="📞 Свяжитесь со мной", callback_data="comm_offer")],
    [InlineKeyboardButton(text="💬 Связаться с менеджером", callback_data="support")]
])

back_to_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🏠 В меню", callback_data="to_main")]
])
