import telebot
from telebot import types
import os
from datetime import datetime

# --- НАСТРОЙКИ ---
API_TOKEN = '8532585335:AAF9RoHFDJ7hs5o_d43W8uj12plTyfoUaBY' 
GROUP_ID = -1003988913763 
USERS_FILE = "users.txt" 
ADMIN_ID = 6755490074 

bot = telebot.TeleBot(API_TOKEN)

# --- ФУНКЦИИ СИСТЕМЫ ---
def add_user(user_id):
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f: pass
    
    with open(USERS_FILE, 'r') as f:
        users_data = f.read().splitlines()
    
    exists = False
    for line in users_data:
        if line.startswith(str(user_id)):
            exists = True
            break
            
    if not exists:
        date_now = datetime.now().strftime("%d.%m.%Y")
        with open(USERS_FILE, 'a') as f:
            f.write(f"{user_id}|{date_now}\n")

def get_user_reg_date(user_id):
    if not os.path.exists(USERS_FILE):
        return datetime.now().strftime("%d.%m.%Y")
    with open(USERS_FILE, 'r') as f:
        for line in f:
            if line.startswith(str(user_id)):
                parts = line.split('|')
                return parts[1] if len(parts) > 1 else datetime.now().strftime("%d.%m.%Y")
    return datetime.now().strftime("%d.%m.%Y")

def get_users_count():
    if not os.path.exists(USERS_FILE):
        return 0
    with open(USERS_FILE, 'r') as f:
        return len([line for line in f.read().splitlines() if line.strip()])

# --- КЛАВИАТУРА ---
def create_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_profile = types.KeyboardButton("Профиль")
    btn_news = types.KeyboardButton("Новости")
    btn_about = types.KeyboardButton("О боте")
    btn_idea = types.KeyboardButton("Идея")
    btn_help = types.KeyboardButton("Помощь")
    markup.add(btn_profile, btn_news, btn_about, btn_idea, btn_help)
    return markup

# --- ОБРАБОТЧИКИ ---

@bot.message_handler(commands=['start'])
def send_welcome(message):
    add_user(message.chat.id)
    welcome_text = "Я — бот #саке, созданный разработчиком. Чем могу вам помочь?"
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "Профиль")
def handle_profile(message):
    user_id = message.from_user.id
    # ИСПРАВЛЕНО: Добавлен обязательный else
    raw_username = message.from_user.username if message.from_user.username else "не установлен"
    username = raw_username.replace("_", "\\_") 
    reg_date = get_user_reg_date(user_id)
    
    profile_text = (
        f"👤 *Ваш профиль #саке*\n"
        f"━━━━━━━━━━━━━━\n"
        f"🆔 *ID:* `{user_id}`\n"
        f"🔗 *Юзер:* {username}\n"
        f"📅 *Регистрация:* {reg_date}\n"
        f"━━━━━━━━━━━━━━"
    )
    bot.send_message(message.chat.id, profile_text, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "Новости")
def handle_news(message):
    news_text = (
        "📢 *Новости #саке:*\n\n"
        "✅ Beta 1.0 запущена\n"
        "✅ Исправлен профиль и помощь\n"
        "✅ Добавлен автоответчик\n\n"
        "🚀 *В БУДУЩЕМ:* реферальные ссылки"
    )
    bot.send_message(message.chat.id, news_text, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "Помощь")
def handle_help(message):
    help_text = (
        "❓ *Центр поддержки #саке*\n\n"
        "Воспользуйтесь кнопками ниже для навигации.\n"
        "Связаться с разработчиком: @sake\_qp"
    )
    bot.send_message(message.chat.id, help_text, parse_mode="Markdown", reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "О боте")
def handle_about(message):
    count = get_users_count()
    about_text = (f"🤖 Бот #саке\n👥 {count} пользователей\n\nЯ — бот #саке.")
    bot.send_message(message.chat.id, about_text)

@bot.message_handler(func=lambda message: message.text == "Идея")
def handle_idea_start(message):
    msg = bot.send_message(message.chat.id, "Напишите вашу идею:", reply_markup=types.ReplyKeyboardRemove())
    bot.register_next_step_handler(msg, process_idea_step)

def process_idea_step(message):
    try:
        bot.forward_message(GROUP_ID, message.chat.id, message.message_id)
        bot.send_message(message.chat.id, "✅ Идея отправлена!", reply_markup=create_main_keyboard())
    except:
        bot.send_message(message.chat.id, "❌ Ошибка отправки.", reply_markup=create_main_keyboard())

# --- АВТООТВЕТЧИК НА ЛИШНИЙ ТЕКСТ ---
@bot.message_handler(func=lambda message: True)
def handle_unknown_text(message):
    if message.chat.type == 'private':
        response = "Все что тебе нужно, есть на твоем экране, бессмысленно что-то писать"
        bot.reply_to(message, response)

if __name__ == "__main__":
    print("--- БОТ ЗАПУЩЕН ---")
    bot.infinity_polling(skip_pending=True)

