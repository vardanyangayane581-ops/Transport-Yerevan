from telegram import Update
from telegram.ext import ContextTypes

import storage
from handlers.keyboards import language_picker, main_menu
from i18n import t


async def language_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        t("en", "pick_language"),
        reply_markup=language_picker(),
    )


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _, lang = query.data.split(":", 1)
    if lang not in ("hy", "ru", "en"):
        return
    storage.set_lang(query.message.chat_id, lang)
    await query.edit_message_text(t(lang, "language_saved"))
    await query.message.reply_text(
        t(lang, "welcome"),
        reply_markup=main_menu(lang),
    )
