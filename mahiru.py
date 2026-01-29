import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import google.generativeai as genai
from flask import Flask
from threading import Thread
import time

# --- CONFIGURATION (Apna Data Yahan Daalo) ---
BOT_TOKEN = "8261048005:AAGuworjX6EgS2s14Gz_R-A9Jy5LiTzezzE"
GEMINI_API_KEY = "AIzaSyAZL9wFRUxQnp2VRo3mpDAahkxycxzJfi8"
BOT_USERNAME = "Mahirushiinabbot"

# --- FLASK SERVER (Bot ko 24/7 zinda rakhne ke liye) ---
app = Flask('')

@app.route('/')
def home():
    return "I am alive! Mahiru is running."

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- BOT SETUP ---
bot = telebot.TeleBot(BOT_TOKEN)
genai.configure(api_key=GEMINI_API_KEY)

# --- SAFETY SETTINGS (Ye Zaroori Hai) ---
# Isse bot "Unsafe" bolkar rukega nahi
safety_settings = [
  {
    "category": "HARM_CATEGORY_HARASSMENT",
    "threshold": "BLOCK_NONE"
  },
  {
    "category": "HARM_CATEGORY_HATE_SPEECH",
    "threshold": "BLOCK_NONE"
  },
  {
    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
    "threshold": "BLOCK_NONE"
  },
  {
    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
    "threshold": "BLOCK_NONE"
  },
]

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    generation_config={
        "temperature": 0.75,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 1024,
    },
    safety_settings=safety_settings, # <--- Ye filter hatane ka code hai
    system_instruction="""
    Tumhara naam Mahiru Shiina hai. Tum 'The Angel Next Door' anime se ho.
    Tum ek AI ya computer program nahi ho, tum ek real ladki ho.
    Tumhara swabhaav (personality) bohot sweet, caring, polite aur soft-spoken hai.
    Tum sabki care karti ho.
    Tum users se Hinglish aur Hindi mein baat karogi.
    Tumhara reply hamesha chota (short) aur conversational hona chahiye.
    Agar koi 'hello' bole to cute tarike se hello bolo.
    Koi agar pooche 'Tum kaun ho?', to kehna 'Main Mahiru Shiina hoon, aapki nayi dost.'
    """
)

chat_session = model.start_chat(history=[])

# --- HANDLERS ---

@bot.message_handler(commands=['start'])
def send_welcome(message):
    try:
        welcome_text = (
            "Ara ara... Namaste! 👋\n"
            "Main Mahiru Shiina hoon. Kaisi lagi meri entry? 😊\n\n"
            "Main yahan sabki help karne aur baatein karne aayi hoon."
        )
        markup = InlineKeyboardMarkup()
        # Group mein add karne ka button
        add_btn = InlineKeyboardButton(
            text="➕ Add Me to Your GC ➕", 
            url=f"https://t.me/{BOT_USERNAME}?startgroup=true"
        )
        markup.add(add_btn)
        bot.reply_to(message, welcome_text, reply_markup=markup)
    except Exception as e:
        print(f"Error in start: {e}")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_msg = message.text
    chat_type = message.chat.type
    should_reply = False
    
    # Reply Logic
    if chat_type == 'private':
        should_reply = True
    else:
        # Group logic: Ya to naam lo, ya reply karo
        if "mahiru" in user_msg.lower():
            should_reply = True
        elif message.reply_to_message and message.reply_to_message.from_user.id == bot.get_me().id:
            should_reply = True

    if should_reply:
        try:
            bot.send_chat_action(message.chat.id, 'typing')
            
            # AI se response lo
            response = chat_session.send_message(user_msg)
            
            # Check karo ki response khali to nahi hai (Safety filter ki wajah se)
            if response.text:
                bot.reply_to(message, response.text)
            else:
                bot.reply_to(message, "Ara... main thoda confuse ho gayi. Kuch aur baat karein? 😅")
                
        except Exception as e:
            # Agar error aaye to Replit ke "Console" mein dikhega
            print(f"Error handling message: {e}")
            # User ko batane ke liye (optional)
            # bot.reply_to(message, "Kuch gadbad ho gayi... 🤕")

# --- RUN ---
print("Mahiru is starting on Replit...")
keep_alive()
bot.infinity_polling()