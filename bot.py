import asyncio
import json
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)


BOT_TITLE = "Затапай Леру"
TARGET_TAPS = 100
BASE_DIR = Path(__file__).resolve().parent
PHOTO_PATH = BASE_DIR / "assets" / "lera.png"
STATE_PATH = BASE_DIR / "data" / "taps.json"


def load_env_file() -> None:
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return

    with env_path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_state() -> dict[str, int]:
    if not STATE_PATH.exists():
        return {}

    try:
        with STATE_PATH.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}

    return {str(user_id): int(count) for user_id, count in data.items()}


def save_state(state: dict[str, int]) -> None:
    STATE_PATH.parent.mkdir(exist_ok=True)
    with STATE_PATH.open("w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)


tap_state = load_state()


def get_webapp_url() -> str:
    return os.getenv("WEBAPP_URL", "").strip()


def make_start_keyboard(webapp_url: str) -> InlineKeyboardMarkup:
    rows = []

    if webapp_url.startswith("https://"):
        rows.append(
            [
                InlineKeyboardButton(
                    text="Открыть мини-игру",
                    web_app=WebAppInfo(url=webapp_url),
                )
            ]
        )

    rows.append([InlineKeyboardButton(text="Сбросить прогресс", callback_data="reset")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def make_caption(count: int, webapp_url: str) -> str:
    if count >= TARGET_TAPS:
        return (
            f"{BOT_TITLE}\n\n"
            "Лера уже получила цветы: 100 из 100 тапов.\n"
            "Можно начать заново или просто полюбоваться результатом."
        )

    if not webapp_url.startswith("https://"):
        return (
            f"{BOT_TITLE}\n\n"
            "Мини-приложение готово, но для Telegram нужна публичная HTTPS-ссылка.\n"
            "Добавь ее в .env как WEBAPP_URL, затем перезапусти бота."
        )

    return (
        f"{BOT_TITLE}\n\n"
        "Открой мини-игру, тапай по фотографии и дойди до 100.\n"
        f"Текущий прогресс: {count}/{TARGET_TAPS}\n"
        "На финише Лера получит цветы."
    )


async def send_game(message: Message, count: int) -> None:
    webapp_url = get_webapp_url()

    if PHOTO_PATH.exists():
        await message.answer_photo(
            photo=FSInputFile(PHOTO_PATH),
            caption=make_caption(count, webapp_url),
            reply_markup=make_start_keyboard(webapp_url),
        )
        return

    await message.answer(
        make_caption(count, webapp_url),
        reply_markup=make_start_keyboard(webapp_url),
    )


async def start(message: Message) -> None:
    user_id = str(message.from_user.id)
    count = tap_state.get(user_id, 0)
    await send_game(message, count)


async def webapp_result(message: Message) -> None:
    user_id = str(message.from_user.id)

    try:
        payload = json.loads(message.web_app_data.data)
    except json.JSONDecodeError:
        await message.answer("Мини-приложение прислало непонятный результат. Попробуй еще раз.")
        return

    taps = int(payload.get("taps", 0))
    taps = max(0, min(TARGET_TAPS, taps))
    tap_state[user_id] = taps
    save_state(tap_state)

    if taps >= TARGET_TAPS:
        await message.answer(
            "100 тапов набрано. Лера получает цветы!\n\n"
            "Красиво сыграно: цель закрыта, букет доставлен."
        )
    else:
        await message.answer(f"Прогресс сохранен: {taps}/{TARGET_TAPS}. До цветов осталось {TARGET_TAPS - taps}.")


async def reset(callback: CallbackQuery) -> None:
    user_id = str(callback.from_user.id)
    tap_state[user_id] = 0
    save_state(tap_state)

    await callback.answer("Прогресс сброшен.")
    await callback.message.answer("Начали заново. Нажми /start и открой мини-игру.")


async def main() -> None:
    load_env_file()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Добавь токен бота в файл .env.")

    bot = Bot(token=token)
    dispatcher = Dispatcher()
    dispatcher.message.register(start, CommandStart())
    dispatcher.message.register(webapp_result, F.web_app_data)
    dispatcher.callback_query.register(reset, F.data == "reset")

    print(f"{BOT_TITLE} запущен. Открой Telegram и отправь боту /start.")
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
