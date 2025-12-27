# handlers/ai.py
import httpx
import logging
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import DEEPSEEK_API_KEY, BOT_USERNAME
from database.db import get_user
from aiogram.types import FSInputFile
from keyboards.keyb import get_main_reply_keyboard

class UserState(StatesGroup):
    AI_DIALOG = State()

async def enter_ai_mode(message: types.Message, state: FSMContext):
    await state.set_state(UserState.AI_DIALOG)
    await message.answer_photo(
        photo=FSInputFile("photos/ai.png"),
        caption="💬 Вы в режиме общения с <b>DeepSeek ИИ</b>.\nОтправьте любой вопрос. Чтобы выйти — нажмите любую кнопку меню.",
        parse_mode="HTML",
        reply_markup=get_main_reply_keyboard()
    )

async def ai_dialog_handler(message: types.Message, state: FSMContext):
    if not message.text:
        return
    user = get_user(message.from_user.id)
    if not user:
        await state.clear()
        await message.answer("Сначала завершите онбординг через /start")
        return

    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "HTTP-Referer": f"https://t.me/{BOT_USERNAME}",
                    "X-Title": "XFStarBot",
                },
                json={"model": "deepseek/deepseek-chat", "messages": [{"role": "user", "content": message.text}]}
            )
            if r.status_code == 200:
                ans = r.json()["choices"][0]["message"]["content"]
                if len(ans) > 4000:
                    ans = ans[:3997] + "..."
                await message.answer(f"🧠 <b>DeepSeek:</b>\n{ans}", parse_mode="HTML")
            else:
                await message.answer("😔 ИИ недоступен.")
    except Exception as e:
        logging.error(f"ИИ ошибка: {e}")
        await message.answer("⚠️ Ошибка ИИ.")