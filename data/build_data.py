"""Compiles the full curated transport.json dataset.

The bus and minibus route lists are drawn from:
- en.wikipedia.org/wiki/Yerevan_Public_Transportation (English endpoints)
- wikiroutes.info/erevan/catalog (route catalog, Russian titles)
- data.opendata.am route-network-of-yerevan-city

Armenian/Russian endpoint names are standard transliterations/translations of
the English Wikipedia names for Yerevan districts and landmarks.

Schedules are reasonable defaults — no public GTFS/API exists for Yerevan.

Run:
    python data/build_data.py
"""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "transport.json"

# -------- shared place catalog ----------------------------------------------
# key: canonical english slug -> (hy, ru, en)
P: dict[str, tuple[str, str, str]] = {
    # metro / trolleybus endpoints we already had
    "barekamutyun":        ("Բարեկամություն", "Барекамутюн", "Barekamutyun"),
    "marshal_baghramyan":  ("Մարշալ Բաղրամյան", "Маршал Баграмян", "Marshal Baghramyan"),
    "yeritasardakan":      ("Երիտասարդական", "Еритасардакан", "Yeritasardakan"),
    "republic_square":     ("Հանրապետության հրապարակ", "Площадь Республики", "Republic Square"),
    "zoravar_andranik":    ("Զորավար Անդրանիկ", "Зоравар Андраник", "Zoravar Andranik"),
    "sasuntsi_david":      ("Սասունցի Դավիթ", "Сасунци Давид", "Sasuntsi David"),
    "gortsaranayin":       ("Գործարանային", "Горцаранаин", "Gortsaranayin"),
    "shengavit":           ("Շենգավիթ", "Шенгавит", "Shengavit"),
    "garegin_nzhdeh":      ("Գարեգին Նժդեհի հրապարակ", "Площадь Гарегина Нждеги", "Garegin Nzhdeh Sq."),
    "charbakh":            ("Չարբախ", "Чарбах", "Charbakh"),
    # city districts
    "davtashen_4":         ("Դավթաշեն 4-րդ թաղ.", "Давташен 4-й м-н", "Davtashen 4th"),
    "davtashen_1":         ("Դավթաշեն 1-ին թաղ.", "Давташен 1-й м-н", "Davtashen 1st"),
    "nor_nork_1":          ("Նոր Նորք 1", "Нор Норк 1", "Nor Nork 1"),
    "nor_nork_2":          ("Նոր Նորք 2", "Нор Норк 2", "Nor Nork 2"),
    "nor_nork_3":          ("Նոր Նորք 3", "Нор Норк 3", "Nor Nork 3"),
    "nor_nork_4":          ("Նոր Նորք 4", "Нор Норк 4", "Nor Nork 4"),
    "nor_nork_5":          ("Նոր Նորք 5", "Нор Норк 5", "Nor Nork 5"),
    "nor_nork_6":          ("Նոր Նորք 6", "Нор Норк 6", "Nor Nork 6"),
    "nor_nork_7":          ("Նոր Նորք 7", "Нор Норк 7", "Nor Nork 7"),
    "nor_nork_8":          ("Նոր Նորք 8", "Нор Норк 8", "Nor Nork 8"),
    "nor_nork_9":          ("Նոր Նորք 9", "Нор Норк 9", "Nor Nork 9"),
    "erebuni":             ("Էրեբունի թաղ.", "Эребуни", "Erebuni district"),
    "erebuni_museum":      ("Էրեբունի թանգարան", "Музей Эребуни", "Erebuni Museum"),
    "erebuni_airport":     ("Էրեբունի օդանավակայան", "Аэропорт Эребуни", "Erebuni Airport"),
    "zvartnots":           ("Զվարթնոց օդանավակայան", "Аэропорт Звартноц", "Zvartnots Airport"),
    "ajapnyak":            ("Աջափնյակ", "Аджапняк", "Ajapnyak"),
    "ajapnyak_15":         ("Աջափնյակ 15", "Аджапняк 15", "Ajapnyak 15"),
    "zeytun":              ("Զեյթուն", "Зейтун", "Zeytun"),
    "avan":                ("Ավան", "Аван", "Avan"),
    "avan_arinj":          ("Ավան-Առինջ", "Аван-Аринч", "Avan-Arinj"),
    "arinj":               ("Առինջ", "Аринч", "Arinj"),
    "nerkin_charbakh":     ("Ներքին Չարբախ", "Нижний Чарбах", "Nerkin Charbakh"),
    "verin_charbakh":      ("Վերին Չարբախ", "Верхний Чарбах", "Verin Charbakh"),
    "vardashen":           ("Վարդաշեն", "Вардашен", "Vardashen"),
    "silikyan":            ("Սիլիկյան", "Силикян", "Silikyan"),
    "nubarashen":          ("Նուբարաշեն", "Нубарашен", "Nubarashen"),
    "sari_tagh":           ("Սարի թաղ", "Сари Тах", "Sari Tagh"),
    "kanaker_tets":        ("Քանաքեռ ՋԷԿ", "Канакер ТЭЦ", "Kanaker TETs"),
    "mika_stadium":        ("«Միկա» մարզադաշտ", "Стадион «Мика»", "Mika Stadium"),
    "nor_kharberd":        ("Նոր Խարբերդ", "Нор Харберд", "Nor Kharberd"),
    "southwest":           ("Հարավ-արևմտյան թաղ.", "Юго-Западный м-н", "South-West district"),
    "nazarbekyan":         ("Նազարբեկյան թաղ.", "м-н Назарбекян", "Nazarbekyan district"),
    "zavaryan_str":        ("Զավարյան փող.", "ул. Заваряна", "Zavaryan Str."),
    "jrvezh":              ("Ջրվեժ", "Джрвеж", "Jrvezh"),
    "northern_bus":        ("Հյուսիսային ավտոկայան", "Северный автовокзал", "Northern bus station"),
    "central_bus":         ("Կենտրոնական ավտոկայան", "Центральный автовокзал", "Central bus station"),
    "kilikia_bus":         ("Կիլիկիա ավտոկայան", "Автовокзал «Киликия»", "Kilikia bus station"),
    "railway_st":          ("Երևանի երկաթուղային կայարան", "Ереванский ж/д вокзал", "Yerevan railway station"),
    "mayor_office":        ("Քաղաքապետարան", "Мэрия", "Yerevan Municipality"),
    "clock_factory":       ("Ժամացույցի գործարան", "Часовой завод", "Clock Factory"),
    "electron_factory":    ("«Էլեկտրոն» գործարան", "завод «Электрон»", "Electron Factory"),
    "prosthesis_center":   ("Պրոթեզաշինական կենտրոն", "Протезный центр", "Prosthesis Centre"),
    "mikayelyan":          ("Միքայելյան հիվանդանոց", "Больница Микаеляна", "Mikayelyan Hospital"),
    "astghik_med":         ("«Աստղիկ» բժշկ. կենտրոն", "мед. центр «Астхик»", "Astghik Medical Center"),
    "pantheon":            ("Քաղաքի պանթեոն", "Городской пантеон", "City Pantheon"),
    "salt_mine":           ("Աղի հանքավայր", "Соляной рудник", "Salt Mine"),
    "proshyan":            ("Պռոշյան", "Прошян", "Proshyan"),
    "parakar":             ("Պարաքար", "Паракар", "Parakar"),
    "kasagh":              ("Քասաղ", "Касах", "Kasagh"),
    "marmarashen":         ("Մարմարաշեն", "Мармарашен", "Marmarashen"),
    "getargel":            ("Գետարգել", "Гетаргел", "Getargel"),
    "ptkhni":              ("Պտղնի", "Птхни", "Ptghni"),
    "chaush_sq":           ("Չաուշ հրապարակ", "Площадь Чауш", "Chaush Square"),
    "gazprom":             ("«Գազպրոմ Արմենիա»", "«Газпром Армения»", "Gazprom Armenia"),
    "noragyugh":           ("Նորագյուղ", "Норагюх", "Noragyugh"),
    "malkhasyants":        ("Մալխասյանց փող.", "ул. Малхасянц", "Malkhasyants Str."),
    "lukashin":            ("Լուկաշին փող.", "ул. Лукашина", "Lukashin Str."),
    "huysi_avan":          ("Հույսի Ավան", "Уйси Аван", "Huysi Avan"),
    "araks_stadium":       ("«Արաքս» մարզադաշտ", "Стадион «Аракс»", "Araks Stadium"),
    "energetikneri":       ("Էներգետիկների Բնավան", "Посёлок Энергетиков", "Energetikneri Banavan"),
    "spandaryan_st":       ("Սպանդարյան կայարան", "ст. Спандарян", "Spandaryan Station"),
    "aeratsia":            ("Աերացիա", "Аэрация", "Aeratsia"),
    "grand_candy":         ("«Գրանդ Քենդի» գործարան", "фабрика «Гранд Кэнди»", "Grand Candy Factory"),
    "champagne_f":         ("Շամպայն գինիների գործարան", "Завод шампанских вин", "Champagne Factory"),
    "bagrevand_str":       ("Բագրևանդ փող.", "ул. Багреванд", "Bagrevand Str."),
    "haghtanak":           ("Հաղթանակ թաղ.", "м-н Ахтанак", "Haghtanak district"),
    "marash":              ("Մառաշ", "Мараш", "Marash"),
    "yerablur":            ("Եռաբլուր", "Ераблур", "Yerablur"),
    "mushakan":            ("Մուշական", "Мушакан", "Mushakan"),
    "tashir_center":       ("«Թաշիր» առևտրի կենտրոն", "ТЦ «Ташир»", "Tashir Trade Centre"),
    "shrjantsik_tunnel":   ("Շրջանցիկ թունելի թաղ.", "Район объездного тоннеля", "Shrjantsik Tunnel"),
    "nork":                ("Նորք", "Норк", "Nork"),
    "tv_center":           ("Հեռուստակենտրոն", "Телецентр", "TV Centre"),
    "norashen":            ("Նորաշեն", "Норашен", "Norashen district"),
    "nerkin_shengavit":    ("Ներքին Շենգավիթ", "Нижний Шенгавит", "Nerkin Shengavit"),
    "jrashen":             ("Ջրաշեն", "Джрашен", "Jrashen"),
    "zonal_kayan":         ("Զոնալ Կայան", "Зональная станция", "Zonal Station"),
    "sevan_city":          ("Սևան", "Севан", "Sevan"),
    "gyumri":              ("Գյումրի", "Гюмри", "Gyumri"),
    "dilijan":             ("Դիլիջան", "Дилижан", "Dilijan"),
    "ashtarak":            ("Աշտարակ", "Аштарак", "Ashtarak"),
    "spitak":              ("Սպիտակ", "Спитак", "Spitak"),
    "abovyan":             ("Աբովյան", "Абовян", "Abovyan"),
    "vagharshapat":        ("Վաղարշապատ", "Вагаршапат", "Vagharshapat"),
    "armavir":             ("Արմավիր", "Армавир", "Armavir"),
    "mashtots_ave":        ("Մաշտոց պողոտա", "проспект Маштоца", "Mashtots Ave."),
    "komitas_ave":         ("Կոմիտաս պողոտա", "проспект Комитаса", "Komitas Ave."),
    "halabyan":            ("Հալաբյան", "Алабян", "Halabyan"),
    "khanjyan":            ("Խանջյան", "Ханджян", "Khanjyan"),
    "teryan":              ("Տերյան", "Терян", "Teryan"),
    "sayat_nova":          ("Սայաթ-Նովա", "Саят-Нова", "Sayat-Nova"),
    "mashtots_metro":      ("Մաշտոց պ. (Բարեկամության մետրո)", "пр. Маштоца (метро Барекамутюн)", "Mashtots Ave. (Barekamutyun metro)"),
    "arshakunyats":        ("Արշակունյաց պ.", "пр. Аршакуняц", "Arshakunyats Ave."),
    "khorenatsi":          ("Խորենացի", "Хоренаци", "Khorenatsi"),
    "kievyan":             ("Կիևյան", "Киевян", "Kievyan"),
    "gai_ave":             ("Գայի պողոտա", "пр. Гая", "Gai Ave."),
    "azatutyan_sq":        ("Ազատության հրապ.", "пл. Азатутян", "Azatutyan Sq."),
    "nubarashen_hwy":      ("Նուբարաշեն խճուղի", "Нубарашенское шоссе", "Nubarashen Hwy."),
    "sevan_str":           ("Սևան", "Севан (ост.)", "Sevan stop"),
    "komitas":             ("Կոմիտաս", "Комитас", "Komitas"),
    "mashtots":            ("Մաշտոց", "Маштоц", "Mashtots"),
    "tigran_mets":         ("Տիգրան Մեծ", "Тигран Мец", "Tigran Mets"),
    "bangladesh":          ("Բանգլադեշ", "Бангладеш", "Bangladesh"),
    "h_nazaryan":          ("Հ. Նազարյան", "Г. Назарян", "H. Nazaryan"),
    "arabkir":             ("Արաբկիր", "Арабкир", "Arabkir"),
    "arabkir_48":          ("Արաբկիր 48", "Арабкир 48", "Arabkir 48"),
    "malatia":             ("Մալաթիա-Սեբաստիա", "Малатия-Себастия", "Malatia-Sebastia"),
    "sasuntsi_david_st":   ("Սասունցի Դավիթ կայարան", "Вокзал Сасунци Давид", "Sasuntsi David station"),
    "mashtots_ave_stop":   ("Մաշտոց պ. կանգառ", "ост. пр. Маштоца", "Mashtots Ave. stop"),
    "yerablur_stop":       ("Եռաբլուր", "Ераблур", "Yerablur"),
}


