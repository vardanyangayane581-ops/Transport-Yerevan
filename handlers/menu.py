from telegram import Update
from telegram.ext import ContextTypes

import data
import storage
from handlers.keyboards import language_picker, main_menu, routes_page
from i18n import t, localized


MENU_KEY_TO_TYPE = {
    "menu_metro": "metro",
    "menu_bus": "bus",
    "menu_trolleybus": "trolleybus",
    "menu_minibus": "minibus",
}


def _reverse_menu_lookup(text: str) -> str | None:
    """Return a transport-type id if the text matches a menu label in any language."""
    for lang in ("hy", "ru", "en"):
        for key, type_id in MENU_KEY_TO_TYPE.items():
            if text == t(lang, key):
                return type_id
        if text == t(lang, "menu_language"):
            return "__lang__"
    return None


async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    text = (message.text or "").strip()
    chat_id = update.effective_chat.id
    lang = storage.get_lang(chat_id) or "en"

    hit = _reverse_menu_lookup(text)

    if hit == "__lang__":
        await message.reply_text(
            t("en", "pick_language"),
            reply_markup=language_picker(),
        )
        return

    if hit:
        await _show_routes(update, context, hit, 0, lang)
        return

    await message.reply_text(
        t(lang, "not_understood"),
        reply_markup=main_menu(lang),
    )


async def page_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _, type_id, page_str = query.data.split(":", 2)
    try:
        page = int(page_str)
    except ValueError:
        page = 0
    lang = storage.get_lang(query.message.chat_id) or "en"
    await _show_routes(update, context, type_id, page, lang, edit=True)


async def type_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":")
    type_id = parts[1]
    page = int(parts[2]) if len(parts) > 2 else 0
    lang = storage.get_lang(query.message.chat_id) or "en"
    await _show_routes(update, context, type_id, page, lang, edit=True)


async def _show_routes(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    type_id: str,
    page: int,
    lang: str,
    edit: bool = False,
) -> None:
    ttype = data.type_by_id(type_id)
    if ttype is None:
        return
    type_name = localized(ttype["name"], lang)
    header = f"{ttype['icon']} {t(lang, 'choose_route', type=type_name)}"

    kb, page, total = routes_page(type_id, lang, page)
    if total > 1:
        header = f"{header}\n{t(lang, 'page_of', cur=page + 1, total=total)}"

    if not data.routes_of_type(type_id):
        header = t(lang, "no_routes")

    if edit and update.callback_query:
        await update.callback_query.edit_message_text(header, reply_markup=kb)
    else:
        await update.effective_message.reply_text(header, reply_markup=kb)
