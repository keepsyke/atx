# StealthSurf Telegram Bot

Telegram-бот на `aiogram 3` для продажи цифровых подписок с модульной архитектурой, SQLite/SQLAlchemy, mock-платежами, mock-интеграцией StealthSurf и ежедневными напоминаниями о продлении.

## Возможности
- покупка продуктов «Белый интернет» и «Безопасный интернет»;
- выбор тарифов на 30 / 180 / 365 дней;
- mock-оплата через абстракцию `PaymentProvider`;
- mock-выдача ключа через `StealthSurfService`;
- хранение пользователей, платежей и подписок в БД;
- раздел «Мои подписки» и поддержка;
- FSM-сценарий покупки;
- ежедневный APScheduler job для напоминаний за 3 дня до окончания;
- готовность к замене SQLite на PostgreSQL через `DATABASE_URL`.

## Быстрый старт
1. Скопируйте `.env.example` в `.env`.
2. Укажите `BOT_TOKEN`.
3. Установите зависимости:
   ```bash
   pip install -e .
   ```
4. Запустите бота:
   ```bash
   python main.py
   ```

## Архитектура
- `config.py` — конфигурация приложения, каталог продуктов и тексты инструкций;
- `bot/database` — engine, session factory и инициализация БД;
- `bot/models` — SQLAlchemy-модели `User`, `Payment`, `Subscription`;
- `bot/services` — бизнес-логика пользователей, подписок, платежей и StealthSurf;
- `bot/handlers` — роутеры aiogram и FSM-сценарии;
- `bot/keyboards` — reply/inline клавиатуры;
- `bot/utils` — логирование, тексты и планировщик;
- `bot/middlewares` — middleware для логирования действий пользователя.

## Переход на PostgreSQL
Замените `DATABASE_URL` на PostgreSQL DSN, например:
`postgresql+asyncpg://user:password@localhost:5432/stealthsurf`
и установите драйвер `asyncpg`.
