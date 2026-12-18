from telegram import Update
from telegram.ext import ContextTypes

import storage
from handlers.keyboards import language_picker, main_menu
from i18n import t


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = storage.get_lang(chat_id)
    if lang is None:
        await update.effective_message.reply_text(
            t("en", "pick_language"),
            reply_markup=language_picker(),
        )
        return
    await update.effective_message.reply_text(
        t(lang, "welcome"),
        reply_markup=main_menu(lang),
    )
