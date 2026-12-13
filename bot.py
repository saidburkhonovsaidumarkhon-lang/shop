import asyncio
import json
import os
from html import escape

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, WebAppInfo
BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
APP_URL = os.environ["APP_URL"]

bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


@dp.message(CommandStart())
async def start(m: Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🛍 Открыть магазин", web_app=WebAppInfo(url=APP_URL))]],
        resize_keyboard=True,
    )
    await m.answer("Добро пожаловать! Нажмите кнопку ниже, чтобы открыть каталог.", reply_markup=kb)
@dp.message(F.web_app_data)
async def on_order(m: Message):
    o = json.loads(m.web_app_data.data)
    lines = "\n".join(
        f"• {escape(i['name'])} × {i['qty']} = {i['qty'] * i['price']:,} ₽".replace(",", " ")
        for i in o["items"]
    )
    user = m.from_user
    link = f"@{user.username}" if user.username else f"id {user.id}"
    text = (
        f"🛒 <b>Новый заказ</b>\n\n{lines}\n\n"
        f"<b>Итого: {o['total']:,} ₽</b>\n\n".replace(",", " ")
        + f"Имя: {escape(o['name'])}\n"
        f"Телефон: {escape(o['phone'])}\n"
        f"Адрес: {escape(o['address'])}\n"
        f"Комментарий: {escape(o.get('comment') or '—')}\n"
        f"Telegram: {link}"
    )
    await bot.send_message(ADMIN_ID, text)
    await m.answer("✅ Заказ принят! Мы скоро свяжемся с вами.")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())