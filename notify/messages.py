"""Alert texts in English, Russian and Kazakh, each at most 160 characters.

Kazakh texts must be checked by a native speaker before the defence.
"""
from notify import districts

LANGS = ("en", "ru", "kk")
MAX_LEN = 160

_BODY = {
    "en": {
        "red": "CO DANGER tonight {window}, {district} ({conf}% sure). {action}",
        "yellow": "CO risk moderate tonight, {district}. {action}",
        "green": "CO risk low tonight, {district}. {action}",
    },
    "ru": {
        "red": "Угарный газ: опасно сегодня {window} ({conf}%), {district}. {action}",
        "yellow": "Угарный газ: средний риск сегодня, {district}. {action}",
        "green": "Угарный газ: низкий риск сегодня, {district}. {action}",
    },
    "kk": {
        "red": "Иіс газы: бүгін {window} қауіп жоғары ({conf}%), {district}. {action}",
        "yellow": "Иіс газы: бүгін қауіп орташа, {district}. {action}",
        "green": "Иіс газы: бүгін қауіп төмен, {district}. {action}",
    },
}

_ACTION = {
    "en": {
        "red": "Don't close the stove damper, ventilate before sleep, test your CO alarm.",
        "yellow": "Ventilate before sleep, test your CO alarm.",
        "green": "Keep your CO alarm on.",
    },
    "ru": {
        "red": "Не закрывайте заслонку печи, проветрите перед сном, проверьте датчик CO.",
        "yellow": "Проветрите перед сном, проверьте датчик CO.",
        "green": "Держите датчик CO включённым.",
    },
    "kk": {
        "red": "Пеш жапқышын жаппаңыз, ұйықтар алдында желдетіңіз, CO датчигін тексеріңіз.",
        "yellow": "Ұйықтар алдында желдетіңіз, CO датчигін тексеріңіз.",
        "green": "CO датчигін қосулы ұстаңыз.",
    },
}

_TITLE = {
    "en": {"red": "CO danger tonight", "yellow": "CO risk: moderate", "green": "CO risk: low"},
    "ru": {"red": "Угарный газ: опасно", "yellow": "Угарный газ: средний риск", "green": "Угарный газ: низкий риск"},
    "kk": {"red": "Иіс газы: қауіп жоғары", "yellow": "Иіс газы: қауіп орташа", "green": "Иіс газы: қауіп төмен"},
}


def _lang(lang: str) -> str:
    return lang if lang in LANGS else "en"


def _window(risk: dict) -> str:
    window = risk.get("window")
    if not window:
        return ""
    return f"{window[0][-5:]}-{window[1][-5:]}"  # "2026-12-06T22:00" -> "22:00"


def body(risk: dict, lang: str = "en", label: str = None) -> str:
    """SMS-sized alert text. `label` names a relative's home, e.g. "Mom"."""
    lang = _lang(lang)
    level = risk["level"]
    template = _BODY[lang][level]
    confidence = risk.get("confidence")
    if confidence is None:
        template = template.replace(" ({conf}% sure)", "").replace(" ({conf}%)", "")
    text = template.format(
        window=_window(risk),
        conf=round(float(confidence) * 100) if confidence is not None else "",
        district=districts.get(risk["district"]).name(lang),
        action=_ACTION[lang][level],
    )
    label = (label or "").strip()
    if label:
        room = MAX_LEN - len(text) - 2  # ": "
        if room < len(label):
            label = label[: max(room - 1, 0)] + "…" if room > 1 else ""
        if label:
            text = f"{label}: {text}"
    return text[:MAX_LEN]


def title(risk: dict, lang: str = "en") -> str:
    return _TITLE[_lang(lang)][risk["level"]]