def L(key: str) -> dict[str, str]:
    """Localized dict from the catalog."""
    if key not in P:
        raise KeyError(f"unknown place '{key}'")
    hy, ru, en = P[key]
    return {"hy": hy, "ru": ru, "en": en}


# -------- types -------------------------------------------------------------
TYPES = [
    {"id": "metro",      "icon": "🚇", "name": {"hy": "Մետրո",       "ru": "Метро",      "en": "Metro"}},
    {"id": "bus",        "icon": "🚌", "name": {"hy": "Ավտոբուս",   "ru": "Автобус",    "en": "Bus"}},
    {"id": "trolleybus", "icon": "🚎", "name": {"hy": "Տրոլեյբուս", "ru": "Троллейбус", "en": "Trolleybus"}},
    {"id": "minibus",    "icon": "🚐", "name": {"hy": "Երթուղային", "ru": "Маршрутка",  "en": "Minibus"}},
]


# -------- metro & trolleybus (kept verbose) ---------------------------------
METRO = [
    {
        "id": "metro-m1",
        "type": "metro",
        "number": "M1",
        "name": {"hy": "Կարեն Դեմիրճյանի անվ. մետրոպոլիտեն",
                 "ru": "Метрополитен им. Карена Демирчяна",
                 "en": "Karen Demirchyan Metro"},
        "from": L("barekamutyun"),
        "to":   L("garegin_nzhdeh"),
        "stops": [L(k) for k in [
            "barekamutyun", "marshal_baghramyan", "yeritasardakan",
            "republic_square", "zoravar_andranik", "sasuntsi_david",
            "gortsaranayin", "shengavit", "garegin_nzhdeh",
        ]],
        "schedule": {"first": "06:30", "last": "23:00",
                     "interval_min": {"peak": 5, "off_peak": 10},
                     "notes": {
                         "hy": "10 կայարան՝ ներառյալ Չարբախի ճյուղը։ Սակագին՝ 150 դրամ։",
                         "ru": "10 станций, включая ответвление на Чарбах. Тариф: 150 драм.",
                         "en": "10 stations in total, including the Charbakh branch. Fare: 150 AMD."}},
    },
    {
        "id": "metro-charbakh",
        "type": "metro",
        "number": "M1-Չ",
        "name": {"hy": "Չարբախի ճյուղ", "ru": "Ответвление на Чарбах", "en": "Charbakh branch"},
        "from": L("shengavit"),
        "to":   L("charbakh"),
        "stops": [L("shengavit"), L("charbakh")],
        "schedule": {"first": "06:30", "last": "23:00",
                     "interval_min": {"peak": 20, "off_peak": 30},
                     "notes": {
                         "hy": "Ավելի հազվադեպ, քան հիմնական գիծը։ Շենգավիթում փոխադրում։",
                         "ru": "Ходит реже основной линии. Пересадка на Шенгавите.",
                         "en": "Runs less often than the main line. Transfer at Shengavit."}},
    },
]

