from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
import app.keyboards.start_keyboards as kb
import app.database.requests as rq

common_router = Router()

@common_router.message(CommandStart(), F.chat.type == "private")
async def start(message: Message, state: FSMContext):
    await state.clear()
    await rq.set_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    await message.answer(
        "Support Lead Bot — демонстрационный проект. "
        "Бот хранит Telegram ID, имя, username и данные антиспама. "
        "Контакты и вопросы передаются в настроенные группы. "
        "Используйте вымышленные данные для проверки. "
        "Описание обработки данных: README → Privacy & Anonymization.",
        reply_markup=kb.accept_pdn)

@common_router.message(CommandStart(), F.chat.type.in_({"group", "supergroup"}))
async def start_group(message: Message):
    await message.answer("Откройте личный чат с ботом.")

@common_router.message(Command("menu"), F.chat.type == "private")
async def menu(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Главное меню", reply_markup=kb.main_menu)

@common_router.callback_query(F.data.in_({"to_main", "consent", "cancel"}))
async def to_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer()
    await callback.message.edit_text("Главное меню", reply_markup=kb.main_menu)

@common_router.callback_query(F.data == "demo_info")
async def demo_info(callback: CallbackQuery):
    await callback.answer("Это демонстрация. Реальные товары и внешние сайты не подключены.", show_alert=True)
