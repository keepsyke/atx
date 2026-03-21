from bot.database.base import Base
from bot.database.session import engine
from bot.models import payment, subscription, user  # noqa: F401


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
