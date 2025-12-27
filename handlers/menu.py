# handlers/menu.py
from aiogram import types
from aiogram.fsm.context import FSMContext
from config import BOT_USERNAME
from database.db import get_user, create_user
from keyboards.keyb import get_withdraw_kb
from aiogram.types import FSInputFile
from handlers.ai import enter_ai_mode

async def handle_reply_buttons(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    username = message.from_user.username
    create_user(user_id, username=username)

    user = get_user(user_id)
    if user and user[1] and not user[4]:
        from database.db import credit_referrer, mark_credited
        credit_referrer(user[1])
        mark_credited(user_id)
        try:
            await message.bot.send_message(user[1], f"🌟 Вам начислена 1 звезда за реферала! (ID: {user_id})")
        except:
            pass

    if message.text == "⭐ Рефералы":
        ref_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"
        await message.answer_photo(
            photo=FSInputFile("photos/referrals.png"),
            caption=(
                f"📊 <b>Ваша реферальная статистика:</b>\n"
                f"• Привлечено друзей: {user[3] if user else 0}\n"
                f"• Ваши звёзды: {user[2] if user else 0} ⭐\n\n"
                f"🔗 <b>Ваша ссылка:</b>\n<code>{ref_link}</code>\n\n"
                f"За каждого друга, который пройдёт онбординг и нажмёт любую кнопку — вы получите 1 звезду! ✨"
            ),
            parse_mode="HTML",
            reply_markup=get_withdraw_kb()
        )

    elif message.text == "🛒 Купить звёзды":
        await message.answer_photo(
            photo=FSInputFile("photos/buy_stars.png"),
            caption="✨ Перейдите в бота для покупки:",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="➡️ @Starsifrebot", url="https://t.me/Starsifrebot")]
            ])
        )

    elif message.text == "🧠 ИИ помощник":
        await enter_ai_mode(message, state)

    elif message.text == "❓ Помощь":
        await message.answer_photo(
            photo=FSInputFile("photos/help.png"),
            caption="👨‍💻 Поддержка:",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="💬 Написать @makson228", url="https://t.me/makson228")]
            ])
        )