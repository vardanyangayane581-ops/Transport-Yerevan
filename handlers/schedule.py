from telegram import Update
from telegram.ext import ContextTypes

import data
import storage
from handlers.keyboards import schedule_detail
from i18n import t, localized


async def schedule_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _, route_id = query.data.split(":", 1)
    lang = storage.get_lang(query.message.chat_id) or "en"

    route = data.route_by_id(route_id)
    if route is None:
        await query.edit_message_text(t(lang, "unknown_route"))
        return

    sched = route.get("schedule") or {}
    interval = sched.get("interval_min") or {}

    lines = [t(lang, "schedule_title", number=route["number"])]
    if sched.get("first"):
        lines.append(t(lang, "schedule_first", time=sched["first"]))
    if sched.get("last"):
        lines.append(t(lang, "schedule_last", time=sched["last"]))
    if "peak" in interval:
        lines.append(t(lang, "schedule_interval_peak", m=interval["peak"]))
    if "off_peak" in interval:
        lines.append(t(lang, "schedule_interval_off", m=interval["off_peak"]))

    notes = sched.get("notes")
    if notes:
        note_text = localized(notes, lang)
        if note_text:
            lines.append("")
            lines.append(t(lang, "schedule_notes", text=note_text))

    await query.edit_message_text(
        "\n".join(lines),
        reply_markup=schedule_detail(route_id, route["type"], lang),
    )
