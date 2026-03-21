from __future__ import annotations

import secrets
import string
from abc import ABC, abstractmethod

from config import get_settings


class StealthSurfService(ABC):
    @abstractmethod
    async def create_key(self, product: str, duration: int) -> str:
        raise NotImplementedError


class MockStealthSurfService(StealthSurfService):
    async def create_key(self, product: str, duration: int) -> str:
        del product, duration
        alphabet = string.ascii_uppercase + string.digits
        parts = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3)]
        return f"SS-{'-'.join(parts)}"


def get_stealthsurf_service() -> StealthSurfService:
    settings = get_settings()
    if settings.stealthsurf_mode == "mock":
        return MockStealthSurfService()
    raise ValueError(f"Unsupported StealthSurf mode: {settings.stealthsurf_mode}")
