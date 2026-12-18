import json
from functools import lru_cache
from typing import Any

from config import I18N_DIR

SUPPORTED = ("hy", "ru", "en")
DEFAULT = "en"


@lru_cache(maxsize=None)
def _load(lang: str) -> dict[str, str]:
    path = I18N_DIR / f"{lang}.json"
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def t(lang: str, key: str, **vars: Any) -> str:
    if lang not in SUPPORTED:
        lang = DEFAULT
    strings = _load(lang)
    value = strings.get(key)
    if value is None and lang != DEFAULT:
        value = _load(DEFAULT).get(key)
    if value is None:
        return key
    if vars:
        try:
            return value.format(**vars)
        except (KeyError, IndexError):
            return value
    return value


def localized(obj: dict[str, str] | None, lang: str) -> str:
    if not obj:
        return ""
    if lang in obj:
        return obj[lang]
    if DEFAULT in obj:
        return obj[DEFAULT]
    return next(iter(obj.values()), "")
