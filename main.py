import os
import sqlite3
from contextlib import closing
from pathlib import Path

import httpx
from telegram.ext import Application, CommandHandler, MessageHandler, filters


CATALOG = "https://openlibrary.org"
DATABASE = Path(__file__).with_name("settings.db")
DEFAULT_LIMIT = 3


async def start(update, context):
    await update.message.reply_text(
        "Я ищу книги в каталоге Open Library.\n"
        "Просто пришли название книги или используй команду:\n"
        "/title The Hobbit — поиск по названию\n"
        "/author Tolkien — поиск по автору\n"
        "/limit — текущее количество результатов\n"
        "/limit 2 — показывать до двух книг"
    )


def get_limit(db, user_id):
    row = db.execute(
        "SELECT book_limit FROM settings WHERE user_id = ?", (user_id,)
    ).fetchone()
    return row[0] if row else DEFAULT_LIMIT


async def change_limit(update, context):
    db = context.bot_data["db"]
    user_id = update.effective_user.id
    if not context.args:
        limit = get_limit(db, user_id)
        await update.message.reply_text(f"Сейчас показываю до {limit} книг.")
        return

    try:
        limit = int(" ".join(context.args))
        if not 1 <= limit <= 5:
            raise ValueError
    except ValueError:
        await update.message.reply_text("Укажи число от 1 до 5. Пример: /limit 2")
        return

    with db:
        db.execute(
            "INSERT OR REPLACE INTO settings (user_id, book_limit) VALUES (?, ?)",
            (user_id, limit),
        )
    await update.message.reply_text(f"Настройка сохранена. Новый лимит: {limit}.")


async def find_books(field, query, limit):
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            f"{CATALOG}/search.json",
            params={
                field: query,
                "fields": "key,title,author_name,first_publish_year",
                "limit": limit,
            },
        )
        response.raise_for_status()
        return response.json()["docs"]


async def search(update, context, field, query):
    message = update.message
    if not query:
        example = "/author Tolkien" if field == "author" else "/title The Hobbit"
        await message.reply_text(f"Введи запрос. Пример: {example}")
        return

    limit = get_limit(context.bot_data["db"], update.effective_user.id)
    try:
        books = await find_books(field, query, limit)
    except (httpx.HTTPError, ValueError, KeyError):
        await message.reply_text("Каталог временно недоступен. Попробуй позже.")
        return

    if not books:
        await message.reply_text("Книги не найдены.")
        return

    results = []
    for book in books:
        title = book["title"]
        authors = ", ".join(book.get("author_name", [])) or "Автор неизвестен"
        year = book.get("first_publish_year", "год неизвестен")
        results.append(f"{title[:200]}\n{authors[:200]}, {year}\n{CATALOG}{book['key']}")
    await message.reply_text("\n\n".join(results), disable_web_page_preview=True)


async def search_title(update, context):
    await search(update, context, "title", " ".join(context.args))


async def search_author(update, context):
    await search(update, context, "author", " ".join(context.args))


async def search_text(update, context):
    await search(update, context, "title", update.message.text.strip())


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Укажи TELEGRAM_BOT_TOKEN в настройках запуска.")
        return

    with closing(sqlite3.connect(DATABASE)) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS settings "
            "(user_id INTEGER PRIMARY KEY, book_limit INTEGER NOT NULL)"
        )
        app = Application.builder().token(token).build()
        app.bot_data["db"] = db
        app.add_handler(CommandHandler(["start", "help"], start))
        app.add_handler(CommandHandler("title", search_title))
        app.add_handler(CommandHandler("author", search_author))
        app.add_handler(CommandHandler("limit", change_limit))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_text))
        app.run_polling()


if __name__ == "__main__":
    main()
