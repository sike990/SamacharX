import logging
import os
from dotenv import load_dotenv
import json
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, CallbackQueryHandler
from database import ArticleDB

# CONFIG
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")  # from @BotFather
ADMIN_ID = int(os.getenv("TELEGRAM_ADMIN_ID", "0"))  # from @userinfobot

# Setup Logging (Crucial for debugging bots)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="🤖 AI News Commander Ready.\nUse /review to start approving articles.")

async def send_next_article(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fetches the next pending article and sends it as a card."""
    
    # 1. Initialize DB
    db = ArticleDB()
    
    # 2. Get ONE pending article (Status = 1)
    # ??? YOUR CODE HERE: Call your db method to get unprocessed items.
    # Note: You might need to update your DB class to support fetching just one, 
    # or just fetch all and take the first one [0].
    pending_articles = db.get_data(1) # REPLACE THIS with db call
    
    if not pending_articles:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="🎉 No more articles to review!")
        return

    article = pending_articles[0] 
    # Assuming article tuple is: (id, url, title, desc, time, llm_title, llm_desc, status)
    # CHECK YOUR DATABASE.PY TO BE SURE OF INDEXES!
    article_id = article[0]
    llm_title = article[5] # Adjust index if needed
    llm_desc = article[6]  # Adjust index if needed

    # 3. Create the Buttons (The Deck)
    # We embed the ID and Action into the button using JSON
    keyboard = [
        [
            InlineKeyboardButton("✅ Approve", callback_data=json.dumps({"action": "approve", "id": article_id})),
            InlineKeyboardButton("❌ Reject", callback_data=json.dumps({"action": "reject", "id": article_id})),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # 4. Send the Card
    message = f"<b>{llm_title}</b>\n\n{llm_desc}"
    await context.bot.send_message(chat_id=update.effective_chat.id, text=message, parse_mode="HTML", reply_markup=reply_markup)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the button clicks."""
    query = update.callback_query
    await query.answer() # Tells Telegram "I received the click" to stop the loading animation

    # 1. Parse the button data
    data = json.loads(query.data)
    action = data['action']
    article_id = data['id']
    
    db = ArticleDB()

    if action == "approve":
        # ??? YOUR CODE HERE:
        # 1. Update DB status to 2 (Approved)
        # 2. Edit the message text to say "✅ Approved: [Title]" (Remove buttons)
        db.update_status(article_id,2)#approved
        new_text = f"✅ Approved"
        await query.edit_message_text(text=new_text)
        
        # 3. Trigger the next card
        await send_next_article(update, context)

    elif action == "reject":
        # ??? YOUR CODE HERE:
        # 1. Update DB status to -1 (Rejected)
        # 2. Edit message to say "❌ Rejected"
        db.update_status(article_id,-1)
        new_text = f"❌ Rejected"
        await query.edit_message_text(text=new_text)

if __name__ == '__main__':
    async def main():
        application = ApplicationBuilder().token(TOKEN).build()
        
        application.add_handler(CommandHandler('start', start))
        application.add_handler(CommandHandler('review', send_next_article))
        application.add_handler(CallbackQueryHandler(button_handler))
        
        # Initialize and start application
        await application.initialize()
        await application.start()
        await application.updater.start_polling()
        
        print("Bot is running...")
        
        # Keep running until interrupted
        stop_signal = asyncio.Event()
        try:
            # Simple way to run forever
            await stop_signal.wait()
        except (KeyboardInterrupt, SystemExit):
            pass
        finally:
            print("Stopping...")
            await application.updater.stop()
            await application.stop()
            await application.shutdown()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass