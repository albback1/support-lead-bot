from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

"""
клавиатура ответов на вопросы
"""

faq_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Варианты оплаты", callback_data="payment")],
    [InlineKeyboardButton(text="Вопросы технического характера", callback_data="technical_questions")],
    [InlineKeyboardButton(text="Демонстрационный раздел", callback_data="testing_analyzers")],
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="to_main")]
])

faq_payment = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Трейд-ин", callback_data="trade_in")],
    [InlineKeyboardButton(text="Рассрочка", callback_data="installment")],
    [InlineKeyboardButton(text="Аренда", callback_data="rent")],
    [InlineKeyboardButton(text="Реагентный контракт", callback_data="reagent_contract")],
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="faq")]
])

trade_in_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔗 Подробнее о Трейд-ин", callback_data="demo_info")],
    [InlineKeyboardButton(text="⬅️ К вариантам оплаты", callback_data="payment")],
    [InlineKeyboardButton(text="🏠 В главное меню", callback_data="to_main")]
])

installment_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔗 Подробнее о рассрочке", callback_data="demo_info")],
    [InlineKeyboardButton(text="⬅️ К вариантам оплаты", callback_data="payment")],
    [InlineKeyboardButton(text="🏠 В главное меню", callback_data="to_main")]
])

rent_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔗 Подробнее об аренде", callback_data="demo_info")],
    [InlineKeyboardButton(text="⬅️ К вариантам оплаты", callback_data="payment")],
    [InlineKeyboardButton(text="🏠 В главное меню", callback_data="to_main")]
])
reagent_contract_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔗 Подробнее о реагентном контракте", callback_data="demo_info")],
    [InlineKeyboardButton(text="⬅️ К вариантам оплаты", callback_data="payment")],
    [InlineKeyboardButton(text="🏠 В главное меню", callback_data="to_main")]
])

faq_tech = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Демонстрационный раздел", callback_data="tech")], 
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="faq")]
])


faq_testing = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Демо-заглушка", callback_data="test")], 
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="faq")]
])
