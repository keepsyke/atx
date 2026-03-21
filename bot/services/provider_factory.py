from __future__ import annotations

from config import get_settings
from bot.services.payment_service import MockPaymentProvider, PaymentProvider
from bot.services.stealthsurf_service import StealthSurfService, get_stealthsurf_service


def get_payment_provider() -> PaymentProvider:
    settings = get_settings()
    if settings.payment_provider == "mock":
        return MockPaymentProvider()
    raise ValueError(f"Unsupported payment provider: {settings.payment_provider}")


def get_stealthsurf_client() -> StealthSurfService:
    return get_stealthsurf_service()
