# bot.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters import CommandStart, Command
from config import BOT_TOKEN
from database.db import init_db
from handlers.start import cmd_start
from handlers.menu import handle_reply_buttons
from handlers.ai import ai_dialog_handler, UserState
from handlers.withdraw import start_withdraw, withdraw_amount, withdraw_username, WithdrawState
from handlers.admin import (
    admin_panel, admin_menu,
    admin_search_username, admin_enter_id,
    admin_edit_stars, admin_broadcast,
    AdminState
)
from aiogram import F

async def main():
    init_db()
    storage = MemoryStorage()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=storage)

    # Регистрация хендлеров
    dp.message.register(cmd_start, CommandStart())
    dp.message.register(admin_panel, Command("admin"))
    dp.message.register(handle_reply_buttons, F.text.in_({
        "⭐ Рефералы", "🛒 Купить звёзды", "🧠 ИИ помощник", "❓ Помощь"
    }))
    dp.message.register(withdraw_amount, WithdrawState.ENTER_AMOUNT)
    dp.message.register(withdraw_username, WithdrawState.ENTER_USERNAME)
    dp.message.register(ai_dialog_handler, UserState.AI_DIALOG)
    dp.message.register(admin_search_username, AdminState.SEARCH_USERNAME)
    dp.message.register(admin_enter_id, AdminState.ENTER_ID)
    dp.message.register(admin_edit_stars, AdminState.EDIT_STARS)
    dp.message.register(admin_broadcast, AdminState.MASS_MESSAGE)

    dp.callback_query.register(start_withdraw, F.data == "withdraw")
    dp.callback_query.register(admin_menu, F.data.in_({
        "admin_search", "admin_by_id", "admin_edit_stars", "admin_broadcast"
    }))

    await bot.delete_webhook(drop_pending_updates=True)
    logging.basicConfig(level=logging.INFO)
    print("✅ Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())