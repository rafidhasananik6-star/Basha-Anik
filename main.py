import os
import threading
from flask import Flask
import telebot
from openai import OpenAI

# 1. Fetch Environment Variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

if not BOT_TOKEN or not HF_TOKEN:
    raise ValueError("Missing BOT_TOKEN or HF_TOKEN in environment variables.")

# 2. Initialize Telegram Bot and Flask App
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# 3. Initialize OpenAI Client for Hugging Face Router
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# 4. Handle Incoming Telegram Messages
@bot.message_handler(func=lambda message: True)
def handle_chat(message):
    try:
        # Show "typing..." status in Telegram while waiting for the API
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Call the Hugging Face API using the OpenAI library format
        response = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {
                    "role": "user",
                    "content": message.text,
                }
            ],
        )
        
        # Extract the reply and send it back to the user
        bot_reply = response.choices[0].message.content
        bot.reply_to(message, bot_reply)
        
    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Sorry, I encountered an error while processing your request.")

# 5. Create a simple Flask route to keep Render happy
@app.route('/')
def home():
    return "Telegram Bot is running smoothly!"

# 6. Run Telegram bot polling in a background thread
def run_bot():
    bot.infinity_polling()

if __name__ == "__main__":
    # Start the bot thread
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Start the Flask web server (Render dynamically assigns a port via the PORT env var)
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
