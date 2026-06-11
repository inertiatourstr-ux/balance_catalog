#!/usr/bin/env python3
# Balance — Telegram bot launcher (опционально).
# Нужен ТОЛЬКО если хочешь кастомный /start или приём анкет в Telegram.
# Для простого запуска каталога достаточно настроить Menu Button в @BotFather (см. README).
#
# Запуск:
#   export BOT_TOKEN="123456:ABC..."          # токен от @BotFather
#   export WEBAPP_URL="https://USER.github.io/balance-miniapp/"
#   python3 bot.py
#
# Важно: этому процессу нужно быть всегда включённым (твой Mac для теста,
# либо бесплатный хост: Railway, Render, Fly.io, PythonAnywhere и т.п.).
# GitHub Pages бот крутить НЕ может — Pages отдаёт только статику.

import os, json, time, urllib.request, urllib.parse

TOKEN = os.environ.get("BOT_TOKEN")
WEBAPP_URL = os.environ.get("WEBAPP_URL")
if not TOKEN or not WEBAPP_URL:
    raise SystemExit("Задай переменные окружения BOT_TOKEN и WEBAPP_URL")

API = f"https://api.telegram.org/bot{TOKEN}/"


def call(method, _timeout=60, **params):
    payload = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v)
               for k, v in params.items()}
    data = urllib.parse.urlencode(payload).encode()
    with urllib.request.urlopen(API + method, data=data, timeout=_timeout) as r:
        return json.load(r)


def set_menu_button():
    # Постоянная кнопка-меню у поля ввода, открывает Mini App
    call("setChatMenuButton", menu_button={
        "type": "web_app",
        "text": "Каталог",
        "web_app": {"url": WEBAPP_URL},
    })


def main():
    set_menu_button()
    print("Бот запущен. Menu Button настроен. Жду сообщения…")
    offset = None
    while True:
        try:
            res = call("getUpdates", timeout=30, offset=offset)
        except Exception as ex:
            print("getUpdates error:", ex)
            time.sleep(3)
            continue
        for u in res.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message")
            if not msg or "text" not in msg:
                continue
            chat = msg["chat"]["id"]
            if msg["text"].startswith("/start"):
                call("sendMessage", chat_id=chat,
                     text="Balance — каталог шоу 🎭\n"
                          "Танцы, музыка, акробатика, вечеринки и кастинг артистов.\n"
                          "Нажмите кнопку ниже, чтобы открыть каталог.",
                     reply_markup={"inline_keyboard": [[
                         {"text": "🎭 Открыть каталог",
                          "web_app": {"url": WEBAPP_URL}}
                     ]]})


if __name__ == "__main__":
    main()
