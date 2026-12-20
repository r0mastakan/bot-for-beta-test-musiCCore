"""
Бот для заявок на бета-тест musiCCore.

Установка:   pip install aiogram
Переменные:  BOT_TOKEN  - токен от @BotFather
             ADMIN_ID   - твой числовой Telegram ID (узнать у @userinfobot)
Запуск:      python bot.py
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "ВСТАВЬ_ТОКЕН_СЮДА")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

ACCEPT_TEXT = (
    "Вы были приняты в команду бета-тестеров musiCCore! "
    "Ваша ссылка на сайт: https://musiccore.up.railway.app/. "
    "Если вы заметите баг, или захотите предложить добавить что либо в сервис, "
    "пишите в этот чат: https://t.me/+U5X6naIQH_4zOWY9."
)

logging.basicConfig(level=logging.INFO)
bot = Bot(BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Это набор в бета-тест musiCCore.\n\n"
        "Напиши одним сообщением заявку: кто ты, чем занимаешься в музыке "
        "и почему хочешь попасть в бета-тест."
    )


@dp.message(F.text, F.from_user.id != ADMIN_ID)
async def new_application(message: Message):
    user = message.from_user
    username = f"@{user.username}" if user.username else "нет username"

    text = (
        "📩 Новая заявка на бета-тест\n\n"
        f"Имя: {user.full_name}\n"
        f"Username: {username}\n"
        f"ID: {user.id}\n\n"
        f"Сообщение:\n{message.text}"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Принять", callback_data=f"acc:{user.id}"),
                InlineKeyboardButton(text="❌ Отклонить", callback_data=f"rej:{user.id}"),
            ]
        ]
    )
    await bot.send_message(ADMIN_ID, text, reply_markup=kb)
    await message.answer("Заявка отправлена! Как только её рассмотрят, я напишу тебе.")


@dp.message(F.from_user.id != ADMIN_ID)
async def not_text(message: Message):
    await message.answer("Пожалуйста, отправь заявку текстом.")


@dp.callback_query(F.data.startswith(("acc:", "rej:")))
async def decision(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Нет доступа", show_alert=True)
        return

    action, user_id = call.data.split(":")
    user_id = int(user_id)

    if action == "acc":
        try:
            await bot.send_message(user_id, ACCEPT_TEXT, disable_web_page_preview=True)
            status = "✅ ПРИНЯТ"
        except Exception as e:
            status = f"⚠️ Принят, но сообщение не доставлено ({e})"
    else:
        status = "❌ ОТКЛОНЁН"

    # убираем кнопки и дописываем статус, чтобы нельзя было нажать повторно
    await call.message.edit_text(f"{call.message.text}\n\nСтатус: {status}", reply_markup=None)
    await call.answer("Готово")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
