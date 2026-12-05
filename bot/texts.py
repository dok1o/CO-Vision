"""Bot interface texts. Kazakh must be checked by a native speaker."""

T = {
    "en": {
        "choose_lang": "Choose your language:",
        "welcome": (
            "CO-Vision warns you the evening before a night when the weather can push "
            "carbon monoxide back into the house. Let's set up an alert."
        ),
        "who": "Whose home should we watch?",
        "who_me": "My home",
        "who_rel": "A relative's home",
        "ask_label": "Who lives there? Type a short name, for example: Mom",
        "ask_district": "Choose the district, or send your location:",
        "send_location": "📍 Send my location",
        "outside": "This point is outside Almaty. Please choose the district from the list.",
        "located": "Your district: {district}",
        "ask_device": "What heats the home?",
        "dev_stove": "Stove",
        "dev_open_chamber": "Gas heater, open chamber",
        "dev_closed_chamber": "Gas boiler, closed chamber (turbo)",
        "saved": "Done! Subscribed: {what}. We alert you at 18:00 only on dangerous nights.\nTonight:",
        "list_empty": "No subscriptions yet. Use /add.",
        "list_title": "Your subscriptions (tap to delete):",
        "deleted": "Subscription deleted.",
        "stopped": "All subscriptions deleted. Use /add to subscribe again.",
        "help": (
            "/add — watch a home (yours or a relative's)\n/now — tonight's risk\n"
            "/list — your subscriptions\n/lang — language\n/stop — unsubscribe from everything"
        ),
        "my_home": "my home",
    },
    "ru": {
        "choose_lang": "Выберите язык:",
        "welcome": (
            "CO-Vision предупреждает накануне ночи, когда погода может вернуть угарный газ "
            "в дом. Давайте настроим оповещение."
        ),
        "who": "За чьим домом следить?",
        "who_me": "Мой дом",
        "who_rel": "Дом родственника",
        "ask_label": "Кто там живёт? Напишите коротко, например: Мама",
        "ask_district": "Выберите район или отправьте геолокацию:",
        "send_location": "📍 Отправить геолокацию",
        "outside": "Эта точка вне Алматы. Выберите район из списка.",
        "located": "Ваш район: {district}",
        "ask_device": "Чем отапливается дом?",
        "dev_stove": "Печь",
        "dev_open_chamber": "Газовый прибор, открытая камера",
        "dev_closed_chamber": "Газовый котёл, закрытая камера (турбо)",
        "saved": "Готово! Подписка: {what}. Предупредим в 18:00, только если ночь опасная.\nСегодня ночью:",
        "list_empty": "Подписок пока нет. Нажмите /add.",
        "list_title": "Ваши подписки (нажмите, чтобы удалить):",
        "deleted": "Подписка удалена.",
        "stopped": "Все подписки удалены. Чтобы подписаться снова: /add.",
        "help": (
            "/add — следить за домом (своим или родственника)\n/now — риск на сегодня\n"
            "/list — ваши подписки\n/lang — язык\n/stop — отписаться от всего"
        ),
        "my_home": "мой дом",
    },
    "kk": {
        "choose_lang": "Тілді таңдаңыз:",
        "welcome": (
            "CO-Vision ауа райы иіс газын үйге қайтаруы мүмкін түн алдында ескертеді. "
            "Ескертуді баптайық."
        ),
        "who": "Кімнің үйін бақылаймыз?",
        "who_me": "Менің үйім",
        "who_rel": "Туысқанның үйі",
        "ask_label": "Онда кім тұрады? Қысқаша жазыңыз, мысалы: Анам",
        "ask_district": "Ауданды таңдаңыз немесе геолокацияны жіберіңіз:",
        "send_location": "📍 Геолокацияны жіберу",
        "outside": "Бұл нүкте Алматыдан тыс. Ауданды тізімнен таңдаңыз.",
        "located": "Сіздің ауданыңыз: {district}",
        "ask_device": "Үй немен жылытылады?",
        "dev_stove": "Пеш",
        "dev_open_chamber": "Газ құрылғысы, ашық камера",
        "dev_closed_chamber": "Газ қазандығы, жабық камера (турбо)",
        "saved": "Дайын! Жазылым: {what}. Түн қауіпті болса ғана 18:00-де ескертеміз.\nБүгін түнде:",
        "list_empty": "Әзірге жазылым жоқ. /add басыңыз.",
        "list_title": "Сіздің жазылымдарыңыз (жою үшін басыңыз):",
        "deleted": "Жазылым жойылды.",
        "stopped": "Барлық жазылымдар жойылды. Қайта жазылу: /add.",
        "help": (
            "/add — үйді бақылау (өзіңіздің немесе туысқанның)\n/now — бүгінгі қауіп\n"
            "/list — жазылымдар\n/lang — тіл\n/stop — барлығынан бас тарту"
        ),
        "my_home": "менің үйім",
    },
}

LANG_BUTTONS = (("en", "English"), ("ru", "Русский"), ("kk", "Қазақша"))


def t(lang: str, key: str, **kw) -> str:
    text = T.get(lang, T["en"]).get(key) or T["en"][key]
    return text.format(**kw) if kw else text
