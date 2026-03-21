diff --git a/README.md b/README.md
new file mode 100644
index 0000000000000000000000000000000000000000..43a18748bc7fb6aedd221e56a35fac90f785b82f
--- /dev/null
+++ b/README.md
@@ -0,0 +1,41 @@
+# StealthSurf Telegram Bot
+
+Telegram-бот на `aiogram 3` для продажи цифровых подписок с модульной архитектурой, SQLite/SQLAlchemy, mock-платежами, mock-интеграцией StealthSurf и ежедневными напоминаниями о продлении.
+
+## Возможности
+- покупка двух продуктов: «Белый интернет» и «Безопасный интернет»;
+- выбор тарифов на 30 / 180 / 365 дней;
+- mock-оплата через абстракцию `PaymentProvider`;
+- mock-выдача ключа через `StealthSurfService`;
+- хранение пользователей, платежей и подписок в БД;
+- раздел «Мои подписки»;
+- поддержка с кнопкой на аккаунт/ссылку;
+- FSM-сценарий покупки;
+- ежедневный APScheduler job для напоминаний за 3 дня до окончания.
+
+## Быстрый старт
+1. Скопируйте `.env.example` в `.env`.
+2. Укажите `BOT_TOKEN`.
+3. Установите зависимости:
+   ```bash
+   pip install -e .
+   ```
+4. Запустите бота:
+   ```bash
+   python main.py
+   ```
+
+## Архитектура
+- `config.py` — конфигурация приложения и каталоги продуктов/тарифов;
+- `bot/database` — engine, session factory и инициализация БД;
+- `bot/models` — SQLAlchemy-модели;
+- `bot/services` — бизнес-логика пользователей, подписок, платежей и StealthSurf;
+- `bot/handlers` — роутеры aiogram;
+- `bot/keyboards` — reply/inline клавиатуры;
+- `bot/utils` — логирование, тексты и планировщик;
+- `bot/middlewares` — middleware для логирования действий пользователя.
+
+## Переход на PostgreSQL
+Достаточно заменить `DATABASE_URL` на PostgreSQL DSN, например:
+`postgresql+asyncpg://user:password@localhost:5432/stealthsurf`
+и установить драйвер `asyncpg`.
