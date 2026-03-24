from flask import Flask, request
import sqlite3
import time
from telegram import Bot

app = Flask(__name__)

BOT_TOKEN = "8751979943:AAGBJUWw5QtrLEs5Dmt4eB7_T3DA2TvMXn4"

bot = Bot(token=BOT_TOKEN)

# DATABASE
conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

@app.route("/verify")
def verify():
    user_id = request.args.get("uid")

    if not user_id:
        return "Invalid request"

    # Check 24h limit
    cursor.execute("SELECT last_earn FROM users WHERE user_id=?", (user_id,))
    row = cursor.fetchone()

    if row:
        last = row[0]
        if time.time() - last < 86400:
            return "❌ You already earned today"

    # Give credit
    now = int(time.time())
    cursor.execute("""
    UPDATE users 
    SET credits = credits + 1, last_earn = ?
    WHERE user_id=?
    """, (now, user_id))
    conn.commit()

    # Send message to user
    try:
        bot.send_message(
            chat_id=user_id,
            text="✅ Verification Complete!\n🎉 You earned 1 credit"
        )
    except:
        pass

    return "✅ Success! Go back to Telegram"

app.run(host="0.0.0.0", port=5000)