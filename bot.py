import asyncio, os, logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, KeyboardButton, ReplyKeyboardMarkup
from aiogram.filters import Command
from aiogram.types import BotCommand, MenuButtonCommands

from questions import QUESTIONS, BLOCKS, SCALE, SCALE_LABELS, FREE_TEXT_WEIGHT, BLOCK_ADVICE
from report import build_report
from pdf import build_pdf
from storage import Storage

logging.basicConfig(level=logging.INFO)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)

API_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
USERNAME = os.getenv("CONTACT_USERNAME", "Yunna_Sultanova")

def md_escape(text: str) -> str:
    """Экранирует символы, которые Telegram считает Markdown-разметкой."""
    for ch in ("_", "*", "`", "["):
        text = text.replace(ch, "\\" + ch)
    return text


SESSION_LINK = "https://t.me/" + USERNAME
SESSION_TEXT = "Запись на сессию — " + md_escape("@" + USERNAME)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
storage = Storage(os.getenv("DB_PATH", "data.sqlite3"))

user_data = {}
REMINDER_TEXT = (
    "Юнна напоминает: твой разбор уже готов.\n\n"
    "Посмотри его и реши, что делать с главным блоком. "
    "Запись на сессию — https://t.me/" + USERNAME
)


MAIN_MENU = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Начать"), KeyboardButton(text="Задать вопрос")]],
    resize_keyboard=True,
)


async def set_menu():
    await bot.set_my_commands([
        BotCommand(command="start", description="Начать диагностику"),
        BotCommand(command="help", description="Как это работает"),
    ])
    await bot.set_chat_menu_button(
        menu_button=MenuButtonCommands(commands=["start", "help"])
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "Это диагностика денежных убеждений.\n\n"
        "15 коротких утверждений — честные ответы, без правильных. "
        "В конце ты получишь персональный разбор: главный блок, его проявление и что с ним делать.\n\n"
        "Нажми «Начать» — и мы начнём.",
        reply_markup=MAIN_MENU,
    )


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет. Это диагностика денежных убеждений.\n\n"
        "15 коротких утверждений. Нет правильных ответов — есть честные. "
        "В конце ты получишь персональный разбор: главный блок, его проявление и что с ним делать.\n\n"
        "Погружайся в состояние, не торопись.",
        reply_markup=MAIN_MENU,
    )
    await message.answer(
        "Когда будешь готова — нажми «Начать» ниже.",
        reply_markup=InlineKeyboardMarkup().add(
            InlineKeyboardButton(text="Начать диагностику", callback_data="start_anketa")
        ),
    )


@dp.message(F.text == "Начать")
async def menu_start(message: Message):
    data = user_data.get(message.from_user.id) or {}
    data["i"] = 0
    data["answers"] = []
    user_data[message.from_user.id] = data
    await message.answer(
        "Погружаемся в состояние. Отвечай изнутри, а не «как правильно». "
        "Можешь выбрать шкалу, а можешь написать своими словами."
    )
    await ask_question(message.from_user.id)


@dp.message(F.text == "Задать вопрос")
async def menu_ask(message: Message):
    user_data[message.from_user.id] = {"awaiting_question": True}
    await message.answer(
        "Напиши свой вопрос — я передам его Юнне.\n\n"
        "Можно спросить что угодно: про блок, про деньги, про запись на сессию."
    )




@dp.callback_query(F.data == "start_anketa")
async def start_anketa(cb: CallbackQuery):
    await cb.message.edit_text("Погружаемся в состояние. Отвечай изнутри, а не «как правильно». Можешь выбрать шкалу, а можешь написать своими словами.")
    user_data[cb.from_user.id] = {"i": 0, "answers": []}
    await ask_question(cb.from_user.id)


async def ask_question(uid: int):
    data = user_data.get(uid)
    if not data:
        return
    idx = data["i"]
    if idx >= len(QUESTIONS):
        await finish(uid)
        return
    text, chips = QUESTIONS[idx]
    kb = InlineKeyboardMarkup(inline_keyboard=[])

    rows = []
    for label, w in SCALE:
        rows.append(InlineKeyboardButton(text=label, callback_data=f"a:{idx}:{w}"))
        if len(rows) == 2:
            kb.inline_keyboard.append(rows)
            rows = []
    if rows:
        kb.inline_keyboard.append(rows)

    if chips:
        chip_row = [InlineKeyboardButton(text=chip, callback_data=f"a:{idx}:{w}") for chip, w in chips]
        kb.inline_keyboard.append(chip_row)

    kb.inline_keyboard.append([InlineKeyboardButton(text="✍️ Своими словами", callback_data=f"free:{idx}")])
    if idx > 0:
        kb.inline_keyboard.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back")])

    msg = await bot.send_message(uid, f"**{idx+1}. {len(QUESTIONS)}**\n\n{text}", reply_markup=kb)
    data["msg_id"] = msg.message_id


