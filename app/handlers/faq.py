from aiogram import F, Router

from aiogram.enums import ParseMode
from aiogram.types import CallbackQuery, Message

import app.keyboards.faq_keyboards as faq_kb

faq_router = Router()

@faq_router.callback_query(F.data == 'faq')
async def open_faq_menu(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.faq_menu)
    
@faq_router.callback_query(F.data == 'payment')
async def payment_menu(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.faq_payment)
    
@faq_router.callback_query(F.data == 'trade_in')
async def payment_trade_in(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Трейд-ин\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.trade_in_kb)    

@faq_router.callback_query(F.data == 'installment')
async def payment_installment(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Рассрочка\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.installment_kb)  
    
@faq_router.callback_query(F.data == 'rent')
async def payment_rent(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Аренда\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.rent_kb)  

@faq_router.callback_query(F.data == 'reagent_contract')
async def payment_reagent(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Реагентный контракт\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.reagent_contract_kb)
    
@faq_router.callback_query(F.data == 'technical_questions')
async def tech_faq(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Демонстрационный раздел\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.faq_tech) # пока заглушка, но вообще по ТЗ в каталог
    
@faq_router.callback_query(F.data == 'testing_analyzers')
async def test_faq(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(f"Демонстрационный раздел\n[В разработке: выберите кнопку]",
                                     disable_web_page_preview=True,
                                     parse_mode=ParseMode.HTML, 
                                     reply_markup=faq_kb.faq_testing)
