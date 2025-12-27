# handlers/withdraw.py
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMIN_ID
from database.db import get_user, set_user_stars

class WithdrawState(StatesGroup):
    ENTER_AMOUNT = State()
    ENTER_USERNAME = State()

async def start_withdraw(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    user = get_user(user_id)
    stars = user[2] if user else 0
    if stars < 50:
        await callback.message.answer("❌ Минимальная сумма вывода — 50 ⭐.")
        return
    await state.set_state(WithdrawState.ENTER_AMOUNT)
    await callback.message.answer("Введите количество звёзд для вывода (минимум 50):")

async def withdraw_amount(message: types.Message, state: FSMContext):
    try:
        amount = int(message.text)
    except ValueError:
        await message.answer("❌ Введите число.")
        return
    user = get_user(message.from_user.id)
    if not user or amount < 50 or amount > user[2]:
        await message.answer(f"❌ Минимум 50 ⭐, у вас {user[2] if user else 0}.")
        return
    await state.update_data(amount=amount)
    await state.set_state(WithdrawState.ENTER_USERNAME)
    await message.answer("Введите @username получателя (без @):")

async def withdraw_username(message: types.Message, state: FSMContext):
    username = message.text.strip().lstrip('@')
    if not username or len(username) < 3:
        await message.answer("❌ Некорректный username.")
        return
    data = await state.get_data()
    amount = data["amount"]
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user:
        await state.clear()
        return

    set_user_stars(user_id, user[2] - amount)

    mention = f"@{message.from_user.username}" if message.from_user.username else f"ID{user_id}"
    await message.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            f"💸 <b>Заявка на вывод!</b>\n"
            f"• От: {mention} (ID: {user_id})\n"
            f"• Получатель: @{username}\n"
            f"• Сумма: {amount} ⭐"
        ),
        parse_mode="HTML"
    )
    await message.answer(f"✅ Заявка отправлена! Получатель: @{username}")
    await state.clear()