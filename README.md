# Затапай Леру

Telegram-бот открывает мини-приложение с игрой: нужно тапнуть по фотографии 100 раз, чтобы Лера получила цветы.

## Что внутри

- `bot.py` - бот на `aiogram`.
- `miniapp/index.html` - интерфейс Telegram Mini App.
- `assets/lera.png` - фотография для игры.
- `.env` - токен и ссылка на мини-приложение.

## Как запустить

1. Установи библиотеку:

```powershell
cd C:\Users\home\Documents\FIRST
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

2. Размести папку проекта или хотя бы `miniapp/index.html` вместе с `assets/lera.png` на публичном HTTPS-хостинге.

Подойдут GitHub Pages, Netlify, Vercel или любой другой статический хостинг. Telegram Mini App не откроется по пути `C:\...` и не откроется по обычному `http://`.

3. Добавь ссылку в `.env`:

```env
WEBAPP_URL=https://example.com/miniapp/index.html
```

4. Запусти бота:

```powershell
py bot.py
```

5. В Telegram отправь боту `/start` и нажми кнопку `Открыть мини-игру`.

Прогресс, который мини-приложение отправит боту, сохраняется в `data/taps.json`.
