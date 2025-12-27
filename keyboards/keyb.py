# keyboards/keyb.py
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_reply_keyboard():
    kb = ReplyKeyboardBuilder()
    kb.button(text="⭐ Рефералы")
    kb.button(text="🛒 Купить звёзды")
    kb.button(text="🧠 ИИ помощник")
    kb.button(text="❓ Помощь")
    kb.adjust(2, 2)
    return kb.as_markup(resize_keyboard=True)

def get_main_inline_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Рефералы", callback_data="referrals")],
        [InlineKeyboardButton(text="🛒 Купить звёзды", url="https://t.me/Starsifrebot")],
        [InlineKeyboardButton(text="🧠 ИИ помощник", callback_data="ai_helper")],
        [InlineKeyboardButton(text="❓ Помощь", url="https://t.me/makson228")],
    ])

def get_withdraw_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Вывод от 50 ⭐", callback_data="withdraw")]
    ])

def get_admin_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Поиск по username", callback_data="admin_search")],
        [InlineKeyboardButton(text="🆔 Ввести ID", callback_data="admin_by_id")],
        [InlineKeyboardButton(text="✏️ Изменить звёзды", callback_data="admin_edit_stars")],
        [InlineKeyboardButton(text="📣 Массовая рассылка", callback_data="admin_broadcast")]
    ])