from __future__ import annotations

import logging

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import get_settings
from bot.database.session import AsyncSessionLocal
from bot.models.user import User
from bot.services.subscription_service import SubscriptionService
from bot.utils.texts import reminder_text

logger = logging.getLogger(__name__)


async def send_expiration_reminders(bot: Bot) -> None:
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        service = SubscriptionService(session)
        subscriptions = await service.get_expiring_subscriptions(settings.reminder_days_before_expiration)
        for subscription in subscriptions:
            user = await session.get(User, subscription.user_id)
            if user is None:
                logger.warning("User not found for subscription_id=%s", subscription.id)
                continue
            try:
                await bot.send_message(user.telegram_id, reminder_text(subscription, settings.reminder_days_before_expiration))
                await service.mark_reminded(subscription)
            except Exception:
                logger.exception("Failed to send reminder for subscription_id=%s", subscription.id)


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    settings = get_settings()
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        send_expiration_reminders,
        trigger="cron",
        hour=settings.reminder_hour_utc,
        minute=0,
        kwargs={"bot": bot},
        id="expiration-reminders",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler
