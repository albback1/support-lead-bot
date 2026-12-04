from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from typing import Optional

import app.keyboards.catalog_keyboards as catalog_kb 
from app.texts import ProductTexts
from app.media_config import ProductPhotos

catalog_router = Router()

class MessageManager:
    """
    Управляет сообщениями для решения конфликта edit_text/edit_media
    """
    
    @staticmethod
    async def safe_edit_or_send(
        callback: CallbackQuery,
        text: str,
        keyboard,
        photo_file_id: Optional[str] = None,
        parse_mode: ParseMode = ParseMode.HTML
    ):
        """
        Безопасно редактирует или отправляет новое сообщение
        """
        try:
            if photo_file_id:
                try:
                    await callback.message.delete()
                except:
                    pass
                await callback.message.answer_photo(
                    photo=photo_file_id,
                    caption=text,
                    parse_mode=parse_mode,
                    reply_markup=keyboard
                )
            else:
                try:
                    await callback.message.edit_text(
                        text=text,
                        parse_mode=parse_mode,
                        reply_markup=keyboard
                    )
                except:
                    try:
                        await callback.message.delete()
                    except:
                        pass
                    await callback.message.answer(
                        text=text,
                        parse_mode=parse_mode,
                        reply_markup=keyboard
                    )
        except Exception as e:
            pass
            await callback.message.answer(
                text=text,
                parse_mode=parse_mode,
                reply_markup=keyboard
            )

async def send_product_card(
    callback: CallbackQuery,
    product_data: dict,
    photo_file_id: str = None
    ):
    """
    Отправляет карточку товара
    
    Args:
        callback: CallbackQuery объект
        product_data: словарь с данными товара из ProductTexts
        photo_file_id: file_id фото товара
    """
    
    text = f"<b>{product_data['title']}</b>\n\n{product_data['description']}"
    
    keyboard = catalog_kb.get_product_keyboard(
        back_to=product_data['back_to']
    )
    
    await MessageManager.safe_edit_or_send(
        callback=callback,
        text=text,
        keyboard=keyboard,
        photo_file_id=photo_file_id
    )
    
    await callback.answer()


@catalog_router.callback_query(F.data == 'catalog')
async def get_catalog(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "🔬 <b>Демонстрационный каталог</b>\n\n"
        "Выберите категорию:",
        parse_mode=ParseMode.HTML, 
        reply_markup=catalog_kb.catalog 
    )

@catalog_router.message(Command("catalog"))
async def command_catalog(message: Message):
    await message.answer(
        "🔬 <b>Демонстрационный каталог</b>\n\n"
        "Выберите категорию:",
        parse_mode=ParseMode.HTML, 
        reply_markup=catalog_kb.catalog 
    )

@catalog_router.callback_query(F.data == 'category_group')
async def get_category_group(callback: CallbackQuery):
    await callback.answer()
    await MessageManager.safe_edit_or_send(
        callback=callback,
        text="🩸 <b>Категории A и B</b>\n\nВыберите категорию:",
        keyboard=catalog_kb.category_groups
    )

@catalog_router.callback_query(F.data == 'category_a')
async def get_category_a(callback: CallbackQuery):
    await callback.answer()
    await MessageManager.safe_edit_or_send(
        callback=callback,
        text="🩸 <b>Категория A</b>\n\nВыберите позицию:",
        keyboard=catalog_kb.category_a_kb
    )

@catalog_router.callback_query(F.data == 'category_b')
async def get_category_b(callback: CallbackQuery):
    await callback.answer()
    await MessageManager.safe_edit_or_send(
        callback=callback,
        text="🩸 <b>Категория B</b>\n\nВыберите позицию:",
        keyboard=catalog_kb.category_b_kb 
    )

@catalog_router.callback_query(F.data == 'category_c')
async def get_category_c(callback: CallbackQuery):
    await callback.answer()
    await MessageManager.safe_edit_or_send(
        callback=callback,
        text="🧪 <b>Категория C</b>\n\nВыберите позицию:",
        keyboard=catalog_kb.category_c_kb
    )


@catalog_router.callback_query(F.data == 'product_model_a1')
async def get_product_model_a1(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_A1,
        photo_file_id=ProductPhotos.MODEL_A1,
    )

@catalog_router.callback_query(F.data == 'product_model_a2')
async def get_product_model_a2(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_A2,
        photo_file_id=ProductPhotos.MODEL_A2,
    )

@catalog_router.callback_query(F.data == 'product_model_a3')
async def get_product_model_a3(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_A3,
        photo_file_id=ProductPhotos.MODEL_A3,
    )

@catalog_router.callback_query(F.data == 'product_model_b1')
async def get_product_model_b1(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_B1,
        photo_file_id=ProductPhotos.MODEL_B1,
    )

@catalog_router.callback_query(F.data == 'product_model_b2')
async def get_product_model_b2(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_B2,
        photo_file_id=ProductPhotos.MODEL_B2,
    )

@catalog_router.callback_query(F.data == 'product_model_b3')
async def get_product_model_b3(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_B3,
        photo_file_id=ProductPhotos.MODEL_B3,
    )

@catalog_router.callback_query(F.data == 'product_model_c1')
async def get_product_model_c1(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_C1,
        photo_file_id=ProductPhotos.MODEL_C1,
    )

@catalog_router.callback_query(F.data == 'product_model_c2')
async def get_product_model_c2(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_C2,
        photo_file_id=ProductPhotos.MODEL_C2,
    )

@catalog_router.callback_query(F.data == 'product_model_c3')
async def get_product_model_c3(callback: CallbackQuery):
    await send_product_card(
        callback=callback,
        product_data=ProductTexts.MODEL_C3,
        photo_file_id=ProductPhotos.MODEL_C3,
    )
