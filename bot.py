"""Telegram bot: premium (custom) emoji pack -> normal emoji + custom_emoji_id."""
import io
import json
import logging
import os
import re

from dotenv import load_dotenv
from telegram import InputFile, MessageEntity, Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import (AIORateLimiter, Application, CommandHandler,
                          ContextTypes, MessageHandler, filters)

PACK_RE = re.compile(
    r"(?:(?:t|telegram)\.me/(?:addemoji|addstickers)/|tg://(?:addemoji|addstickers)\?set=)"
    r"([A-Za-z0-9_]+)"
)
PER_MESSAGE = 50  # Telegram formats at most 100 entities per message

HELP = (
    "Premium Emoji ID Bot\n\n"
    "1. Emoji pack ka link bhejo: https://t.me/addemoji/PackName\n"
    "2. Ya premium emoji direct bhejo\n"
    "3. Ya /pack PackName likho\n\n"
    "Aapko normal emoji + ID milega. ID par tap karke copy karo."
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)  # keeps the token out of logs
log = logging.getLogger("emoji-bot")


async def send_results(update: Update, title: str, items: list, filename: str) -> None:
    """items = [(normal_emoji, custom_emoji_id), ...]"""
    msg = update.effective_message
    for start in range(0, len(items), PER_MESSAGE):
        lines = [
            f"{n}. {emoji} - <code>{eid}</code>"
            for n, (emoji, eid) in enumerate(items[start:start + PER_MESSAGE], start + 1)
        ]
        await msg.reply_text("\n".join(lines), parse_mode=ParseMode.HTML)

    txt = "\n".join(f"{emoji} {eid}" for emoji, eid in items)
    data = json.dumps([{"emoji": e, "id": i} for e, i in items], ensure_ascii=False, indent=2)
    for content, ext in ((txt, "txt"), (data, "json")):
        await msg.reply_document(
            InputFile(io.BytesIO(content.encode("utf-8")), filename=f"{filename}.{ext}"),
            caption=f"{title}: {len(items)} emoji",
        )


async def send_pack(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str) -> None:
    msg = update.effective_message
    try:
        pack = await context.bot.get_sticker_set(name)
    except BadRequest:
        await msg.reply_text(f"Pack nahi mila: {name}\nLink check karo.")
        return

    items = [(s.emoji or "?", s.custom_emoji_id) for s in pack.stickers if s.custom_emoji_id]
    if not items:
        await msg.reply_text("Ye normal sticker pack hai, premium emoji pack nahi.")
        return

    await msg.reply_text(f"{pack.title}: {len(items)} emoji mile.")
    await send_results(update, pack.title, items, pack.name)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP)


async def pack_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.effective_message.reply_text("Use: /pack PackName ya /pack link")
        return
    arg = context.args[0]
    match = PACK_RE.search(arg)
    await send_pack(update, context, match.group(1) if match else arg)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    kinds = [MessageEntity.CUSTOM_EMOJI]

    # Premium emoji inside text or caption
    found = {**msg.parse_entities(kinds), **msg.parse_caption_entities(kinds)}
    if found:
        ids = {entity.custom_emoji_id: text for entity, text in found.items()}
        await send_results(update, "Aapke emoji", [(t, i) for i, t in ids.items()], "emojis")
        return

    # Pack link, either visible or hidden behind a text link
    links = [e.url for e in (*msg.entities, *msg.caption_entities) if e.url]
    haystack = " ".join([msg.text or msg.caption or "", *links])
    names = list(dict.fromkeys(PACK_RE.findall(haystack)))
    if names:
        for name in names[:5]:
            await send_pack(update, context, name)
        return

    await msg.reply_text(HELP)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error("Update failed", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text("Kuch gadbad hui, dobara try karo.")
        except TelegramError:
            pass


def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN nahi mila. .env file me daalo.")

    app = Application.builder().token(token).rate_limiter(AIORateLimiter(max_retries=3)).build()
    private = filters.ChatType.PRIVATE
    app.add_handler(CommandHandler(["start", "help"], start))
    app.add_handler(CommandHandler("pack", pack_command))
    app.add_handler(MessageHandler(private & ~filters.COMMAND, handle_message))
    app.add_error_handler(on_error)
    app.run_polling(allowed_updates=[Update.MESSAGE])


if __name__ == "__main__":
    main()
