from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup

import data
from i18n import t, localized


def language_picker() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🇦🇲 Հայերեն", callback_data="lang:hy"),
                InlineKeyboardButton("🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton("🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def main_menu(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            [t(lang, "menu_metro"), t(lang, "menu_bus")],
            [t(lang, "menu_trolleybus"), t(lang, "menu_minibus")],
            [t(lang, "menu_language")],
        ],
        resize_keyboard=True,
    )


PAGE_SIZE = 8


def routes_page(
    type_id: str, lang: str, page: int = 0
) -> tuple[InlineKeyboardMarkup, int, int]:
    routes = data.routes_of_type(type_id)
    total_pages = max(1, (len(routes) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    start = page * PAGE_SIZE
    chunk = routes[start : start + PAGE_SIZE]

    rows = []
    for i in range(0, len(chunk), 2):
        row = []
        for r in chunk[i : i + 2]:
            label = f"{r['number']} — {localized(r['from'], lang)} → {localized(r['to'], lang)}"
            if len(label) > 55:
                label = label[:52] + "…"
            row.append(InlineKeyboardButton(label, callback_data=f"route:{r['id']}"))
        rows.append(row)

    nav = []
    if page > 0:
        nav.append(
            InlineKeyboardButton(t(lang, "btn_prev"), callback_data=f"page:{type_id}:{page - 1}")
        )
    if page < total_pages - 1:
        nav.append(
            InlineKeyboardButton(t(lang, "btn_next"), callback_data=f"page:{type_id}:{page + 1}")
        )
    if nav:
        rows.append(nav)

    return InlineKeyboardMarkup(rows), page, total_pages


def route_detail(route_id: str, type_id: str, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(t(lang, "btn_schedule"), callback_data=f"sched:{route_id}")],
            [InlineKeyboardButton(t(lang, "btn_back"), callback_data=f"type:{type_id}:0")],
        ]
    )


def schedule_detail(route_id: str, type_id: str, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(t(lang, "btn_back"), callback_data=f"route:{route_id}")]]
    )
