from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

"""
клавиатура каталога
"""
catalog = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📁 Категория C", callback_data="category_c")],
    [InlineKeyboardButton(text="📁 Категории A и B", callback_data="category_group")],
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="to_main")]
])

category_groups = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Категория A", callback_data="category_a")],
    [InlineKeyboardButton(text="Категория B", callback_data="category_b")],
    [InlineKeyboardButton(text="⬅️ Назад", callback_data="catalog")]
])

category_a_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Демонстрационная позиция A1", callback_data="product_model_a1")],
    [InlineKeyboardButton(text="Демонстрационная позиция A2", callback_data="product_model_a2")],
    [InlineKeyboardButton(text="Демонстрационная позиция A3", callback_data="product_model_a3")],
    [InlineKeyboardButton(text="⬅️ Назад к категориям", callback_data="category_group")]
])

category_b_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Демонстрационная позиция B1", callback_data="product_model_b1")],
    [InlineKeyboardButton(text="Демонстрационная позиция B2", callback_data="product_model_b2")],
    [InlineKeyboardButton(text="Демонстрационная позиция B3", callback_data="product_model_b3")],
    [InlineKeyboardButton(text="⬅️ Назад к категориям", callback_data="category_group")]
])

category_c_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Демонстрационная позиция C1", callback_data="product_model_c1")],
    [InlineKeyboardButton(text="Демонстрационная позиция C2", callback_data="product_model_c2")],
    [InlineKeyboardButton(text="Демонстрационная позиция C3", callback_data="product_model_c3")],
    [InlineKeyboardButton(text="⬅️ Назад в каталог", callback_data="catalog")]
])

end_catalog = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📄 Оставить контакт", callback_data="comm_offer")],
    [InlineKeyboardButton(text="🏠 В меню", callback_data="to_main")]
])

def get_product_keyboard(back_to: str = "catalog"):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="ℹ️ О демонстрации", callback_data="demo_info"),
            InlineKeyboardButton(text="📝 Оставить заявку", callback_data="comm_offer")
        ],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=back_to)]
    ])
