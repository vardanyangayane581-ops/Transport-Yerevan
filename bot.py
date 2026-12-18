import logging

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

import storage
from config import BOT_TOKEN
from handlers.language import language_callback, language_cmd
from handlers.menu import page_callback, text_router, type_callback
from handlers.routes import route_callback
from handlers.schedule import schedule_callback
from handlers.start import start_cmd


def main() -> None:
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
        level=logging.INFO,
    )

    storage.init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("language", language_cmd))

    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^lang:"))
    app.add_handler(CallbackQueryHandler(type_callback, pattern=r"^type:"))
    app.add_handler(CallbackQueryHandler(page_callback, pattern=r"^page:"))
    app.add_handler(CallbackQueryHandler(route_callback, pattern=r"^route:"))
    app.add_handler(CallbackQueryHandler(schedule_callback, pattern=r"^sched:"))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_router))

    logging.getLogger(__name__).info("Application started")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
