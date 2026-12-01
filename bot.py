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

MATCHES = {
    "epl": (
        "⚽ **Premier League — Match Center**\n\n"
        "• **Arsenal vs Chelsea** — 22:30 (ICT)\n"
        "  Form: W-W-D-W-L vs W-D-L-W-W\n"
        "• **Man City vs Liverpool** — 01:00 (ICT)\n"
        "  Form: W-W-W-D-W vs D-W-W-W-L\n\n"
        "ស្ថិតិ និងព័ត៌មានក្រុមត្រូវបានធ្វើបច្ចុប្បន្នភាពរៀងរាល់ថ្ងៃ។"
    ),
    "ucl": (
        "🏆 **Champions League — Match Center**\n\n"
        "• **Real Madrid vs Bayern** — 03:00 (ICT)\n"
        "  Key Focus: Midfield control & set-piece efficiency\n"
        "• **Inter vs PSG** — 03:00 (ICT)\n"
        "  Key Focus: Counter-attack pace & defensive shape"
    ),
}

TRIVIA_BANK = [
    {
        "q": "ប្រទេសណាឈ្នះពាន FIFA World Cup ច្រើនជាងគេ?",
        "opts": ["Brazil", "Germany", "Italy"],
        "ans": "Brazil",
    },
    {
        "q": "កីឡាបាល់ទាត់មួយក្រុមមានកីឡាករលើទីលានប៉ុន្មាននាក់?",
        "opts": ["9", "11", "12"],
        "ans": "11",
    },
    {
        "q": "តើការប្រកួតបាល់ទាត់ស្តង់ដារមានរយៈពេលប៉ុន្មាននាទី?",
        "opts": ["80 នាទី", "90 នាទី", "100 នាទី"],
        "ans": "90 នាទី",
    },
]

GAME_GUIDES = (
    "🎮 **មគ្គុទ្ទេសក៍ហ្គេមកំសាន្ត (Game Guides)**\n\n"
    "1. **Strategy & Puzzle Games:** ផ្តោតលើការគិតជាយុទ្ធសាស្ត្រ និងការគ្រប់គ្រងធនធាន។\n"
    "2. **Sports Trivia:** ប្រមូលពិន្ទុពីការឆ្លើយសំណួរកីឡាប្រចាំថ្ងៃ។\n"
    "3. **Arcade & Mini-Games:** លេងបានគ្រប់ពេល ងាយស្រួលយល់ និងរហ័ស។"
)


def main_menu_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("⚽ តារាងកីឡា (Matches)", callback_data="menu:matches"),
                InlineKeyboardButton("🎯 ហ្គេមសំណួរ (Trivia)", callback_data="trivia:new"),
            ],
            [
                InlineKeyboardButton("🎮 មគ្គុទ្ទេសក៍ហ្គេម", callback_data="menu:guides"),
                InlineKeyboardButton("📊 ពិន្ទុរបស់ខ្ញុំ", callback_data="menu:score"),
            ],
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    score = context.user_data.get("score", 0)
    text = (
        f"សួស្តី {user.first_name}! 👋\n\n"
        "🏆 **Komsan Game Club**\n"
        "មជ្ឈមណ្ឌលតារាងប្រកួតកីឡា មគ្គុទ្ទេសក៍ហ្គេម និងហ្គេមសំណួរកំសាន្តនៅក្នុង Bot នេះ។\n\n"
        f"⭐ ពិន្ទុបច្ចុប្បន្នរបស់អ្នក: **{score}**"
    )
    if update.message:
        await update.message.reply_text(
            text, reply_markup=main_menu_markup(), parse_mode="Markdown"
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=main_menu_markup(), parse_mode="Markdown"
        )


async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu:home":
        await start(update, context)

    elif data == "menu:matches":
        markup = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League", callback_data="match:epl"),
                    InlineKeyboardButton("🇪🇺 Champions League", callback_data="match:ucl"),
                ],
                [InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(
            "⚽ **ជ្រើសរើសលីកកីឡាដើម្បីមើលតារាង និងស្ថិតិ:**",
            reply_markup=markup,
            parse_mode="Markdown",
        )

    elif data.startswith("match:"):
        key = data.split(":", 1)[1]
        markup = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("⬅️ ត្រឡប់ទៅជ្រើសរើសលីក", callback_data="menu:matches")],
                [InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(
            MATCHES.get(key, "មិនមានទិន្នន័យ"), reply_markup=markup, parse_mode="Markdown"
        )

    elif data == "menu:guides":
        markup = InlineKeyboardMarkup(
            [[InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")]]
        )
        await query.edit_message_text(
            GAME_GUIDES, reply_markup=markup, parse_mode="Markdown"
        )

    elif data == "menu:score":
        score = context.user_data.get("score", 0)
        markup = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🎯 លេងហ្គេមសំណួរ", callback_data="trivia:new")],
                [InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(
            f"📊 **ស្ថិតិពិន្ទុរបស់អ្នក**\n\nពិន្ទុសរុបបច្ចុប្បន្ន: **{score}** ពិន្ទុ",
            reply_markup=markup,
            parse_mode="Markdown",
        )

    elif data == "trivia:new":
        q_item = random.choice(TRIVIA_BANK)
        context.user_data["current_ans"] = q_item["ans"]
        rows = [
            [InlineKeyboardButton(opt, callback_data=f"trivia:ans:{opt}")]
            for opt in q_item["opts"]
        ]
        rows.append([InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")])
        await query.edit_message_text(
            f"🎯 **សំណួរកីឡា**\n\n{q_item['q']}",
            reply_markup=InlineKeyboardMarkup(rows),
            parse_mode="Markdown",
        )

    elif data.startswith("trivia:ans:"):
        picked = data.split(":", 2)[2]
        correct = context.user_data.get("current_ans")
        if picked == correct:
            context.user_data["score"] = context.user_data.get("score", 0) + 10
            msg = f"✅ **ត្រឹមត្រូវ!** (+10 ពិន្ទុ)\nចម្លើយគឺ: **{correct}**"
        else:
            msg = f"❌ **មិនទាន់ត្រឹមត្រូវទេ**\nចម្លើយត្រឹមត្រូវគឺ: **{correct}**"

        markup = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🔄 សំណួរបន្ទាប់", callback_data="trivia:new")],
                [InlineKeyboardButton("🏠 ទំព័រដើម", callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(msg, reply_markup=markup, parse_mode="Markdown")


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is not set.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(callbacks))
    logger.info("Bot running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
