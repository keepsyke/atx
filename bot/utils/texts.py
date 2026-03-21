from __future__ import annotations

from datetime import datetime, timezone

from bot.models.subscription import Subscription


def start_text() -> str:
    return (
        "Привет! Я помогу оформить цифровую подписку и пришлю ключ сразу после оплаты.\n\n"
        "Выберите действие в меню ниже."
    )


def support_text(username: str, url: str) -> str:
    return (
        "Если нужна помощь, напишите в поддержку.\n"
        f"Контакт: {username}\n"
        f"Ссылка: {url}"
    )


def subscriptions_text(subscriptions: list[Subscription]) -> str:
    if not subscriptions:
        return "У вас пока нет подписок. Нажмите «🛒 Купить», чтобы оформить первую."

    blocks = ["<b>Ваши подписки</b>"]
    now = datetime.now(timezone.utc)
    for subscription in subscriptions:
        status = "активна" if subscription.status == "active" and subscription.expires_at > now else "истекла"
        blocks.append(
            "\n".join(
                [
                    f"• <b>Продукт:</b> {subscription.product_name}",
                    f"  <b>Срок:</b> {subscription.duration_days} дней",
                    f"  <b>Дата окончания:</b> {subscription.expires_at.strftime('%Y-%m-%d %H:%M UTC')}",
                    f"  <b>Статус:</b> {status}",
                ]
            )
        )
    return "\n\n".join(blocks)


def payment_text(product_name: str, days: int, amount: int, reference: str) -> str:
    return (
        f"<b>Почти готово</b>\n"
        f"Продукт: {product_name}\n"
        f"Срок: {days} дней\n"
        f"Сумма: {amount} ₽\n"
        f"Номер платежа: <code>{reference}</code>\n\n"
        "После оплаты нажмите кнопку «✅ Я оплатил»."
    )


def reminder_text(subscription: Subscription, days_before: int) -> str:
    return (
        f"Напоминание: подписка «{subscription.product_name}» закончится через {days_before} дня(ей) — "
        f"{subscription.expires_at.strftime('%Y-%m-%d')}. Продлите доступ заранее."
    )
