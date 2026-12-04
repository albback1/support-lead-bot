from html import escape
from aiogram import Bot, F, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
import app.keyboards.support_keyboards as kb
import app.states as st
from app.texts import SupportTexts
from config import GROUP_ID_CHAT, LIMIT_TEXT_MESSAGE

support_router = Router()

@support_router.callback_query(F.data == "support")
async def init_support(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(SupportTexts.CHAT_WELCOME, reply_markup=kb.support_menu)

@support_router.message(Command("support"))
async def init_support_cmd(message: Message):
    await message.answer(SupportTexts.CHAT_WELCOME, reply_markup=kb.support_menu)

@support_router.callback_query(F.data == "support_continue")
async def support(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer(SupportTexts.CHAT_INSTRUCT, reply_markup=kb.support_stop)
    await state.set_state(st.Supports.submit)

@support_router.message(st.Supports.submit, F.text)
async def get_submit(message: Message, state: FSMContext, bot: Bot):
    if message.text in {"/stop", "stop", "Stop", "Стоп", "стоп", "✋ Завершить чат"}:
        await state.clear()
        await message.answer(SupportTexts.CHAT_STOP, reply_markup=ReplyKeyboardRemove())
        return
    if len(message.text) > LIMIT_TEXT_MESSAGE:
        await message.reply(f"Лимит: {LIMIT_TEXT_MESSAGE} символов.")
        return
    # Put the routing marker on the final line; never trust a marker inside user text.
    await bot.send_message(
        GROUP_ID_CHAT,
        f"<i>Поступил вопрос</i>: {escape(message.text)}\n"
        f"<i>От</i>: {escape(message.from_user.full_name[:220])}\n#id{message.from_user.id}",
        parse_mode=ParseMode.HTML)
