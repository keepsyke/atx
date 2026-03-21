from __future__ import annotations

from aiogram import Router
from aiogram.types import Message

from config import get_settings
from bot.database.session import AsyncSessionLocal
from bot.keyboards import main_menu_keyboard
from bot.services.subscription_service import SubscriptionService
from bot.services.user_service import UserService
from bot.utils.texts import subscriptions_text, support_text

router = Router()


@router.message(lambda message: message.text == "📦 Мои подписки")
async def subscriptions_handler(message: Message) -> None:
    if message.from_user is None:
        return
    async with AsyncSessionLocal() as session:
        user = await UserService(session).get_or_create_user(message.from_user.id)
        subscriptions = await SubscriptionService(session).list_user_subscriptions(user.id)
    await message.answer(subscriptions_text(subscriptions), reply_markup=main_menu_keyboard())


@router.message(lambda message: message.text == "🆘 Поддержка")
async def support_handler(message: Message) -> None:
    settings = get_settings()
    await message.answer(
        support_text(settings.bot_support_username, str(settings.bot_support_url)),
        reply_markup=main_menu_keyboard(),
        disable_web_page_preview=True,
    )
