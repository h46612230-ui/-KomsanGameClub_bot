import os
import random
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
INFO_CHANNEL_URL = os.getenv("INFO_CHANNEL_URL", "https://t.me/your_channel_or_portal")

MATCH_SCHEDULE = (
    "⚽ **តារាងប្រកួតកីឡាប្រចាំថ្ងៃ (Daily Schedule)**\n\n"
    "• **20:00** — Premier League: Matchday Preview & Lineups\n"
    "• **22:30** — La Liga: Key Stats & Team Form\n"
    "• **02:00** — Champions League: Highlights & Standings\n\n"
    "ចុចប៊ូតុងខាងក្រោមដើម្បីសាកល្បងលេងហ្គេមទស្សន៍ទាយកីឡា ឬត្រឡប់ទៅម៉ឺនុយដើម។"
)

TRIVIA_QUESTIONS = [
    {
        "q": "🎯 **ហ្គេមសំណួរកីឡា (Sports Trivia)**\n\nតើប្រទេសណាឈ្នះពាន World Cup ច្រើនជាងគេ?",
        "options": ["🇧🇷 Brazil", "🇩🇪 Germany", "🇦🇷 Argentina"],
        "answer": "🇧🇷 Brazil",
    },
    {
        "q": "🎯 **ហ្គេមសំណួរកីឡា (Sports Trivia)**\n\nកីឡាបាល់ទាត់មួយក្រុមមានកីឡាករលើទីលានប៉ុន្មាននាក់?",
        "options": ["9 នាក់", "11 នាក់", "12 នាក់"],
        "answer": "11 នាក់",
    },
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    text = (
        f"សួស្តី {user.first_name}! 👋\n\n"
        "🏆 **Komsan Game Club — ព័ត៌មានកីឡា និងហ្គេមកំសាន្ត**\n"
        "មើលតារាងប្រកួតកីឡាប្រចាំថ្ងៃ ព័ត៌មានកីឡា និងលេងហ្គេមសំណួរកំសាន្តផ្ទាល់នៅក្នុង Bot នេះ។"
    )

    keyboard = [
        [
            InlineKeyboardButton("⚽ តារាងប្រកួតថ្ងៃនេះ", callback_data="schedule"),
            InlineKeyboardButton("🎮 លេងហ្គេមសំណួរ", callback_data="trivia"),
        ],
        [
            InlineKeyboardButton("📰 ព័ត៌មានកីឡា", callback_data="news"),
            InlineKeyboardButton("📢 ឆានែលព័ត៌មាន", url=INFO_CHANNEL_URL),
        ],
    ]
    markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    back_btn = [[InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="home")]]

    if query.data == "schedule":
        await query.edit_message_text(
            MATCH_SCHEDULE, reply_markup=InlineKeyboardMarkup(back_btn), parse_mode="Markdown"
        )

    elif query.data == "news":
        news_text = (
            "📰 **ព័ត៌មានកីឡាថ្មីៗ**\n\n"
            "• ការប្រកួតចុងសប្តាហ៍មានក្រុមធំៗជាច្រើនចូលរួម\n"
            "• ស្ថិតិ និងទិន្នន័យកីឡាត្រូវបានធ្វើបច្ចុប្បន្នភាពរៀងរាល់ថ្ងៃ\n\n"
            "ប្រើ /start ដើម្បីត្រឡប់ទៅម៉ឺនុយមេ។"
        )
        await query.edit_message_text(
            news_text, reply_markup=InlineKeyboardMarkup(back_btn), parse_mode="Markdown"
        )

    elif query.data == "trivia":
        item = random.choice(TRIVIA_QUESTIONS)
        context.user_data["trivia_answer"] = item["answer"]
        rows = [
            [InlineKeyboardButton(opt, callback_data=f"ans:{opt}")] for opt in item["options"]
        ]
        rows.append([InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="home")])
        await query.edit_message_text(
            item["q"], reply_markup=InlineKeyboardMarkup(rows), parse_mode="Markdown"
        )

    elif query.data.startswith("ans:"):
        chosen = query.data.split(":", 1)[1]
        correct = context.user_data.get("trivia_answer")
        if chosen == correct:
            result = f"✅ **ត្រឹមត្រូវ!** ចម្លើយគឺ **{correct}**។"
        else:
            result = f"❌ មិនទាន់ត្រឹមត្រូវទេ។ ចម្លើយត្រឹមត្រូវគឺ **{correct}**។"

        rows = [
            [InlineKeyboardButton("🔄 លេងសំណួរបន្ទាប់", callback_data="trivia")],
            [InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="home")],
        ]
        await query.edit_message_text(
            f"{result}\n\nចង់សាកល្បងម្តងទៀតទេ?",
            reply_markup=InlineKeyboardMarkup(rows),
            parse_mode="Markdown",
        )

    elif query.data == "home":
        await start(update, context)


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("Missing BOT_TOKEN environment variable.")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    logger.info("Bot started successfully.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