TROLLEY = [
    ("Տ1", "trolley-t1", "h_nazaryan", "bangladesh",
     "Հ. Նազարյան – Բանգլադեշ", "Г. Назарян – Бангладеш", "H. Nazaryan – Bangladesh",
     ["h_nazaryan", "sevan_str", "komitas", "marshal_baghramyan", "mashtots", "tigran_mets", "bangladesh"]),
    ("Տ2", "trolley-t2", "arabkir", "republic_square",
     "Արաբկիր – Հանրապետության հրապ.", "Арабкир – Площадь Республики", "Arabkir – Republic Sq.",
     ["arabkir", "kievyan", "barekamutyun", "republic_square"]),
    ("Տ3", "trolley-t3", "nor_nork_9", "republic_square",
     "Նոր Նորք 9 – Հանրապետության հրապ.", "Нор Норк 9 – Площадь Республики", "Nor Nork 9 – Republic Sq.",
     ["nor_nork_9", "gai_ave", "azatutyan_sq", "teryan", "republic_square"]),
    ("Տ4", "trolley-t4", "malatia", "republic_square",
     "Մալաթիա – Հանրապետության հրապ.", "Малатия – Площадь Республики", "Malatia – Republic Sq.",
     ["malatia", "shengavit", "sasuntsi_david_st", "khorenatsi", "republic_square"]),
    ("Տ5", "trolley-t5", "erebuni", "yeritasardakan",
     "Էրեբունի – Երիտասարդական", "Эребуни – Еритасардакан", "Erebuni – Yeritasardakan",
     ["erebuni", "nubarashen_hwy", "republic_square", "yeritasardakan"]),
]


