import asyncio, os, uuid
import edge_tts
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile

TOKEN = os.getenv("BOT_TOKEN")
VOICE = "uz-UZ-MadinaNeural"  # yoki uz-UZ-SardorNeural

bot = Bot(TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start(m: types.Message):
    await m.answer("Matn yuboring, men uni ovozga aylantiraman 🎙")

@dp.message()
async def tts(m: types.Message):
    if not m.text:
        return
    path = f"{uuid.uuid4()}.mp3"
    try:
        await edge_tts.Communicate(m.text, VOICE).save(path)
        await m.answer_voice(FSInputFile(path))
    finally:
        if os.path.exists(path):
            os.remove(path)

async def main():
    await dp.start_polling(bot)

asyncio.run(main())
