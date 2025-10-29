import asyncio
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from urllib.parse import quote

# Токен твоего бота
BOT_TOKEN = "8474398239:AAE7C0ZdNRlsim4mfVfn8eAPksRO4pD2HmU"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🆕 Новое", callback_data="new")],
        [InlineKeyboardButton(text="🔍 Поиск", callback_data="search")]
    ])
    await message.answer("Привет! Выбери:", reply_markup=kb)

@dp.callback_query(lambda c: c.data == "new")
async def new_releases(callback: types.CallbackQuery):
    try:
        r = requests.get("https://api.anilibria.tv/v3/releases?limit=3&sort=-id").json()
        for rel in r:
            title = rel["names"]["ru"] or rel["names"]["en"]
            code = rel["code"]
            poster = "https://anilibria.tv" + rel["posters"]["original"]["url"]
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="▶ Серии", callback_data=f"ep_{code}")]
            ])
            await callback.message.answer_photo(poster, caption=title, reply_markup=kb)
    except:
        await callback.message.answer("❌ Ошибка загрузки.")
    await callback.answer()

@dp.callback_query(lambda c: c.data == "search")
async def search_start(callback: types.CallbackQuery):
    await callback.message.answer("Напиши название аниме:")
    await callback.answer()

@dp.message()
async def search(message: types.Message):
    q = quote(message.text)
    try:
        r = requests.get(f"https://api.anilibria.tv/v3/search?limit=3&q={q}").json()
        if not r:
            await message.answer("Не найдено.")
            return
        for rel in r:
            title = rel["names"]["ru"] or rel["names"]["en"]
            code = rel["code"]
            poster = "https://anilibria.tv" + rel["posters"]["original"]["url"]
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="▶ Серии", callback_data=f"ep_{code}")]
            ])
            await message.answer_photo(poster, caption=title, reply_markup=kb)
    except:
        await message.answer("❌ Ошибка поиска.")

@dp.callback_query(lambda c: c.data.startswith("ep_"))
async def episodes(callback: types.CallbackQuery):
    code = callback.data.split("_")[1]
    try:
        r = requests.get(f"https://api.anilibria.tv/v3/release?code={code}").json()
        pl = r.get("playlist", {})
        for num, ep in list(pl.items())[:3]:
            link = ep["hls"].get("720")
            if link:
                await callback.message.answer(f"Серия {num}:\nhttps://anilibria.tv{link}")
    except:
        await callback.message.answer("❌ Не удалось загрузить серии.")
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
