from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Tariff(BaseModel):
    days: int
    price: int


class Product(BaseModel):
    code: str
    title: str
    tariffs: list[Tariff]


class Settings(BaseSettings):
    bot_token: str = Field(alias="BOT_TOKEN")
    bot_support_username: str = Field(default="@support_username", alias="BOT_SUPPORT_USERNAME")
    bot_support_url: HttpUrl = Field(default="https://t.me/support_username", alias="BOT_SUPPORT_URL")
    database_url: str = Field(default="sqlite+aiosqlite:///./bot.db", alias="DATABASE_URL")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    payment_provider: Literal["mock"] = Field(default="mock", alias="PAYMENT_PROVIDER")
    stealthsurf_mode: Literal["mock"] = Field(default="mock", alias="STEALTHSURF_MODE")
    reminder_days_before_expiration: int = Field(default=3, alias="REMINDER_DAYS_BEFORE_EXPIRATION")
    reminder_hour_utc: int = Field(default=9, alias="REMINDER_HOUR_UTC")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


PRODUCTS: list[Product] = [
    Product(
        code="white_internet",
        title="Белый интернет",
        tariffs=[
            Tariff(days=30, price=499),
            Tariff(days=180, price=2490),
            Tariff(days=365, price=4590),
        ],
    ),
    Product(
        code="safe_internet",
        title="Безопасный интернет",
        tariffs=[
            Tariff(days=30, price=699),
            Tariff(days=180, price=3490),
            Tariff(days=365, price=6490),
        ],
    ),
]

INSTRUCTION_TEXTS: dict[str, str] = {
    "android": (
        "<b>Android</b>\n"
        "1. Откройте приложение для VPN на телефоне.\n"
        "2. Нажмите кнопку добавления нового ключа.\n"
        "3. Вставьте ключ из предыдущего сообщения и сохраните его.\n"
        "4. Включите подключение."
    ),
    "iphone": (
        "<b>iPhone</b>\n"
        "1. Установите приложение для подключения из App Store.\n"
        "2. Выберите импорт ключа или ручное добавление.\n"
        "3. Вставьте ключ из предыдущего сообщения и подтвердите импорт.\n"
        "4. Разрешите VPN и включите подключение."
    ),
    "pc": (
        "<b>ПК</b>\n"
        "1. Откройте приложение для Windows или macOS.\n"
        "2. Добавьте новый ключ доступа.\n"
        "3. Вставьте ключ из предыдущего сообщения.\n"
        "4. Сохраните настройки и нажмите подключиться."
    ),
}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def get_product_by_code(code: str) -> Product | None:
    return next((product for product in PRODUCTS if product.code == code), None)


def get_tariff(product_code: str, days: int) -> Tariff | None:
    product = get_product_by_code(product_code)
    if product is None:
        return None
    return next((tariff for tariff in product.tariffs if tariff.days == days), None)
