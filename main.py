from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.database import engine
from bot.database.init_db import init_db
from bot.handlers import register_routers
from bot.middlewares import UserActionLoggingMiddleware
from bot.utils.logging import setup_logging
from bot.utils.scheduler import setup_scheduler
from config import get_settings


async def main() -> None:
    setup_logging()
    settings = get_settings()
    logger = logging.getLogger(__name__)

    await init_db()
    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.middleware(UserActionLoggingMiddleware())
    dp.callback_query.middleware(UserActionLoggingMiddleware())
    register_routers(dp)

    scheduler = setup_scheduler(bot)
    logger.info("Bot started")
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await engine.dispose()
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
