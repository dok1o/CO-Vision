"""CO-Vision Telegram bot: subscriptions by district, appliance and language.

Run from the repo root:  python -m bot.bot
Scheduled alerts are sent by the alert server (web/server.py), not by this process.
"""
import logging

from telegram import (InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton,
                      ReplyKeyboardMarkup, ReplyKeyboardRemove, Update)
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler, ContextTypes,
                          MessageHandler, filters)

from bot.texts import LANG_BUTTONS, t
from notify import config, districts, messages
from notify.risk import get_risk
from notify.rules import DEVICES
from notify.storage import Store

log = logging.getLogger(__name__)
store = Store()
MAX_LABEL = 20


def lang_of(chat_id: int) -> str:
    return store.get_lang(chat_id) or "en"


def kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(text, callback_data=data) for text, data in row] for row in rows])


async def send_lang_choice(update: Update) -> None:
    await update.effective_chat.send_message(
        t("en", "choose_lang"), reply_markup=kb([[(name, f"lang:{code}") for code, name in LANG_BUTTONS]])
    )


async def ask_who(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.clear()
    lang = lang_of(update.effective_chat.id)
    await update.effective_chat.send_message(
        t(lang, "who"), reply_markup=kb([[(t(lang, "who_me"), "who:me")], [(t(lang, "who_rel"), "who:rel")]])
    )


async def ask_district(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = lang_of(update.effective_chat.id)
    context.user_data["awaiting"] = "district"
    if not context.user_data.get("label"):  # own home: offer GPS
        await update.effective_chat.send_message(
            t(lang, "send_location"),
            reply_markup=ReplyKeyboardMarkup(
                [[KeyboardButton(t(lang, "send_location"), request_location=True)]],
                resize_keyboard=True, one_time_keyboard=True,
            ),
        )
    names = [(d.name(lang), f"dist:{d.key}") for d in districts.all_districts()]
    await update.effective_chat.send_message(
        t(lang, "ask_district"), reply_markup=kb([names[i:i + 2] for i in range(0, len(names), 2)])
    )


async def ask_device(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = lang_of(update.effective_chat.id)
    context.user_data["awaiting"] = "device"
    await update.effective_chat.send_message(
        t(lang, "ask_device"), reply_markup=kb([[(t(lang, f"dev_{d}"), f"dev:{d}")] for d in DEVICES])
    )


def risk_text(sub: dict) -> str:
    risk = get_risk(sub["district"], sub["device"])
    return messages.telegram(risk, sub["lang"], sub.get("label"))


# Commands
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if store.get_lang(update.effective_chat.id) is None:
        await send_lang_choice(update)
    else:
        await ask_who(update, context)


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await send_lang_choice(update)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_chat.send_message(t(lang_of(update.effective_chat.id), "help"))


async def cmd_now(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    subs = store.list_tg(chat_id)
    if not subs:
        await update.effective_chat.send_message(t(lang_of(chat_id), "list_empty"))
        return
    await update.effective_chat.send_message("\n\n".join(risk_text(s) for s in subs))


async def cmd_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = lang_of(chat_id)
    subs = store.list_tg(chat_id)
    if not subs:
        await update.effective_chat.send_message(t(lang, "list_empty"))
        return
    rows = [[(f"✕ {s['label'] or t(lang, 'my_home')} · {districts.get(s['district']).name(lang)} · "
              f"{t(lang, 'dev_' + s['device'])}", f"del:{s['id']}")] for s in subs]
    await update.effective_chat.send_message(t(lang, "list_title"), reply_markup=kb(rows))


async def cmd_stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    store.remove_tg(chat_id)
    await update.effective_chat.send_message(t(lang_of(chat_id), "stopped"))


# Buttons
async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    chat_id = update.effective_chat.id
    kind, _, value = query.data.partition(":")

    if kind == "lang":
        first_time = store.get_lang(chat_id) is None
        store.set_lang(chat_id, value)
        if first_time:
            await update.effective_chat.send_message(t(value, "welcome"))
            await ask_who(update, context)
        else:
            await update.effective_chat.send_message(t(value, "help"))
    elif kind == "who":
        lang = lang_of(chat_id)
        if value == "rel":
            context.user_data["awaiting"] = "label"
            await update.effective_chat.send_message(t(lang, "ask_label"))
        else:
            context.user_data["label"] = None
            await ask_district(update, context)
    elif kind == "dist" and context.user_data.get("awaiting") == "district":
        context.user_data["district"] = districts.get(value).key
        await ask_device(update, context)
    elif kind == "dev" and context.user_data.get("awaiting") == "device" and value in DEVICES:
        await save_subscription(update, context, value)
    elif kind == "del":
        store.remove_tg(chat_id, int(value))
        await update.effective_chat.send_message(t(lang_of(chat_id), "deleted"))


async def save_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE, device: str) -> None:
    chat_id = update.effective_chat.id
    lang = lang_of(chat_id)
    district = context.user_data["district"]
    label = context.user_data.get("label")
    store.add_tg(chat_id, district, device, lang, label)
    context.user_data.clear()
    what = f"{label or t(lang, 'my_home')} · {districts.get(district).name(lang)} · {t(lang, 'dev_' + device)}"
    sub = {"district": district, "device": device, "lang": lang, "label": label}
    await update.effective_chat.send_message(
        f"{t(lang, 'saved', what=what)}\n{risk_text(sub)}", reply_markup=ReplyKeyboardRemove()
    )


# Free text and location
async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if context.user_data.get("awaiting") == "label":
        context.user_data["label"] = update.message.text.strip()[:MAX_LABEL] or None
        await ask_district(update, context)
    else:
        await cmd_help(update, context)


async def on_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if context.user_data.get("awaiting") != "district":
        return
    lang = lang_of(update.effective_chat.id)
    loc = update.message.location
    district = districts.nearest(loc.latitude, loc.longitude)
    if district is None:
        await update.message.reply_text(t(lang, "outside"), reply_markup=ReplyKeyboardRemove())
        return
    context.user_data["district"] = district.key
    await update.message.reply_text(
        t(lang, "located", district=district.name(lang)), reply_markup=ReplyKeyboardRemove()
    )
    await ask_device(update, context)


def build_app(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("add", ask_who))
    app.add_handler(CommandHandler("now", cmd_now))
    app.add_handler(CommandHandler("list", cmd_list))
    app.add_handler(CommandHandler("stop", cmd_stop))
    app.add_handler(CommandHandler("lang", cmd_lang))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.LOCATION, on_location))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # its log lines contain the bot token
    token = config.env("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env (see .env.example)")
    build_app(token).run_polling()


if __name__ == "__main__":
    main()
