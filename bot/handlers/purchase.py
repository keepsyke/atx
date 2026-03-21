from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import INSTRUCTION_TEXTS
from bot.database.session import AsyncSessionLocal
from bot.keyboards import (
    device_keyboard,
    payment_keyboard,
    payment_methods_keyboard,
    products_keyboard,
    tariffs_keyboard,
)
from bot.services.catalog_service import CatalogService
from bot.services.provider_factory import get_payment_provider, get_stealthsurf_client
from bot.services.subscription_service import SubscriptionService
from bot.services.user_service import UserService
from bot.utils.texts import payment_text

logger = logging.getLogger(__name__)
router = Router()
catalog_service = CatalogService()
payment_provider = get_payment_provider()
stealthsurf_service = get_stealthsurf_client()


class PurchaseStates(StatesGroup):
    selecting_product = State()
    selecting_tariff = State()
    selecting_payment_method = State()
    waiting_payment = State()
    waiting_instruction_device = State()


@router.message(lambda message: message.text == "🛒 Купить")
async def buy_start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(PurchaseStates.selecting_product)
    await message.answer("Выберите продукт:", reply_markup=products_keyboard())


@router.callback_query(PurchaseStates.selecting_product, F.data.startswith("buy:product:"))
async def product_selected_handler(callback: CallbackQuery, state: FSMContext) -> None:
    product_code = callback.data.split(":", maxsplit=2)[2]
    product = catalog_service.get_product(product_code)
    if product is None or callback.message is None:
        await callback.answer("Продукт не найден", show_alert=True)
        return

    await state.update_data(product_code=product.code, product_name=product.title)
    await state.set_state(PurchaseStates.selecting_tariff)
    await callback.message.edit_text(
        f"Продукт: {product.title}\nВыберите срок:",
        reply_markup=tariffs_keyboard(product.code),
    )
    await callback.answer()


@router.callback_query(PurchaseStates.selecting_tariff, F.data.startswith("buy:tariff:"))
async def tariff_selected_handler(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.message is None:
        await callback.answer()
        return
    _, _, product_code, days_raw = callback.data.split(":")
    days = int(days_raw)
    tariff = catalog_service.get_tariff(product_code, days)
    if tariff is None:
        await callback.answer("Тариф не найден", show_alert=True)
        return

    await state.update_data(duration_days=days, amount=tariff.price)
    await state.set_state(PurchaseStates.selecting_payment_method)
    await callback.message.edit_text(
        f"Срок: {days} дней\nСумма: {tariff.price} ₽\n\nВыберите способ оплаты:",
        reply_markup=payment_methods_keyboard(),
    )
    await callback.answer()


@router.callback_query(PurchaseStates.selecting_payment_method, F.data == "buy:method:mock")
async def payment_method_selected_handler(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.message is None:
        await callback.answer()
        return
    data = await state.get_data()
    async with AsyncSessionLocal() as session:
        user = await UserService(session).get_or_create_user(callback.from_user.id)
        payment = await payment_provider.create_payment(session, user.id, data["amount"])

    await state.update_data(payment_id=payment.payment_id, payment_method="mock", payment_processed=False)
    await state.set_state(PurchaseStates.waiting_payment)
    await callback.message.edit_text(
        payment_text(data["product_name"], data["duration_days"], data["amount"], payment.reference),
        reply_markup=payment_keyboard(payment.payment_id),
    )
    await callback.answer()


@router.callback_query(PurchaseStates.waiting_payment, F.data.startswith("buy:pay:"))
async def payment_confirmed_handler(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.message is None:
        await callback.answer()
        return
    payment_id = int(callback.data.split(":")[-1])
    data = await state.get_data()
    if data.get("payment_processed"):
        await callback.answer("Оплата уже обработана", show_alert=True)
        return
    if data.get("payment_id") != payment_id:
        await callback.answer("Это устаревшая кнопка оплаты", show_alert=True)
        return

    async with AsyncSessionLocal() as session:
        user = await UserService(session).get_or_create_user(callback.from_user.id)
        paid = await payment_provider.check_payment(session, payment_id)
        if not paid:
            await callback.answer("Платёж не найден", show_alert=True)
            return
        try:
            key = await stealthsurf_service.create_key(data["product_name"], data["duration_days"])
            subscription = await SubscriptionService(session).create_subscription(
                user_id=user.id,
                product_name=data["product_name"],
                duration_days=data["duration_days"],
                key=key,
            )
        except Exception:
            logger.exception("Failed to complete purchase for payment_id=%s", payment_id)
            await callback.answer("Не удалось завершить покупку. Попробуйте позже.", show_alert=True)
            return

    await state.update_data(payment_processed=True, subscription_id=subscription.id)
    await state.set_state(PurchaseStates.waiting_instruction_device)

    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        logger.warning("Reply markup already removed for payment_id=%s", payment_id)

    await callback.message.answer(f"Ваш ключ:\n<code>{subscription.key}</code>")
    await callback.message.answer(
        "Оплата прошла успешно. Выберите устройство, и я пришлю простую инструкцию.",
        reply_markup=device_keyboard(subscription.id),
    )
    await callback.answer("Оплата подтверждена")


@router.callback_query(PurchaseStates.waiting_instruction_device, F.data.startswith("instruction:"))
async def instruction_handler(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.message is None:
        await callback.answer()
        return
    _, subscription_id, device_code = callback.data.split(":")
    data = await state.get_data()
    if str(data.get("subscription_id")) != subscription_id:
        await callback.answer("Инструкция уже отправлена для другой покупки", show_alert=True)
        return

    text = INSTRUCTION_TEXTS.get(device_code)
    if text is None:
        await callback.answer("Инструкция не найдена", show_alert=True)
        return

    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        logger.warning("Reply markup already removed for subscription_id=%s", subscription_id)
    await callback.message.answer(text)
    await state.clear()
    await callback.answer()
