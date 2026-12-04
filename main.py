import asyncio
from contextlib import suppress
from aiogram import Bot, Dispatcher
from app.handlers import router
from app.database.database import async_main, engine
from app.utils.antispam import cleanup_task
from app.utils.antispam_middleware import AntiSpamMiddleware
from config import settings

def create_dispatcher():
    dp = Dispatcher()
    dp.message.middleware.register(AntiSpamMiddleware())
    dp.callback_query.middleware.register(AntiSpamMiddleware())
    dp.include_router(router)
    return dp

async def main():
    await async_main()
    dp = create_dispatcher()
    if settings.MODE == "demo":
        from app.demo import run_demo
        try:
            await run_demo(dp)
        finally:
            await dp.storage.close()
            await engine.dispose()
        return
    bot = Bot(settings.BOT_TOKEN.get_secret_value())
    cleanup = asyncio.create_task(cleanup_task())
    try:
        await dp.start_polling(bot)
    finally:
        cleanup.cancel()
        with suppress(asyncio.CancelledError):
            await cleanup
        await bot.session.close()
        await dp.storage.close()
        await engine.dispose()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
