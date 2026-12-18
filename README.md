# Лабораторная работа № 4

Вариант № 6 «Книги». Telegram-бот ищет книги в [Open Library](https://openlibrary.org/dev/docs/api/search), показывает автора, год первой публикации и ссылку на книгу. Лимит выдачи хранится в SQLite отдельно для каждого пользователя.

## Запуск в PyCharm

1. Открой папку проекта и выбери интерпретатор Python 3.10 или новее.
2. В терминале PyCharm выполни `python -m pip install -r requirements.txt`.
3. Создай бота через [@BotFather](https://t.me/BotFather) командой `/newbot`.
4. В конфигурации запуска `main.py` добавь переменную окружения `TELEGRAM_BOT_TOKEN` с полученным токеном и запусти файл.
5. Открой своего бота в Telegram и отправь `/start`.

## Команды

- `The Hobbit` или `/title The Hobbit` — поиск по названию.
- `/author Tolkien` — поиск по автору.
- `/limit` — посмотреть лимит результатов.
- `/limit 2` — изменить лимит (от 1 до 5, по умолчанию 3).
- `/start` или `/help` — показать подсказку.

[Отчёт](docs/report.pdf) · [Вопросы к защите](docs/defense.md)
