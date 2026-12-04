from aiogram import F, Router
from .start import common_router
from .admin import admin_router
from .catalog import catalog_router
from .chat_support import support_router
from .contact_lead import lead_router
from .fallback import fallback_router
from .faq import faq_router
from .group_handler import group_router

router = Router()
router.include_router(group_router)
private = Router()
private.message.filter(F.chat.type == "private")
private.callback_query.filter(F.message.chat.type == "private")
for child in (common_router, admin_router, catalog_router, faq_router, lead_router, support_router, fallback_router):
    private.include_router(child)
router.include_router(private)
