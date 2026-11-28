# YunnaNeuroBot — INNERCODE MONEY

Диагностика денежных убеждений (aiogram 3).

## Что делает
1. `/start` -> старт анкеты
2. 15 утверждений, шкала 0..3 + кнопка «Назад»
3. Персональный разбор: 4 денежных блока, процент проявления каждого
4. PDF-карточка разбора (тёмно-фиолетовая, жёлтые акценты, пирамида)
5. Топ-2 блока + призыв записаться на сессию
6. Напоминание через 24 часа

## Переменные окружения
- `BOT_TOKEN` — токен из @BotFather
- `ADMIN_ID` — Telegram id админа
- `CONTACT_USERNAME` — юзернейм для записи (по умолчанию Yunna_Sultanova)
- `DB_PATH` — путь к sqlite (по умолчанию data.sqlite3)

## Деплой (Railway)
- Build: `pip install -r requirements.txt`
- Start: `python bot.py`
- Restart policy: Always
- Volume: монтировать на `/data` и указать `DB_PATH=/data/data.sqlite3`, иначе база переживает только рестарт контейнера

## Локально
```
pip install -r requirements.txt
export BOT_TOKEN=...
export ADMIN_ID=...
python bot.py
```
