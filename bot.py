import asyncio, os, re, uuid, shutil
import edge_tts, imageio_ffmpeg
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
VOICE = "uz-UZ-SardorNeural"  # faqat audio yuborilmasa ishlatiladi
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

bot = Bot(TOKEN)
dp = Dispatcher()
S = {}
LOCK = asyncio.Semaphore(1)

async def run(*cmd):
    p = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    _, err = await p.communicate()
    if p.returncode:
        raise RuntimeError(err.decode()[-400:])

async def duration(path):
    p = await asyncio.create_subprocess_exec(
        FFMPEG, "-i", path, stderr=asyncio.subprocess.PIPE)
    _, err = await p.communicate()
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err.decode()).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)

def to_sec(t):
    s = 0
    for x in t.split(":"):
        s = s * 60 + int(x)
    return s

async def clip(video, voice, start, ln, vstart, out):
    await run(FFMPEG, "-y", "-ss", str(start), "-i", video,
              "-ss", str(vstart), "-i", voice,
              "-map", "0:v:0", "-map", "1:a:0",
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
              "-pix_fmt", "yuv420p", "-c:a", "aac", "-af", "apad",
              "-t", str(ln), "-movflags", "+faststart", out)

KB = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="a) Vaqt oralig'i", callback_data="a")],
    [InlineKeyboardButton(text="b) Ovoz tugaguncha", callback_data="b")],
    [InlineKeyboardButton(text="c) Bo'laklarga bo'lish", callback_data="c")],
])

def has_voice(st):
    return "audio" in st or "text" in st

async def process(m, st, mode, a=0, b=0):
    async with LOCK:
        job = f"job_{uuid.uuid4().hex}"
        os.makedirs(job)
        try:
            await m.answer("⏳ Tayyorlanmoqda...")
            if "audio" in st:
                voice = st["audio"]
            else:
                voice = f"{job}/v.mp3"
                await edge_tts.Communicate(st["text"], VOICE).save(voice)
            vdur = await duration(voice)
            total = await duration(st["video"])
            if mode == "a":
                if a >= total or b <= a:
                    return await m.answer("❌ Vaqt noto'g'ri. Video uzunligi: %d soniya." % total)
                jobs = [(a, min(b, total) - a, 0)]
            elif mode == "b":
                jobs = [(0, min(vdur, total), 0)]
            else:
                n = min(int(total // a) + (1 if total % a else 0), 10)
                jobs = [(i * a, min(a, total - i * a), i * a) for i in range(n)]
            for i, (start, ln, vs) in enumerate(jobs, 1):
                out = f"{job}/out{i}.mp4"
                await clip(st["video"], voice, start, ln, vs, out)
                await m.answer_video(FSInputFile(out), caption=f"✅ {i}/{len(jobs)}")
        except Exception as e:
            await m.answer(f"❌ Xato: {e}")
        finally:
            shutil.rmtree(job, ignore_errors=True)

async def ask_next(m, st):
    if "video" not in st:
        await m.answer("Endi videoni yuboring.")
    elif not has_voice(st):
        await m.answer("Endi ovozni (audio yoki ovozli xabar) yuboring.")
    else:
        await m.answer("Videoni qanday kesay?", reply_markup=KB)

@dp.message(CommandStart())
async def start(m: types.Message):
    S.pop(m.from_user.id, None)
    await m.answer("🎬 Video va ovoz (audio) yuboring. Tartibi farqi yo'q.")

@dp.message(F.video | F.audio | F.voice | F.document)
async def got_media(m: types.Message):
    f, kind = None, None
    if m.video:
        f, kind = m.video, "video"
    elif m.audio:
        f, kind = m.audio, "audio"
    elif m.voice:
        f, kind = m.voice, "audio"
    elif m.document:
        mt = m.document.mime_type or ""
        if mt.startswith("video"):
            f, kind = m.document, "video"
        elif mt.startswith("audio"):
            f, kind = m.document, "audio"
    if not f:
        return await m.answer("Video yoki audio yuboring.")
    if f.file_size and f.file_size > 20 * 1024 * 1024:
        return await m.answer("❌ Fayl 20 MB dan katta.")
    st = S.setdefault(m.from_user.id, {})
    old = st.get(kind)
    if old and os.path.exists(old):
        os.remove(old)
    path = f"{uuid.uuid4().hex}.{'mp4' if kind == 'video' else 'aud'}"
    await bot.download(f, destination=path)
    st[kind] = path
    st.pop("text", None) if kind == "audio" else None
    await m.answer("✅ Video olindi." if kind == "video" else "✅ Ovoz olindi.")
    await ask_next(m, st)

@dp.message(F.text)
async def got_text(m: types.Message):
    st = S.get(m.from_user.id)
    if not st:
        return await m.answer("Avval video va ovoz yuboring.")
    wait = st.get("wait")
    if wait == "a":
        r = re.match(r"\s*([\d:]+)\s*-\s*([\d:]+)\s*$", m.text)
        if not r:
            return await m.answer("Shunday yozing: 00:30-02:15")
        st["wait"] = None
        return await process(m, st, "a", to_sec(r.group(1)), to_sec(r.group(2)))
    if wait == "c":
        if not m.text.strip().isdigit() or int(m.text) < 5:
            return await m.answer("Soniya kiriting (kamida 5), masalan: 60")
        st["wait"] = None
        return await process(m, st, "c", int(m.text))
    if "audio" in st:
        return await m.answer("Ovoz allaqachon bor. Tugmalardan birini tanlang yoki /start bosing.")
    st["text"] = m.text
    await ask_next(m, st)

@dp.callback_query()
async def choose(c: types.CallbackQuery):
    st = S.get(c.from_user.id)
    await c.answer()
    if not st or "video" not in st or not has_voice(st):
        return await c.message.answer("Avval video va ovoz yuboring.")
    if c.data == "a":
        st["wait"] = "a"
        await c.message.answer("Vaqtni yozing: 00:30-02:15")
    elif c.data == "b":
        await process(c.message, st, "b")
    else:
        st["wait"] = "c"
        await c.message.answer("Har bir bo'lak necha soniya bo'lsin? Masalan: 60")

async def main():
    await dp.start_polling(bot)

asyncio.run(main())
