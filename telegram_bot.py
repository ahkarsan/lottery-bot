import logging
import random
import json
import os

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Bot Token and Website URL
BOT_TOKEN = "7542732680:AAEH-7urx8NNW0U-jdKWruhFIGjSkF3CCCA"
WEBSITE_URL = "https://www.6win584.com/#/home/AllLotteryGames/WinTrx?id=4"

# User data persistence (for Martingale strategy)
USER_DATA_FILE = "user_data.json"
user_betting_data = {}

def load_user_data():
    global user_betting_data
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, "r") as f:
            user_betting_data = json.load(f)
    else:
        user_betting_data = {}

def save_user_data():
    with open(USER_DATA_FILE, "w") as f:
        json.dump(user_betting_data, f)

# Martingale strategy
def get_martingale_bet(user_id):
    user_id_str = str(user_id)
    if user_id_str not in user_betting_data:
        user_betting_data[user_id_str] = {"round": 1}
    
    current_round = user_betting_data[user_id_str]["round"]
    bet_amount = 100 * (2**(current_round - 1))
    return current_round, bet_amount

def reset_martingale_bet(user_id):
    user_id_str = str(user_id)
    user_betting_data[user_id_str] = {"round": 1}
    save_user_data()

def increment_martingale_round(user_id):
    user_id_str = str(user_id)
    if user_id_str not in user_betting_data:
        user_betting_data[user_id_str] = {"round": 2}
    else:
        user_betting_data[user_id_str]["round"] += 1
    save_user_data()

# Commands
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("🎯 ခန့်မှန်းချက် ထုတ်ရန်", callback_data="predict_initial")],
        [InlineKeyboardButton("🍀 ကံထူးဂဏန်း ထုတ်ရန်", callback_data="generate_numbers")],
        [InlineKeyboardButton("💰 WinTrx ဝယ်ယူရန်", url=WEBSITE_URL)],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_html(
        f"မင်္ဂလာပါ {user.mention_html()}! 🎰\n\n"
        f"<b>6Lottery WinTrx Bot</b> မှ ကြိုဆိုပါသည်။\n\n"
        f"✅ အကြီး/အသေး ခန့်မှန်းချက်\n"
        f"✅ ဆတိုးဗျူဟာ (100 ကနေ အလိုအလျောက် ဆတိုး)\n"
        f"✅ WinTrx game တိုက်ရိုက် ဝယ်ယူနိုင်\n\n"
        f"အောက်ပါ ခလုတ်များကို နှိပ်၍ စတင်ပါ။",
        reply_markup=reply_markup,
    )

async def predict_lottery(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query:
        await query.answer()

    prediction = random.choice(["အကြီး", "အသေး"])
    user_id = update.effective_user.id
    current_round, bet_amount = get_martingale_bet(user_id)

    if prediction == "အကြီး":
        emoji = "🔴"
    else:
        emoji = "🔵"

    message_text = (
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>ခန့်မှန်းချက်</b>: {emoji} <b>{prediction}</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 <b>ဆတိုးဗျူဟာ</b> (Martingale)\n"
        f"📍 အလှည့်: {current_round}\n"
        f"💵 ထိုးငွေ: <b>{bet_amount:,}</b>\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"ရလဒ်ထွက်ပြီးရင် အောက်မှာ ရွေးပါ 👇"
    )

    keyboard = [
        [
            InlineKeyboardButton("✅ အနိုင်ရ", callback_data="bet_won"),
            InlineKeyboardButton("❌ ရှုံး", callback_data="bet_lost"),
        ],
        [InlineKeyboardButton("💰 WinTrx ဝယ်ယူရန်", url=WEBSITE_URL)],
        [InlineKeyboardButton("🍀 ကံထူးဂဏန်း ထုတ်ရန်", callback_data="generate_numbers")],
        [InlineKeyboardButton("🏠 ပင်မစာမျက်နှာ", callback_data="home")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if query:
        await query.edit_message_text(text=message_text, reply_markup=reply_markup, parse_mode="HTML")
    else:
        await update.message.reply_html(text=message_text, reply_markup=reply_markup)

async def generate_lucky_numbers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    lucky_numbers = sorted(random.sample(range(0, 10), 5))
    numbers_str = "  ".join(map(str, lucky_numbers))
    
    message_text = (
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🍀 <b>ကံထူးဂဏန်းများ</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🎲 {numbers_str}\n\n"
        f"ဒီဂဏန်းတွေနဲ့ ကံစမ်းကြည့်ပါ! 🙏"
    )

    keyboard = [
        [InlineKeyboardButton("🎯 ခန့်မှန်းချက် ထုတ်ရန်", callback_data="predict_initial")],
        [InlineKeyboardButton("🍀 ဂဏန်းအသစ် ထုတ်ရန်", callback_data="generate_numbers")],
        [InlineKeyboardButton("💰 WinTrx ဝယ်ယူရန်", url=WEBSITE_URL)],
        [InlineKeyboardButton("🏠 ပင်မစာမျက်နှာ", callback_data="home")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=message_text, reply_markup=reply_markup, parse_mode="HTML")

async def handle_bet_result(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user_id = update.effective_user.id
    
    if query.data == "bet_won":
        reset_martingale_bet(user_id)
    elif query.data == "bet_lost":
        increment_martingale_round(user_id)
    
    # After handling the bet result, show the next prediction automatically
    await predict_lottery(update, context)

async def home(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("🎯 ခန့်မှန်းချက် ထုတ်ရန်", callback_data="predict_initial")],
        [InlineKeyboardButton("🍀 ကံထူးဂဏန်း ထုတ်ရန်", callback_data="generate_numbers")],
        [InlineKeyboardButton("💰 WinTrx ဝယ်ယူရန်", url=WEBSITE_URL)],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        text=(
            f"🎰 <b>6Lottery WinTrx Bot</b>\n\n"
            f"✅ အကြီး/အသေး ခန့်မှန်းချက်\n"
            f"✅ ဆတိုးဗျူဟာ (100 ကနေ အလိုအလျောက် ဆတိုး)\n"
            f"✅ WinTrx game တိုက်ရိုက် ဝယ်ယူနိုင်\n\n"
            f"အောက်ပါ ခလုတ်များကို နှိပ်၍ စတင်ပါ။"
        ),
        reply_markup=reply_markup,
        parse_mode="HTML"
    )

def main() -> None:
    load_user_data()
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(predict_lottery, pattern="^predict_initial$"))
    application.add_handler(CallbackQueryHandler(generate_lucky_numbers, pattern="^generate_numbers$"))
    application.add_handler(CallbackQueryHandler(handle_bet_result, pattern="^bet_won$|^bet_lost$"))
    application.add_handler(CallbackQueryHandler(home, pattern="^home$"))

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