def _trolley_entry(num, rid, frm, to, hy_n, ru_n, en_n, stops):
    return {
        "id": rid, "type": "trolleybus", "number": num,
        "name": {"hy": hy_n, "ru": ru_n, "en": en_n},
        "from": L(frm), "to": L(to),
        "stops": [L(s) for s in stops],
        "schedule": {"first": "07:00", "last": "21:30",
                     "interval_min": {"peak": 15, "off_peak": 25}},
    }


# -------- buses -------------------------------------------------------------
# (route_number, from_key, to_key, intermediate_stop_keys...)
# Endpoints from en.wikipedia.org/wiki/Yerevan_Public_Transportation
# (based on yerevan.am data, retrieved March 2025).
BUSES: list[tuple] = [
    ("1",  "chaush_sq",          "gazprom",            "mashtots", "republic_square"),
    ("2",  "erebuni_airport",    "southwest",          "erebuni", "shengavit"),
    ("3",  "southwest",          "nor_nork_9",         "shengavit", "republic_square", "gai_ave"),
    ("4",  "jrvezh",             "verin_charbakh",     "avan", "republic_square", "shengavit"),
    ("5",  "jrvezh",             "central_bus",        "avan", "republic_square", "shengavit"),
    ("6",  "nor_kharberd",       "mika_stadium",       "shengavit", "republic_square"),
    ("7",  "nazarbekyan",        "zavaryan_str",       "komitas", "republic_square"),
    ("8",  "davtashen_4",        "nor_nork_9",         "halabyan", "komitas", "teryan", "gai_ave"),
    ("10", "nubarashen",         "kanaker_tets",       "erebuni", "republic_square", "arabkir"),
    ("11", "kanaker_tets",       "mika_stadium",       "arabkir", "teryan", "republic_square", "shengavit"),
    ("12", "aeratsia",           "davtashen_4",        "komitas", "halabyan"),
    ("13", "gazprom",            "sari_tagh",          "republic_square"),
    ("14", "zeytun",             "nerkin_charbakh",    "komitas", "republic_square", "shengavit"),
    ("15", "nor_nork_4",         "aeratsia",           "gai_ave", "republic_square", "komitas"),
    ("16", "gortsaranayin",      "salt_mine",          "shengavit"),
    ("17", "avan",               "davtashen_4",        "zeytun", "komitas", "halabyan"),
    ("18", "silikyan",           "vardashen",          "halabyan", "komitas", "barekamutyun", "mashtots"),
    ("20", "nor_nork_7",         "mayor_office",       "gai_ave", "republic_square"),
    ("22", "nor_nork_9",         "erebuni",            "gai_ave", "republic_square", "erebuni"),
    ("23", "energetikneri",      "nor_nork_6",         "republic_square", "gai_ave"),
    ("25", "zeytun",             "proshyan",           "komitas", "halabyan"),
    ("27", "norashen",           "tv_center",          "republic_square"),
    ("28", "nor_nork_8",         "huysi_avan",         "gai_ave"),
    ("29", "avan",               "nerkin_shengavit",   "zeytun", "republic_square", "shengavit"),
    ("30", "southwest",          "champagne_f",        "shengavit", "republic_square"),
    ("31", "davtashen_4",        "jrvezh",             "halabyan", "republic_square", "avan"),
    ("32", "nazarbekyan",        "zeytun",             "komitas"),
    ("33", "davtashen_4",        "nor_kharberd",       "halabyan", "republic_square", "shengavit"),
    ("34", "nerkin_shengavit",   "davtashen_4",        "shengavit", "republic_square", "mashtots", "halabyan"),
    ("35", "nor_nork_5",         "southwest",          "gai_ave", "republic_square", "shengavit"),
    ("36", "southwest",          "nor_nork_9",         "shengavit", "republic_square", "gai_ave"),
    ("37", "electron_factory",   "erebuni",            "republic_square"),
    ("38", "prosthesis_center",  "jrashen",            "shengavit"),
    ("39", "norashen",           "erebuni",            "republic_square"),
    ("40", "southwest",          "zeytun",             "shengavit", "republic_square", "komitas"),
    ("41", "avan",               "erebuni",            "zeytun", "republic_square"),
    ("42", "nor_nork_8",         "araks_stadium",      "gai_ave", "republic_square"),
    ("43", "aeratsia",           "mikayelyan",         "komitas", "republic_square"),
    ("44", "southwest",          "nor_nork_3",         "shengavit", "republic_square", "gai_ave"),
    ("45", "marash",             "davtashen_4",        "republic_square", "halabyan"),
    ("46", "getargel",           "erebuni",            "republic_square"),
    ("47", "arinj",              "yerablur_stop",      "avan", "komitas"),
    ("48", "erebuni",            "nubarashen",         "republic_square"),
    ("49", "electron_factory",   "shrjantsik_tunnel",  "republic_square"),
    ("50", "clock_factory",      "erebuni",            "shengavit"),
    ("51", "davtashen_1",        "zonal_kayan",        "halabyan", "komitas"),
    ("52", "southwest",          "bagrevand_str",      "shengavit"),
    ("53", "nor_nork_9",         "haghtanak",          "gai_ave", "nork"),
    ("54", "avan_arinj",         "charbakh",           "avan", "republic_square", "shengavit"),
    ("55", "nor_nork_2",         "nor_kharberd",       "gai_ave", "republic_square", "shengavit"),
    ("56", "mushakan",           "southwest",          "shengavit"),
    ("57", "ajapnyak_15",        "tashir_center",      "halabyan", "republic_square"),
    ("58", "erebuni",            "avan_arinj",         "republic_square", "avan"),
    ("59", "kasagh",             "parakar",            "mashtots", "shengavit"),
    ("60", "nor_nork_9",         "northern_bus",       "gai_ave", "republic_square"),
    ("61", "erebuni",            "central_bus",        "republic_square", "shengavit"),
    ("65", "avan",               "nazarbekyan",        "zeytun", "komitas"),
    ("66", "garegin_nzhdeh",     "marmarashen",        "shengavit"),
    ("67", "nazarbekyan",        "erebuni",            "komitas", "republic_square"),
    ("74", "davtashen_4",        "erebuni_museum",     "halabyan", "republic_square", "erebuni"),
    ("77", "haghtanak",          "nork",               "republic_square"),
    ("97", "nubarashen",         "nor_nork_1",         "erebuni", "republic_square", "gai_ave"),
    ("99", "southwest",          "prosthesis_center",  "shengavit"),
    ("100", "zvartnots",         "barekamutyun",       "arshakunyats", "shengavit", "republic_square", "mashtots_metro"),
    ("201", "zvartnots",         "yeritasardakan",     "arshakunyats", "mashtots_ave", "yeritasardakan"),
]

