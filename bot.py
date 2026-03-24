from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import sqlite3
import time

BOT_TOKEN = "8751979943:AAGBJUWw5QtrLEs5Dmt4eB7_T3DA2TvMXn4"

# Database
conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    credits INTEGER DEFAULT 0,
    last_earn INTEGER DEFAULT 0
)
""")
conn.commit()

# Keyboard
keyboard = [
    ["Guild Glory", "8 Level ID"],
    ["Profile", "Credit"],
    ["Contact Owner"]
]

markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def add_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users VALUES (?,0,0)", (user_id,))
        conn.commit()

def get_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    return cursor.fetchone()

def get_credit(user_id):
    cursor.execute("SELECT credits FROM users WHERE user_id=?", (user_id,))
    return cursor.fetchone()[0]

def add_credit(user_id):
    now = int(time.time())
    cursor.execute("""
    UPDATE users 
    SET credits = credits + 1, last_earn=?
    WHERE user_id=?
    """, (now, user_id))
    conn.commit()

def can_earn(user_id):
    user = get_user(user_id)
    last = user[2]

    if time.time() - last < 86400:
        return False, int(86400 - (time.time() - last))

    return True, 0

def use_credit(user_id):
    credits = get_credit(user_id)
    if credits > 0:
        cursor.execute("UPDATE users SET credits = credits - 1 WHERE user_id=?", (user_id,))
        conn.commit()
        return True
    return False

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    add_user(user_id)

    await update.message.reply_text("Welcome 👇", reply_markup=markup)

# HANDLE
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    add_user(user_id)

    if text == "Earn Credit":
    allowed, wait = can_earn(user_id)

    if not allowed:
        h = wait // 3600
        m = (wait % 3600) // 60
        await update.message.reply_text(f"❌ Try again in {h}h {m}m")
        return

    # TEMP LINK (we replace later)
    # Updated link
   link = f"https://javascript-yearly-journal-mart.trycloudflare.com/verify?   uid={user_id}"

    await update.message.reply_text(
        f"🔗 Click this link to earn credit:\n{link}\n\n"
        "After completing, you will get 1 credit."
    )

    elif text == "Guild Glory":
        if use_credit(user_id):
            await update.message.reply_text("✅ Access granted to Guild Glory")
        else:
            await update.message.reply_text("❌ You need 1 credit")

    elif text == "Credit":
        c = get_credit(user_id)
        await update.message.reply_text(f"💰 Your Credit: {c}")
        
    elif text == "8 Level ID":
        await update.message.reply_text(
            "8 Level ID service coming soon."

    elif text == "Profile":
        await update.message.reply_text(f"👤 Your ID: {user_id}")

# MAIN
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT, handle))

    print("Bot running...")
    app.run_polling()

main()