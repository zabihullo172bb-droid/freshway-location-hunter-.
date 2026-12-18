import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from ddgs import DDGS

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO
)
log = logging.getLogger("freshway")

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is missing")

CRITERIA = (
    "Hudud: Toshkent shahri bo'ylab\n"
    "Maydon: 40–60 m² (ideal 45–50 m²)\n"
    "Ijara: oyiga $400–500\n"
    "Ustuvorlik: ishlayotgan oziq-ovqat do'koni yoki kuchli lokatsiyadagi bo'sh joy\n"
    "Boshlang'ich kapital: $15,000"
)

SEARCHES = [
    '"oziq ovqat do\'koni" ijara Toshkent 40 60 m2',
    '"продуктовый магазин" аренда Ташкент 40 60 м2',
    'Toshkent do\'kon ijara 50 kv metr oziq ovqat',
    'site:olx.uz Toshkent магазин аренда продуктовый'
]

def search_web(query: str, limit: int = 8):
    results = []
    with DDGS() as ddgs:
        for item in ddgs.text(query, max_results=limit):
            title = item.get("title") or "Sarlavha yo'q"
            url = item.get("href") or item.get("url") or ""
            body = item.get("body") or ""
            if url:
                results.append((title, url, body))
    return results

def score_listing(title: str, body: str):
    text = (title + " " + body).lower()
    score = 35
    if any(x in text for x in ["40 м", "50 м", "60 м", "45 м", "50m", "60m"]):
        score += 15
    if any(x in text for x in ["продукт", "oziq", "магазин", "do'kon", "дўкон"]):
        score += 15
    if any(x in text for x in ["400", "500", "$", "у.е."]):
        score += 10
    if any(x in text for x in ["ташкент", "toshkent"]):
        score += 10
    return min(score, 85)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum! Men FRESHWAY Location Hunter.\n\n"
        "Toshkentda oziq-ovqat do'koni uchun ijara joylarini qidiraman "
        "va e'lonlarni dastlabki saralayman.\n\n"
        "/search — e'lonlarni qidirish\n"
        "/criteria — qidiruv mezonlari\n"
        "/help — yordam\n\n"
        "Eslatma: internetdagi e'lonlar mustaqil tekshirilmagan bo'lishi mumkin. "
        "Ijara, maydon va savdo ko'rsatkichlarini egasidan tasdiqlash kerak."
    )

async def criteria(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("FRESHWAY qidiruv mezonlari:\n" + CRITERIA)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Buyruqlar:\n/search — Toshkent bo'yicha ochiq e'lonlarni qidirish\n"
        "/criteria — mezonlarni ko'rish\n"
        "Oddiy xabar yuborsangiz, uni qidiruv so'rovi sifatida ishlataman."
    )

async def do_search(update: Update, query: str):
    status = await update.message.reply_text("Qidiryapman... Biroz kuting.")
    all_results = []
    queries = [query] if query else SEARCHES
    try:
        for q in queries:
            all_results.extend(search_web(q, limit=6))
    except Exception as exc:
        log.exception("Search failed")
        await status.edit_text(
            "Qidiruv xizmati hozir javob bermadi. Keyinroq qayta urinib ko'ring.\n"
            f"Texnik xato: {type(exc).__name__}"
        )
        return

    seen = set()
    unique = []
    for title, url, body in all_results:
        if url not in seen:
            seen.add(url)
            unique.append((title, url, body))

    if not unique:
        await status.edit_text(
            "Hozircha ochiq qidiruvdan mos e'lon topilmadi. "
            "Bu bozorda e'lon yo'q degani emas."
        )
        return

    unique.sort(key=lambda x: score_listing(x[0], x[2]), reverse=True)
    lines = ["Topilgan ochiq e'lonlar (dastlabki saralash):"]
    for i, (title, url, body) in enumerate(unique[:8], 1):
        excerpt = body[:240].replace("\n", " ")
        lines.append(
            f"\n{i}. {title}\nDastlabki moslik: {score_listing(title, body)}/100"
            f"\n{excerpt}\nManba: {url}"
        )
    lines.append(
        "\nMuhim: bu ball avtomatik kalit-so'z saralashi, joyning haqiqiy reytingi emas. "
        "E'lon egasi bilan manzil, maydon, ijara va real savdoni tekshiring."
    )
    message = "\n".join(lines)
    # Telegram message limit safety
    await status.edit_text(message[:3900], disable_web_page_preview=True)

async def search_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await do_search(update, "")

async def text_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    if len(query) < 3:
        await update.message.reply_text("Qidiruv uchun biroz batafsilroq yozing.")
        return
    await do_search(update, query)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("criteria", criteria))
    app.add_handler(CommandHandler("search", search_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_search))
    log.info("FRESHWAY Location Hunter started")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