BUS_SCHEDULES = {
    # special airport entries
    "100": {"first": "07:00", "last": "21:00",
            "interval_min": {"peak": 30, "off_peak": 45},
            "notes": {
                "hy": "Օդանավակայանի էժան երթուղի։ Ուղեվարձ՝ 300 դրամ։",
                "ru": "Самый дешёвый маршрут в аэропорт. Стоимость: 300 драм.",
                "en": "Cheapest airport route. Fare: 300 AMD."}},
    "201": {"first": "00:00", "last": "23:59",
            "interval_min": {"peak": 30, "off_peak": 60},
            "notes": {
                "hy": "24/7 երթուղի օդանավակայան։",
                "ru": "Круглосуточный маршрут в аэропорт.",
                "en": "24/7 service to the airport."}},
}


def _bus_entry(num, frm, to, *inter):
    stops = [L(frm)] + [L(s) for s in inter] + [L(to)]
    sched = BUS_SCHEDULES.get(num) or {
        "first": "06:30", "last": "22:30",
        "interval_min": {"peak": 10, "off_peak": 20},
    }
    return {
        "id": f"bus-{num}",
        "type": "bus",
        "number": num,
        "name": {
            "hy": f"{P[frm][0]} – {P[to][0]}",
            "ru": f"{P[frm][1]} – {P[to][1]}",
            "en": f"{P[frm][2]} – {P[to][2]}",
        },
        "from": L(frm),
        "to":   L(to),
        "stops": stops,
        "schedule": sched,
    }


