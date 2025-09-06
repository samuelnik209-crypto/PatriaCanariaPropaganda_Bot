from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters, ConversationHandler
)

# Stati della conversazione
NICKNAME_UTENTE, NICKNAME_TESSERATO, USERNAME_TELEGRAM, CONFERMA = range(4)

# Inserisci qui il tuo Telegram User ID numerico (non l'username)
ADMIN_ID = 8030914400  # <---- Sostituisci con il tuo User ID

# Inserisci qui il token del tuo bot Telegram
TOKEN = "8480493275:AAHWHI7BKFH5ks0g3PVgPpz9BW8nbs5gsFI"  # <---- Sostituisci con il token del tuo bot

# Messaggio iniziale con pulsante
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("Inizia il modulo 📝", callback_data="start_form")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 Benvenuto! Vuoi iniziare il modulo di tesseramento?",
        reply_markup=reply_markup
    )

# Avvio del modulo quando si clicca il pulsante
async def start_form_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("1️⃣ Qual è il *tuo nickname*?", parse_mode="Markdown")
    return NICKNAME_UTENTE

# Raccolta del nickname dell'utente
async def nickname_utente(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["nickname_utente"] = update.message.text
    await update.message.reply_text("2️⃣ Qual è il *nickname del tesserato*?")
    return NICKNAME_TESSERATO

# Raccolta del nickname del tesserato
async def nickname_tesserato(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["nickname_tesserato"] = update.message.text
    await update.message.reply_text("3️⃣ Qual è l'*@username Telegram del tesserato*?")
    return USERNAME_TELEGRAM

# Raccolta dell'username Telegram e mostra conferma
async def username_telegram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["username_telegram"] = update.message.text

    dati = context.user_data
    conferma_testo = (
        "Conferma i Dati Inseriti:\n"
        f"Tuo Nickname: {dati['nickname_utente']}\n"
        f"Nickname del tesserato: {dati['nickname_tesserato']}\n"
        f"Username Telegram Del tesserato: {dati['username_telegram']}\n\n"
        "Confermi?"
    )
    keyboard = [
        [
            InlineKeyboardButton("Sì ✅", callback_data="confirm_yes"),
            InlineKeyboardButton("No ❌", callback_data="confirm_no")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(conferma_testo, reply_markup=reply_markup)
    return CONFERMA

# Gestione conferma o annullamento
async def conferma(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "confirm_yes":
        dati = context.user_data
        # Invio dati all'admin
        admin_message = (
            "🆕 Nuovo modulo di tesseramento ricevuto:\n\n"
            f"Tuo Nickname: {dati['nickname_utente']}\n"
            f"Nickname del tesserato: {dati['nickname_tesserato']}\n"
            f"Username Telegram Del tesserato: {dati['username_telegram']}"
        )
        await context.bot.send_message(chat_id=ADMIN_ID, text=admin_message)

        await query.edit_message_text("Registrazione Completata! Il tuo invito verrà processato a breve! 🎉")
        return ConversationHandler.END

    elif query.data == "confirm_no":
        await query.edit_message_text("❌ Operazione annullata. Puoi ricominciare quando vuoi con /start.")
        return ConversationHandler.END

# Annullamento del modulo
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Modulo annullato.")
    return ConversationHandler.END

# Avvio del bot
if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_form_callback, pattern="start_form")],
        states={
            NICKNAME_UTENTE: [MessageHandler(filters.TEXT & ~filters.COMMAND, nickname_utente)],
            NICKNAME_TESSERATO: [MessageHandler(filters.TEXT & ~filters.COMMAND, nickname_tesserato)],
            USERNAME_TELEGRAM: [MessageHandler(filters.TEXT & ~filters.COMMAND, username_telegram)],
            CONFERMA: [CallbackQueryHandler(conferma, pattern="confirm_.*")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)

    print("🤖 Bot in esecuzione...")
    app.run_polling()
