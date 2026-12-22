import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://example.com")

if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN в переменных окружения.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    keyboard_rows = [
        [InlineKeyboardButton(text="Купить буст за 25 звёзд", callback_data="buy_boost")]
    ]
    if WEBAPP_URL.startswith("https://") and "example.com" not in WEBAPP_URL:
        keyboard_rows.insert(
            0,
            [InlineKeyboardButton(text="Открыть тапалку", web_app=WebAppInfo(url=WEBAPP_URL))],
        )

    kb = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    await message.answer(
        "Привет! Это бот-тапалка (@clickerrrsixseven_bot).\n"
        "Команды: /start, /buy_boost",
        reply_markup=kb,
    )


@dp.message(Command("buy_boost"))
async def cmd_buy_boost(message: Message):
    link = await bot.create_invoice_link(
        title="Буст x2 на 10 минут",
        description="Удваивает очки за тап",
        payload="boost_x2_10m",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="Буст x2", amount=25)],
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Оплатить 25 звёзд", url=link)]]
    )
    await message.answer("Инвойс на оплату через Telegram Stars:", reply_markup=kb)


@dp.callback_query(F.data == "buy_boost")
async def cb_buy_boost(callback):
    await callback.answer()
    await cmd_buy_boost(callback.message)


@dp.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@dp.message(F.successful_payment)
async def on_successful_payment(message: Message):
    payload = message.successful_payment.invoice_payload
    await message.answer(f"Оплата прошла ({payload}). Буст активирован.")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
