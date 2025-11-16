from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters
import requests

BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
API_KEY = "YOUR_SMM_API_KEY"
API_URL = "https://yourpanel.com/api/v2"  # Change this

# -------------------- MAIN MENU --------------------
def start(update, context):
    keyboard = [
        [InlineKeyboardButton("📝 Create Order", callback_data="create_order")],
        [InlineKeyboardButton("📦 Order Status", callback_data="status")],
        [InlineKeyboardButton("💰 Check Balance", callback_data="balance")],
        [InlineKeyboardButton("📋 Services List", callback_data="services")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("Welcome to SMM Bot 👋", reply_markup=reply_markup)

# -------------------- BALANCE --------------------
def balance(update, context):
    query = update.callback_query
    query.answer()
    
    payload = {
        "key": API_KEY,
        "action": "balance"
    }
    try:
        r = requests.post(API_URL, data=payload).json()
        query.edit_message_text(f"💰 Balance: {r['balance']}\n💱 Currency: {r['currency']}")
    except:
        query.edit_message_text("❌ Error fetching balance.")

# -------------------- SERVICES LIST --------------------
def services(update, context):
    query = update.callback_query
    query.answer()

    payload = {
        "key": API_KEY,
        "action": "services"
    }
    r = requests.post(API_URL, data=payload).json()

    text = "📋 *Available Services:*\n\n"
    for i in r:
        text += f"➡ *{i['service']}*: {i['name']} - {i['rate']}/1000\n"

    query.edit_message_text(text, parse_mode="Markdown")

# -------------------- CREATE ORDER --------------------
def ask_service(update, context):
    query = update.callback_query
    query.answer()
    query.edit_message_text("Send service ID:")
    context.user_data["step"] = "service"

def ask_link(update, context):
    context.user_data["service"] = update.message.text
    update.message.reply_text("Send link:")
    context.user_data["step"] = "link"

def ask_quantity(update, context):
    context.user_data["link"] = update.message.text
    update.message.reply_text("Send quantity:")
    context.user_data["step"] = "quantity"

def create_order(update, context):
    service = context.user_data["service"]
    link = context.user_data["link"]
    quantity = update.message.text

    payload = {
        "key": API_KEY,
        "action": "add",
        "service": service,
        "link": link,
        "quantity": quantity
    }

    r = requests.post(API_URL, data=payload).json()
    update.message.reply_text(f"🟢 Order Created!\n📦 Order ID: {r['order']}")

# -------------------- ORDER STATUS --------------------
def check_status(update, context):
    query = update.callback_query
    query.answer()
    query.edit_message_text("Send order ID:")
    context.user_data["step"] = "order_status"

def handle_message(update, context):
    step = context.user_data.get("step")

    if step == "service":
        ask_link(update, context)

    elif step == "link":
        ask_quantity(update, context)

    elif step == "quantity":
        create_order(update, context)

    elif step == "order_status":
        order_id = update.message.text
        payload = {
            "key": API_KEY,
            "action": "status",
            "order": order_id
        }
        r = requests.post(API_URL, data=payload).json()
        update.message.reply_text(f"📦 Status: {r['status']}\nDone: {r.get('remains', 'N/A')}")

def button_click(update, context):
    data = update.callback_query.data
    if data == "balance":
        balance(update, context)
    elif data == "services":
        services(update, context)
    elif data == "create_order":
        ask_service(update, context)
    elif data == "status":
        check_status(update, context)

def main():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(button_click))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

    updater.start_polling()
    updater.idle()

main()
