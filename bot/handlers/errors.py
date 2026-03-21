from __future__ import annotations

import logging

from aiogram import Router
from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)
router = Router()


@router.errors()
async def error_handler(event: ErrorEvent) -> bool:
    logger.exception("Unhandled exception occurred", exc_info=event.exception)
    if event.update.message:
        await event.update.message.answer("Произошла ошибка. Попробуйте ещё раз чуть позже.")
    elif event.update.callback_query:
        await event.update.callback_query.answer("Произошла ошибка. Попробуйте позже.", show_alert=True)
    return True
