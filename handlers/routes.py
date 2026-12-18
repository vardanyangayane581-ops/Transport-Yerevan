from telegram import Update
from telegram.ext import ContextTypes

import data
import storage
from handlers.keyboards import route_detail
from i18n import t, localized


async def route_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _, route_id = query.data.split(":", 1)
    lang = storage.get_lang(query.message.chat_id) or "en"

    route = data.route_by_id(route_id)
    if route is None:
        await query.edit_message_text(t(lang, "unknown_route"))
        return

    ttype = data.type_by_id(route["type"])
    icon = ttype["icon"] if ttype else ""
    route_name = localized(route["name"], lang)

    lines = [
        t(lang, "route_header", icon=icon, number=route["number"], name=route_name),
        t(lang, "route_from_to", frm=localized(route["from"], lang), to=localized(route["to"], lang)),
        "",
        t(lang, "route_stops_title"),
    ]
    for stop in route.get("stops", []):
        lines.append(f"• {localized(stop, lang)}")

    await query.edit_message_text(
        "\n".join(lines),
        reply_markup=route_detail(route_id, route["type"], lang),
    )
