from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.payment import Payment


@dataclass(slots=True)
class PaymentPayload:
    payment_id: int
    amount: int
    reference: str
    provider_label: str
    payment_url: str | None = None


class PaymentProvider(ABC):
    @abstractmethod
    async def create_payment(self, session: AsyncSession, user_id: int, amount: int) -> PaymentPayload:
        raise NotImplementedError

    @abstractmethod
    async def check_payment(self, session: AsyncSession, payment_id: int) -> bool:
        raise NotImplementedError


class MockPaymentProvider(PaymentProvider):
    async def create_payment(self, session: AsyncSession, user_id: int, amount: int) -> PaymentPayload:
        payment = Payment(
            user_id=user_id,
            amount=amount,
            status="pending",
            provider="mock",
            reference=f"MOCK-{uuid4().hex[:10].upper()}",
        )
        session.add(payment)
        await session.commit()
        await session.refresh(payment)
        return PaymentPayload(
            payment_id=payment.id,
            amount=payment.amount,
            reference=payment.reference or "MOCK",
            provider_label="Mock payment",
        )

    async def check_payment(self, session: AsyncSession, payment_id: int) -> bool:
        result = await session.execute(select(Payment).where(Payment.id == payment_id))
        payment = result.scalar_one_or_none()
        if payment is None:
            return False
        if payment.status == "paid":
            return True
        payment.status = "paid"
        await session.commit()
        return True
