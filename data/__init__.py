import json
from functools import lru_cache

from config import DATA_PATH


@lru_cache(maxsize=1)
def load() -> dict:
    with DATA_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def types() -> list[dict]:
    return load()["types"]


def type_by_id(type_id: str) -> dict | None:
    for t in types():
        if t["id"] == type_id:
            return t
    return None


def routes_of_type(type_id: str) -> list[dict]:
    return [r for r in load()["routes"] if r["type"] == type_id]


def route_by_id(route_id: str) -> dict | None:
    for r in load()["routes"]:
        if r["id"] == route_id:
            return r
    return None