# -------- minibuses ---------------------------------------------------------
# City minibuses (Wikipedia) + three popular intercity routes.
MINIBUSES: list[tuple] = [
    ("21", "sari_tagh",        "zoravar_andranik",   "republic_square"),
    ("22", "spandaryan_st",    "southwest",          "republic_square"),
    ("24", "noragyugh",        "malkhasyants",       "republic_square"),
    ("26", "lukashin",         "nor_nork_1",         "republic_square", "gai_ave"),
    ("36", "halabyan",         "komitas",            "barekamutyun"),
    ("42", "southwest",        "grand_candy",        "shengavit", "republic_square"),
    ("48", "zavaryan_str",     "sari_tagh",          "republic_square"),
    ("62", "kanaker_tets",     "mayor_office",       "arabkir", "republic_square"),
    ("64", "nor_nork_8",       "railway_st",         "gai_ave", "republic_square", "shengavit"),
    ("67", "nerkin_charbakh",  "astghik_med",        "shengavit", "republic_square"),
    ("75", "energetikneri",    "pantheon",           "republic_square"),
    # intercity
    ("259-Gyumri",   "kilikia_bus",    "gyumri",   "ashtarak", "spitak"),
    ("266-Dilijan",  "northern_bus",   "dilijan",  "sevan_city"),
    ("Sevan",        "northern_bus",   "sevan_city", "abovyan"),
]