@dp.callback_query(F.data.startswith("a:"))
async def answer(cb: CallbackQuery):
    uid = cb.from_user.id
    data = user_data.get(uid)
    if not data:
        await cb.answer("Сессия истекла, начни заново /start")
        return
    _, idx_s, w_s = cb.data.split(":")
    idx, w = int(idx_s), int(w_s)
    if idx != data["i"]:
        await cb.answer("Уже отвечено")
        return
    data["answers"].append({"i": idx, "w": w, "text": QUESTIONS[idx][0]})
    data["i"] += 1
    await cb.message.edit_reply_markup(reply_markup=None)
    await cb.answer()
    await ask_question(uid)


@dp.callback_query(F.data.startswith("free:"))
async def free_answer(cb: CallbackQuery):
    uid = cb.from_user.id
    data = user_data.get(uid)
    if not data:
        await cb.answer("Сессия истекла, начни заново /start")
        return
    idx = int(cb.data.split(":")[1])
    if idx != data["i"]:
        await cb.answer("Уже отвечено")
        return
    await cb.message.edit_text(
        f"**{idx+1}. {len(QUESTIONS)}**\n\n{QUESTIONS[idx][0]}\n\nНапиши ответ своими словами — одним сообщением.",
        reply_markup=None,
    )
    data["awaiting_free"] = True
    await cb.answer()


@dp.message(F.text)
async def catch_free_text(message: Message):
    _d = user_data.get(message.from_user.id)
    if _d and _d.get("awaiting_question"):
        # это вопрос для Юнны, а не ответ по анкете
        user_data.pop(message.from_user.id, None)
        name = message.from_user.full_name or "без имени"
        username = message.from_user.username or ""
        who = f"{name}" + (f" (@{username})" if username else "")
        try:
            await bot.send_message(
                ADMIN_ID,
                f"Вопрос от {who}\n\n{message.text}",
            )
            await message.answer("Вопрос отправлен. Юнна ответит тебе в Telegram.")
        except Exception as e:
            logging.warning("forward error: %s", e)
            await message.answer("Не получилось отправить вопрос. Напиши, пожалуйста, Юнне напрямую.")
        return
    data = user_data.get(message.from_user.id)
    if not data or not data.get("awaiting_free"):
        return
    idx = data["i"]
    data["answers"].append({"i": idx, "w": FREE_TEXT_WEIGHT, "text": message.text})
    data["i"] += 1
    data["awaiting_free"] = False
    await message.answer("Принято. Дальше.")
    await ask_question(message.from_user.id)


@dp.callback_query(F.data == "back")
async def back(cb: CallbackQuery):
    uid = cb.from_user.id
    data = user_data.get(uid)
    if not data or not data["answers"]:
        await cb.answer("Это первый вопрос")
        return
    data["answers"].pop()
    data["i"] -= 1
    await cb.message.edit_reply_markup(reply_markup=None)
    await cb.answer()
    await ask_question(uid)


async def finish(uid: int):
    data = user_data.get(uid)
    if not data:
        return
    answers = data["answers"]
    if len(answers) < len(QUESTIONS):
        await bot.send_message(uid, "Что-то пошло не так, начни заново /start")
        user_data.pop(uid, None)
        return
    text, detail, top = build_report(answers)
    username = ""
    try:
        chat = await bot.get_chat(uid)
        username = chat.username or ""
    except Exception:
        pass
    storage.save_answers(uid, username, answers)
    storage.save_report(uid, text, top)

    pdf_buf = build_pdf("ТВОЙ РАЗБОР", detail, top, BLOCK_ADVICE, username)

    session_md = "[" + md_escape("@" + USERNAME) + "](" + SESSION_LINK + ")"
    lines = ["*Готово. Твой разбор:*", "", text, "", "Сессия: " + session_md]
    for i, (name, pct, _v) in enumerate(detail, 1):
        lines.append(f"{i}. {name} — {pct}%")
    await bot.send_message(uid, "\n".join(lines), parse_mode="Markdown")

    await bot.send_document(
        uid,
        FSInputFile(pdf_buf, filename="tvoy-razbor.pdf", mime_type="application/pdf"),
        caption="Персональная карточка разбора. Сохрани и вернись, когда будешь готова работать с главным блоком.",
    )
    await bot.send_message(
        uid,
        f"Главный блок — *{top[0]}*.\n\n"
        f"Если хочешь разобрать его напрямую, через погружение в состояние — записывайся: {session_md}",
        parse_mode="Markdown",
    )
    user_data.pop(uid, None)


async def reminder_loop():
    while True:
        try:
            for row in storage.due_for_reminder(24):
                await bot.send_message(row["uid"], REMINDER_TEXT)
                storage.mark_reminded(row["uid"])
        except Exception as e:
            logging.warning("reminder error: %s", e)
        await asyncio.sleep(3600)


async def main():
    await set_menu()
    await bot.delete_webhook(drop_pending_updates=True)
    asyncio.create_task(reminder_loop())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
