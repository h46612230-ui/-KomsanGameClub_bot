import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Environment Variables (Set these in Railway)
BOT_TOKEN = os.getenv("BOT_TOKEN")
MAIN_PORTAL_URL = os.getenv("MAIN_PORTAL_URL", "https://t.me/your_channel_or_portal")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/your_support_username")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a compliant welcome message with interactive options."""
    user = update.effective_user
    welcome_text = (
        f"សួស្តី {user.first_name}! 👋\n\n"
        "🏆 **ស្វាគមន៍មកកាន់មជ្ឈមណ្ឌលកំសាន្តកីឡា និងហ្គេម**\n"
        "តាមដានតារាងប្រកួតកីឡាប្រចាំថ្ងៃ ព័ត៌មានកីឡាថ្មីៗ និងការកំសាន្តហ្គេមជាច្រើនប្រភេទនៅទីនេះ។\n\n"
        "👇 សូមជ្រើសរើសម៉ឺនុយខាងក្រោម៖"
    )

    keyboard = [
        [
            InlineKeyboardButton("⚽ តារាងប្រកួតកីឡា (Sports)", callback_data="sports_info"),
            InlineKeyboardButton("🎮 ហ្គេមកំសាន្ត (Games)", callback_data="games_info"),
        ],
        [
            InlineKeyboardButton("🌐 ចូលទៅកាន់គេហទំព័រផ្លូវការ", url=MAIN_PORTAL_URL),
        ],
        [
            InlineKeyboardButton("💬 ទំនាក់ទំនងផ្នែកសេវាកម្ម", url=SUPPORT_URL),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(
            welcome_text, reply_markup=reply_markup, parse_mode="Markdown"
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            welcome_text, reply_markup=reply_markup, parse_mode="Markdown"
        )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles inline button callbacks."""
    query = update.callback_query
    await query.answer()

    back_keyboard = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🌐 ចូលរួមកំសាន្តឥឡូវនេះ", url=MAIN_PORTAL_URL)],
            [InlineKeyboardButton("🔙 ត្រឡប់ក្រោយ", callback_data="back_home")],
        ]
    )

    if query.data == "sports_info":
        text = (
            "⚽ **ព័ត៌មាន និងតារាងប្រកួតកីឡាប្រចាំថ្ងៃ**\n\n"
            "• Premier League, La Liga, Champions League\n"
            "• បាល់ទាត់អន្តរជាតិ និងកីឡាជាច្រើនទៀត\n\n"
            "ចុចប៊ូតុងខាងក្រោមដើម្បីមើលព័ត៌មានលម្អិត និងចូលរួមទស្សនា!"
        )
        await query.edit_message_text(
            text=text, reply_markup=back_keyboard, parse_mode="Markdown"
        )

    elif query.data == "games_info":
        text = (
            "🎮 **មជ្ឈមណ្ឌលហ្គេមកំសាន្តគ្រប់ប្រភេទ**\n\n"
            "• ហ្គេមកំសាន្តបែបយុទ្ធសាស្ត្រ និងហ្គេមអនឡាញពេញនិយម\n"
            "• ដំណើរការរហ័ស ងាយស្រួលលេងគ្រប់ពេលវេលា\n\n"
            "ចុចប៊ូតុងខាងក្រោមដើម្បីចាប់ផ្តើមកំសាន្ត!"
        )
        await query.edit_message_text(
            text=text, reply_markup=back_keyboard, parse_mode="Markdown"
        )

    elif query.data == "back_home":
        await start(update, context)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends help and compliance information."""
    help_text = (
        "ℹ️ **ជំនួយ និងព័ត៌មាន**\n\n"
        "ប្រើប្រាស់ពាក្យបញ្ជា /start ដើម្បីបើកម៉ឺនុយមេ។\n"
        "សម្រាប់ចម្ងល់ផ្សេងៗ សូមទាក់ទងមកកាន់ក្រុមការងាររបស់យើងតាមរយៈប៊ូតុងខាងក្រោម។"
    )
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("💬 ទំនាក់ទំនងជំនួយ", url=SUPPORT_URL)]]
    )
    await update.message.reply_text(
        help_text, reply_markup=keyboard, parse_mode="Markdown"
    )


def main() -> None:
    """Start the bot."""
    if not BOT_TOKEN:
        raise ValueError("No BOT_TOKEN found in environment variables.")

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))

    logger.info("Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