MINIBUS_SCHEDULES = {
    # intercity
    "259-Gyumri": {"first": "08:00", "last": "18:00",
                   "interval_min": {"peak": 60, "off_peak": 120},
                   "notes": {"hy": "Միջքաղաքային։ Ուղեվարձ՝ ~2500 դրամ, ~2 ժամ։",
                             "ru": "Междугородний. ~2500 драм, ~2 ч.",
                             "en": "Intercity. ~2500 AMD, ~2h."}},
    "266-Dilijan": {"first": "09:00", "last": "18:00",
                    "interval_min": {"peak": 60, "off_peak": 120},
                    "notes": {"hy": "Միջքաղաքային։ Ուղեվարձ՝ ~1500 դրամ։",
                              "ru": "Междугородний. ~1500 драм.",
                              "en": "Intercity. ~1500 AMD."}},
    "Sevan":       {"first": "08:00", "last": "19:00",
                    "interval_min": {"peak": 30, "off_peak": 60},
                    "notes": {"hy": "Միջքաղաքային, ուղեվարձ՝ ~1500 դրամ։",
                              "ru": "Междугородний, ~1500 драм.",
                              "en": "Intercity, ~1500 AMD."}},
}


def _minibus_entry(num, frm, to, *inter):
    # display "259" instead of our internal "259-Gyumri"
    number = num.split("-", 1)[0] if num[0].isdigit() and "-" in num else num
    stops = [L(frm)] + [L(s) for s in inter] + [L(to)]
    sched = MINIBUS_SCHEDULES.get(num) or {
        "first": "07:00", "last": "22:00",
        "interval_min": {"peak": 10, "off_peak": 20},
    }
    return {
        "id": f"minibus-{num.lower().replace(' ', '-')}",
        "type": "minibus",
        "number": number,
        "name": {
            "hy": f"{P[frm][0]} – {P[to][0]}",
            "ru": f"{P[frm][1]} – {P[to][1]}",
            "en": f"{P[frm][2]} – {P[to][2]}",
        },
        "from": L(frm),
        "to":   L(to),
        "stops": stops,
        "schedule": sched,
    }


def build() -> dict:
    routes: list[dict] = []
    routes.extend(METRO)
    routes.extend(_trolley_entry(*t) for t in TROLLEY)
    routes.extend(_bus_entry(*b) for b in BUSES)
    routes.extend(_minibus_entry(*m) for m in MINIBUSES)
    return {"types": TYPES, "routes": routes}


def main() -> None:
    data = build()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    counts: dict[str, int] = {}
    for r in data["routes"]:
        counts[r["type"]] = counts.get(r["type"], 0) + 1
    print(f"wrote {OUT} — {len(data['routes'])} routes total")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
