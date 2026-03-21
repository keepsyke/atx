from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.database.session import AsyncSessionLocal
from bot.keyboards import main_menu_keyboard
from bot.services.user_service import UserService
from bot.utils.texts import start_text

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    if message.from_user is None:
        return
    async with AsyncSessionLocal() as session:
        await UserService(session).get_or_create_user(message.from_user.id)
    await message.answer(start_text(), reply_markup=main_menu_keyboard())
