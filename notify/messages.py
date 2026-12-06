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
    # "2026-12-06T22:00" or "2026-12-06T22:00+05:00" -> "22:00" (not the "+05:00" offset)
    return f"{window[0][11:16]}-{window[1][11:16]}"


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


# Telegram has room for a readable card: one fact per line, with emoji markers.
_ICON = {"red": "🔴", "yellow": "🟡", "green": "🟢"}
_HEAD = {
    "en": {"red": "CO DANGER TONIGHT", "yellow": "CO RISK: MODERATE", "green": "CO RISK: LOW"},
    "ru": {"red": "УГАРНЫЙ ГАЗ: ОПАСНО", "yellow": "УГАРНЫЙ ГАЗ: СРЕДНИЙ РИСК", "green": "УГАРНЫЙ ГАЗ: НИЗКИЙ РИСК"},
    "kk": {"red": "ИІС ГАЗЫ: ҚАУІП ЖОҒАРЫ", "yellow": "ИІС ГАЗЫ: ҚАУІП ОРТАША", "green": "ИІС ГАЗЫ: ҚАУІП ТӨМЕН"},
}
_LINES = {
    "en": {"when": "Danger window", "tonight": "Tonight", "sure": "{conf}% of forecast scenarios agree",
           "todo": "What to do:", "sos": "If the CO alarm sounds or someone feels unwell, go outside and call 112."},
    "ru": {"when": "Опасное время", "tonight": "Сегодня ночью", "sure": "{conf}% сценариев прогноза согласны",
           "todo": "Что сделать:", "sos": "Если сработал датчик CO или кому-то плохо, выйдите на улицу и звоните 112."},
    "kk": {"when": "Қауіпті уақыт", "tonight": "Бүгін түнде", "sure": "Болжам сценарийлерінің {conf}% келіседі",
           "todo": "Не істеу керек:", "sos": "CO датчигі іске қосылса немесе біреудің жағдайы нашарласа, сыртқа шығып, 112-ге қоңырау шалыңыз."},
}


def telegram(risk: dict, lang: str = "en", label: str = None) -> str:
    """Multi-line Telegram alert: headline, place, time, agreement, steps, emergency line."""
    lang, level = _lang(lang), risk["level"]
    words = _LINES[lang]
    place = districts.get(risk["district"]).name(lang)
    label = (label or "").strip()
    lines = [f"{_ICON[level]} {_HEAD[lang][level]}", "",
             f"📍 {place}" + (f" · 🏠 {label}" if label else "")]
    window = _window(risk)
    lines.append(f"⏰ {words['when']}: {window.replace('-', '–')}" if window else f"🌙 {words['tonight']}")
    confidence = risk.get("confidence")
    if level == "red" and confidence is not None:
        lines.append("📊 " + words["sure"].format(conf=round(float(confidence) * 100)))
    steps = [s.strip().rstrip(".") for s in _ACTION[lang][level].split(",")]
    lines += ["", f"✅ {words['todo']}"] + [f"• {s[:1].upper()}{s[1:]}" for s in steps]
    if level != "green":
        lines += ["", f"🆘 {words['sos']}"]
    return "\n".join(lines)
