# handlers/start.py
from aiogram import types
from aiogram.fsm.context import FSMContext
from flyerapi import Flyer
from config import BOT_USERNAME, FLYER_KEY
from database.db import create_user
from keyboards.keyb import get_main_inline_keyboard, get_main_reply_keyboard
from aiogram.types import FSInputFile

flyer = Flyer(FLYER_KEY)

async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username

    referrer_id = None
    args = message.text.split()
    if len(args) > 1:
        try:
            referrer_id = int(args[1])
            if referrer_id == user_id:
                referrer_id = None
        except ValueError:
            pass

    create_user(user_id, referrer_id, username)

    access_granted = await flyer.check(
        user_id=user_id,
        language_code=message.from_user.language_code,
    )

    if not access_granted:
        return

    await message.bot.send_photo(
        chat_id=message.chat.id,
        photo=FSInputFile("photos/main.png"),
        caption=(
            "🎉 Поздравляем! Вы успешно прошли проверку!\n\n"
            "Теперь вы получаете доступ ко всем функциям бота. "
            "Используйте кнопки ниже, чтобы приобрести звезды, "
            "общаться с ИИ или ЗАРАБОТАТЬ на друзьях!"
        ),
        reply_markup=get_main_inline_keyboard()
    )
    await message.answer("🔽 Или используйте удобное меню внизу:", reply_markup=get_main_reply_keyboard())