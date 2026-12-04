from aiogram import Router
from aiogram.types import CallbackQuery

fallback_router = Router()

@fallback_router.callback_query()
async def fallback_handler(callback: CallbackQuery):
    await callback.answer("Данное действие не поддерживается")
