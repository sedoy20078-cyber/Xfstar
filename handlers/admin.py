# handlers/admin.py
import asyncio
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMIN_ID
from database.db import get_user, set_user_stars, get_all_users, get_user_by_username, create_user
from keyboards.keyb import get_admin_kb

class AdminState(StatesGroup):
    SEARCH_USERNAME = State()
    ENTER_ID = State()
    EDIT_STARS = State()       # редактирование звёзд по ID
    EDIT_STARS_BY_USERNAME = State()  # редактирование по username (опционально)
    MASS_MESSAGE = State()

async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("👑 <b>Админ-панель</b>", reply_markup=get_admin_kb(), parse_mode="HTML")

async def admin_menu(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    await callback.answer()

    if callback.data == "admin_search":
        await state.set_state(AdminState.SEARCH_USERNAME)
        await callback.message.answer("Введите username (без @):")
    elif callback.data == "admin_by_id":
        await state.set_state(AdminState.ENTER_ID)
        await callback.message.answer("Введите ID пользователя:")
    elif callback.data == "admin_edit_stars":
        await state.set_state(AdminState.ENTER_ID)
        await state.update_data(mode="edit_stars")
        await callback.message.answer("✏️ Введите ID пользователя, у которого хотите изменить звёзды:")
    elif callback.data == "admin_broadcast":
        await state.set_state(AdminState.MASS_MESSAGE)
        await callback.message.answer("Введите текст рассылки:")

# === Поиск по username ===
async def admin_search_username(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    username = message.text.strip().lower()
    user = get_user_by_username(username)
    if not user:
        await message.answer("❌ Пользователь не найден.")
        return
    ref = f"ID{user[1]}" if user[1] else "—"
    await message.answer(
        f"👤 <b>Найден пользователь ID {user[0]}</b>\n"
        f"• Username: @{user[5] if user[5] else '—'}\n"
        f"• Звёзды: {user[2]} ⭐\n"
        f"• Рефералов: {user[3]}\n"
        f"• Приглашён от: {ref}",
        parse_mode="HTML"
    )
    await state.clear()

# === Ввод ID (просмотр или редактирование) ===
async def admin_enter_id(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ ID должен быть числом.")
        return

    data = await state.get_data()
    mode = data.get("mode")

    user = get_user(user_id)
    if not user:
        create_user(user_id)
        user = (user_id, None, 0, 0, 0, None)

    if mode == "edit_stars":
        await state.update_data(edit_user_id=user_id)
        await state.set_state(AdminState.EDIT_STARS)
        await message.answer(
            f"У пользователя ID {user_id} сейчас {user[2]} ⭐.\n"
            "Введите новое количество звёзд:"
        )
    else:
        ref = f"ID{user[1]}" if user[1] else "—"
        await message.answer(
            f"👤 <b>Пользователь ID {user_id}</b>\n"
            f"• Username: @{user[5] if user[5] else '—'}\n"
            f"• Звёзды: {user[2]} ⭐\n"
            f"• Рефералов: {user[3]}\n"
            f"• Приглашён от: {ref}",
            parse_mode="HTML"
        )
        await state.clear()

# === РЕДАКТИРОВАНИЕ ЗВЁЗД ===
async def admin_edit_stars(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        stars = int(message.text)
        if stars < 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Введите неотрицательное число.")
        return

    data = await state.get_data()
    user_id = data["edit_user_id"]
    set_user_stars(user_id, stars)
    await message.answer(f"✅ У пользователя ID {user_id} теперь {stars} ⭐.")
    await state.clear()

# === МАССОВАЯ РАССЫЛКА ===
async def admin_broadcast(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text
    users = get_all_users()
    success = 0
    for user_id in users:
        try:
            await message.bot.send_message(user_id, f"📣 <b>Рассылка:</b>\n\n{text}", parse_mode="HTML")
            success += 1
        except:
            pass
        await asyncio.sleep(0.05)
    await message.answer(f"✅ Рассылка отправлена {success} из {len(users)} пользователей.")
    await state.clear()