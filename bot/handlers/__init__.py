from aiogram import Dispatcher

from bot.handlers import common, errors, purchase, start


def register_routers(dp: Dispatcher) -> None:
    dp.include_router(errors.router)
    dp.include_router(start.router)
    dp.include_router(common.router)
    dp.include_router(purchase.router)
