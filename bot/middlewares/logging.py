from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

logger = logging.getLogger(__name__)


class UserActionLoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.from_user:
            logger.info("Message from user_id=%s text=%s", event.from_user.id, event.text)
        elif isinstance(event, CallbackQuery) and event.from_user:
            logger.info("Callback from user_id=%s data=%s", event.from_user.id, event.data)
        return await handler(event, data)
