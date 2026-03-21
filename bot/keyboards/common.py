from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import INSTRUCTION_TEXTS, PRODUCTS

DEVICE_LABELS = {"android": "Android", "iphone": "iPhone", "pc": "ПК"}


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛒 Купить")],
            [KeyboardButton(text="📦 Мои подписки")],
            [KeyboardButton(text="🆘 Поддержка")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие",
    )


def products_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for product in PRODUCTS:
        builder.button(text=product.title, callback_data=f"buy:product:{product.code}")
    builder.adjust(1)
    return builder.as_markup()


def tariffs_keyboard(product_code: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    product = next((product for product in PRODUCTS if product.code == product_code), None)
    if product is None:
        raise ValueError(f"Unknown product code: {product_code}")
    for tariff in product.tariffs:
        builder.button(
            text=f"{tariff.days} дней — {tariff.price} ₽",
            callback_data=f"buy:tariff:{product_code}:{tariff.days}",
        )
    builder.adjust(1)
    return builder.as_markup()


def payment_methods_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Mock оплата", callback_data="buy:method:mock")
    return builder.as_markup()


def payment_keyboard(payment_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Я оплатил", callback_data=f"buy:pay:{payment_id}")
    return builder.as_markup()


def device_keyboard(subscription_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code in INSTRUCTION_TEXTS:
        builder.button(text=DEVICE_LABELS[code], callback_data=f"instruction:{subscription_id}:{code}")
    builder.adjust(1)
    return builder.as_markup()
