from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.subscription import Subscription


class SubscriptionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_subscription(
        self,
        user_id: int,
        product_name: str,
        duration_days: int,
        key: str,
    ) -> Subscription:
        now = datetime.now(timezone.utc)
        subscription = Subscription(
            user_id=user_id,
            product_name=product_name,
            duration_days=duration_days,
            key=key,
            created_at=now,
            expires_at=now + timedelta(days=duration_days),
            status="active",
        )
        self.session.add(subscription)
        await self.session.commit()
        await self.session.refresh(subscription)
        return subscription

    async def list_user_subscriptions(self, user_id: int) -> list[Subscription]:
        result = await self.session.execute(
            select(Subscription).where(Subscription.user_id == user_id).order_by(Subscription.expires_at.desc())
        )
        subscriptions = list(result.scalars().all())
        await self._sync_statuses(subscriptions)
        return subscriptions

    async def get_expiring_subscriptions(self, days_before: int) -> list[Subscription]:
        now = datetime.now(timezone.utc)
        window_start = now + timedelta(days=days_before)
        window_end = window_start + timedelta(days=1)
        result = await self.session.execute(
            select(Subscription).where(
                and_(
                    Subscription.status == "active",
                    Subscription.expires_at >= window_start,
                    Subscription.expires_at < window_end,
                    Subscription.reminded_at.is_(None),
                )
            )
        )
        subscriptions = list(result.scalars().all())
        await self._sync_statuses(subscriptions)
        return [subscription for subscription in subscriptions if subscription.status == "active"]

    async def mark_reminded(self, subscription: Subscription) -> None:
        subscription.reminded_at = datetime.now(timezone.utc)
        await self.session.commit()

    async def _sync_statuses(self, subscriptions: list[Subscription]) -> None:
        now = datetime.now(timezone.utc)
        updated = False
        for subscription in subscriptions:
            if subscription.status == "active" and subscription.expires_at <= now:
                subscription.status = "expired"
                updated = True
        if updated:
            await self.session.commit()
