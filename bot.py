
import os
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=TOKEN)
dp = Dispatcher()

db = sqlite3.connect("family.db")
db.row_factory = sqlite3.Row

db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    balance INTEGER DEFAULT 100,
    rank TEXT DEFAULT 'Новичок'
)
""")
db.commit()


def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Мой профиль", callback_data="profile"),
            InlineKeyboardButton(text="👥 Участники", callback_data="members")
        ],
        [
            InlineKeyboardButton(text="💰 Общая казна", callback_data="treasury"),
            InlineKeyboardButton(text="🏆 Рейтинг", callback_data="rating")
        ],
        [
            InlineKeyboardButton(text="📜 Задания", callback_data="tasks"),
            InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")
        ],
        [
            InlineKeyboardButton(text="👑 Панель администратора", callback_data="admin")
        ]
    ])


def register_user(user):
    db.execute(
        "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
        (user.id, user.full_name)
    )
    db.execute(
        "UPDATE users SET username = ? WHERE user_id = ?",
        (user.full_name, user.id)
    )
    db.commit()


@dp.message(CommandStart())
async def start(message: Message):
    register_user(message.from_user)

    await message.answer(
        "👑 CHUPA CHUPS FAMILY\n\n"
        "Добро пожаловать в нашу семью!\n"
        "Здесь начинается твоя история.\n\n"
        "Выбери нужный раздел:",
        reply_markup=menu()
    )


@dp.callback_query(F.data == "profile")
async def profile(call: CallbackQuery):
    register_user(call.from_user)

    user = db.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (call.from_user.id,)
    ).fetchone()

    await call.message.edit_text(
        "👤 ТВОЙ ПРОФИЛЬ\n\n"
        f"Имя: {user['username']}\n"
        f"Звание: {user['rank']}\n"
        f"Баланс: 💰 {user['balance']} монет",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "members")
async def members(call: CallbackQuery):
    users = db.execute(
        "SELECT username, rank FROM users ORDER BY user_id"
    ).fetchall()

    result = "👥 УЧАСТНИКИ СЕМЬИ\n\n"

    if not users:
        result += "Пока участников нет."
    else:
        for i, user in enumerate(users, 1):
            result += f"{i}. {user['username']} — {user['rank']}\n"

    await call.message.edit_text(result, reply_markup=menu())
    await call.answer()


@dp.callback_query(F.data == "treasury")
async def treasury(call: CallbackQuery):
    total = db.execute(
        "SELECT SUM(balance) FROM users"
    ).fetchone()[0] or 0

    await call.message.edit_text(
        "💰 ОБЩАЯ КАЗНА\n\n"
        f"Общий капитал семьи: {total} монет",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "rating")
async def rating(call: CallbackQuery):
    users = db.execute(
        "SELECT username, balance FROM users "
        "ORDER BY balance DESC LIMIT 10"
    ).fetchall()

    result = "🏆 РЕЙТИНГ СЕМЬИ\n\n"

    for i, user in enumerate(users, 1):
        result += f"{i}. {user['username']} — {user['balance']} 💰\n"

    await call.message.edit_text(result, reply_markup=menu())
    await call.answer()


@dp.callback_query(F.data == "tasks")
async def tasks(call: CallbackQuery):
    await call.message.edit_text(
        "📜 ЗАДАНИЯ СЕМЬИ\n\n"
        "Пока заданий нет.\n"
        "Скоро здесь появятся поручения с наградами!",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "settings")
async def settings(call: CallbackQuery):
    await call.message.edit_text(
        "⚙️ НАСТРОЙКИ\n\n"
        "Настройки семьи появятся в следующих обновлениях.",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "admin")
async def admin(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID or ADMIN_ID == 0:
        await call.answer("⛔ Доступ только для администратора!", show_alert=True)
        return

    await call.message.edit_text(
        "👑 ПАНЕЛЬ АДМИНИСТРАТОРА\n\n"
        "Ты являешься главой семьи!\n"
        "Дополнительные инструменты управления добавим следующим этапом.",
        reply_markup=menu()
    )
    await call.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN в переменных окружения")

    await bot.delete_webhook(drop_pending_updates=True)
    print("CHUPA CHUPS FAMILY запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
