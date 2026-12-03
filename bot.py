import logging
import os
from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
APP_URL = os.getenv("APP_URL", "https://your-platform-link.com")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/your_support_username")

BOT_COMMANDS = [
    BotCommand("start", "ចាប់ផ្តើមប្រើប្រាស់ SB24 (Start)"),
    BotCommand("play", "ចូលលេងកម្សាន្ត (Play Now)"),
    BotCommand("support", "ផ្នែកបម្រើអតិថិជន 24h (Support)"),
    BotCommand("terms", "លក្ខខណ្ឌ និងគោលការណ៍ (Terms & 18+)"),
]

START_TEXT_TEMPLATE = (
    "សួស្តី {first_name}! 👋\n\n"
    "🏆 *សូមស្វាគមន៍មកកាន់ SB24*\n"
    "មជ្ឈមណ្ឌលកម្សាន្តអនឡាញ 24 ម៉ោង ជាមួយប្រព័ន្ធស្វ័យប្រវត្តិរហ័សទាន់ចិត្ត និងសុវត្ថិភាពខ្ពស់។\n\n"
    "🔹 សេវាកម្មបម្រើអតិថិជន 24/7\n"
    "🔹 ប្រព័ន្ធដាក់-ដកប្រាក់រហ័សក្នុងរយៈពេល 1 នាទី\n"
    "🔹 ហ្គេមកម្សាន្តសម្បូរបែប និងទំនើប\n\n"
    "⚠️ *បញ្ជាក់៖ សេវាកម្មនេះសម្រាប់តែអ្នកដែលមានអាយុចាប់ពី 18 ឆ្នាំឡើងទៅប៉ុណ្ណោះ។*"
)

TERMS_TEXT = (
    "📜 *លក្ខខណ្ឌ និងគោលការណ៍ប្រើប្រាស់ (Terms & Policy)*\n\n"
    "1. អ្នកប្រើប្រាស់ត្រូវមានអាយុចាប់ពី 18 ឆ្នាំឡើងទៅ។\n"
    "2. រាល់ប្រតិបត្តិការទាំងអស់ត្រូវបានការពារដោយប្រព័ន្ធសុវត្ថិភាពស្តង់ដារ។\n"
    "3. សូមលេងដោយការទទួលខុសត្រូវ។\n\n"
    "ទំនាក់ទំនងផ្នែកជំនួយបច្ចេកទេស 24/7 ប្រសិនបើមានចម្ងល់។"
)


def build_home_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🎮 ចូលលេងកម្សាន្ត (Play Now)", url=APP_URL)],
            [
                InlineKeyboardButton("💬 ផ្នែកបម្រើអតិថិជន 24h", url=SUPPORT_URL),
                InlineKeyboardButton("ℹ️ អំពីយើង & គោលការណ៍", callback_data="terms"),
            ],
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles /start with a complete, helpful bot response."""
    if not update.message:
        return
    user = update.effective_user
    first_name = user.first_name if user and user.first_name else "អ្នកប្រើប្រាស់"
    await update.message.reply_text(
        START_TEXT_TEMPLATE.format(first_name=first_name),
        reply_markup=build_home_keyboard(),
        parse_mode="Markdown",
    )


async def play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    keyboard = [[InlineKeyboardButton("🎮 ចូលលេងកម្សាន្ត (Play Now)", url=APP_URL)]]
    await update.message.reply_text(
        "🎮 ចុចប៊ូតុងខាងក្រោមដើម្បីចូលទៅកាន់ប្រព័ន្ធ SB24:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def support(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    keyboard = [[InlineKeyboardButton("💬 ផ្នែកបម្រើអតិថិជន 24h", url=SUPPORT_URL)]]
    await update.message.reply_text(
        "💬 ត្រូវការជំនួយ? ទាក់ទងក្រុមការងាររបស់យើង 24 ម៉ោង៖",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def terms(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await update.message.reply_text(TERMS_TEXT, parse_mode="Markdown")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return
    await query.answer()

    if query.data == "terms":
        keyboard = [[InlineKeyboardButton("🔙 ត្រឡប់ក្រោយ (Back)", callback_data="back_home")]]
        await query.edit_message_text(
            text=TERMS_TEXT,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
    elif query.data == "back_home":
        user = update.effective_user
        first_name = user.first_name if user and user.first_name else "អ្នកប្រើប្រាស់"
        await query.edit_message_text(
            text=START_TEXT_TEMPLATE.format(first_name=first_name),
            reply_markup=build_home_keyboard(),
            parse_mode="Markdown",
        )


async def post_init(application: Application) -> None:
    """Automatically syncs bot commands on startup so /setcommands matches."""
    await application.bot.set_my_commands(BOT_COMMANDS)


def main() -> None:
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        raise RuntimeError("BOT_TOKEN environment variable is not set.")

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("play", play))
    application.add_handler(CommandHandler("support", support))
    application.add_handler(CommandHandler("terms", terms))
    application.add_handler(CallbackQueryHandler(button_handler))

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
