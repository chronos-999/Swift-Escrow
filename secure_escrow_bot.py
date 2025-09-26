import os
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, filters, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
BTC_ADDRESS = os.getenv("BTC_ADDRESS")
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL")
ADMIN_ID = os.getenv("ADMIN_ID")

AMOUNT, DESCRIPTION, XMR_ADDRESS = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🤝 Welcome to SwiftEscrow Bot!\n\n"
        "Use the commands below to get started:\n"
        "/howitworks – Learn how escrow works\n"
        "/placeorder – Create a new order\n"
        "/coinswap – Swap BTC to XMR\n"
        "/contactus – Get support"
    )
    await update.message.reply_text(text)

async def howitworks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔎 How it works:\n"
        "1. Buyer creates an order and sends BTC to escrow.\n"
        "2. Seller delivers the product/service.\n"
        "3. Buyer confirms & funds are released.\n"
        "Escrow keeps both sides safe."
    )

async def contactus(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"📩 Contact us: {CONTACT_EMAIL}")

async def placeorder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("💰 Enter the BTC amount for your order:")
    return AMOUNT

async def order_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["amount"] = update.message.text
    await update.message.reply_text("📝 Enter a description for the order:")
    return DESCRIPTION

async def order_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["description"] = update.message.text
    amount = context.user_data["amount"]
    description = context.user_data["description"]

    text = (
        f"✅ Order Created\n\n"
        f"Buyer: @{update.effective_user.username}\n"
        f"Description: {description}\n"
        f"Amount: {amount} BTC\n\n"
        f"💳 Please send payment to:\n{BTC_ADDRESS}\n\n"
        f"⏳ Status: Awaiting confirmation"
    )
    await update.message.reply_text(text)
    return ConversationHandler.END

async def coinswap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔄 Enter the BTC amount you want to swap to XMR:")
    return AMOUNT

async def swap_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["amount"] = update.message.text
    await update.message.reply_text("🏷️ Enter your Monero (XMR) address:")
    return XMR_ADDRESS

async def swap_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    amount = context.user_data["amount"]
    xmr_address = update.message.text

    text = (
        f"✅ CoinSwap Initiated\n\n"
        f"Amount: {amount} BTC → XMR\n"
        f"XMR Address: {xmr_address}\n\n"
        f"💳 Send {amount} BTC to:\n{BTC_ADDRESS}\n\n"
        f"⏳ Status: Awaiting confirmation"
    )
    await update.message.reply_text(text)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Operation cancelled.")
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("howitworks", howitworks))
    app.add_handler(CommandHandler("contactus", contactus))

    place_conv = ConversationHandler(
        entry_points=[CommandHandler("placeorder", placeorder)],
        states={
            AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_amount)],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_description)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    app.add_handler(place_conv)

    swap_conv = ConversationHandler(
        entry_points=[CommandHandler("coinswap", coinswap)],
        states={
            AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, swap_amount)],
            XMR_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, swap_address)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    app.add_handler(swap_conv)

    app.run_polling()

if __name__ == "__main__":
    main()
