import telebot # библиотека telebot
from config import token # импорт токена
import re

bot = telebot.TeleBot(token) 

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Я бот для бана.")

@bot.message_handler(commands=['ban'])
def ban_user(message):
    if message.reply_to_message: #проверка на то, что эта команда была вызвана в ответ на сообщение 
        chat_id = message.chat.id # сохранение id чата
         # сохранение id и статуса пользователя, отправившего сообщение
        user_id = message.reply_to_message.from_user.id
        user_status = bot.get_chat_member(chat_id, user_id).status 
         # проверка пользователя
        if user_status == 'administrator' or user_status == 'creator':
            bot.reply_to(message, "Невозможно забанить администратора.")
        else:
            bot.ban_chat_member(chat_id, user_id) # пользователь с user_id будет забанен в чате с chat_id
            bot.reply_to(message, f"Пользователь @{message.reply_to_message.from_user.username} был забанен.")
    else:
        bot.reply_to(message, "Эта команда должна быть использована в ответ на сообщение пользователя, которого вы хотите забанить.")

@bot.message_handler(func=lambda message: True)
def check_messages(message):
    # Пропускаем сообщения от администраторов и создателей
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_status = bot.get_chat_member(chat_id, user_id).status
    
    if user_status in ['administrator', 'creator']:
        return
    
    # Проверяем текст сообщения на наличие ссылок
    text = message.text or message.caption or ""
    
    # Регулярное выражение для поиска ссылок
    url_pattern = r'https?://[^\s]+|www\.[^\s]+|t\.me/[^\s]+'
    
    if re.search(url_pattern, text, re.IGNORECASE):
        try:
            # Баним пользователя
            bot.ban_chat_member(chat_id, user_id)
            
            # Удаляем сообщение со ссылкой
            bot.delete_message(chat_id, message.message_id)
            
            # Отправляем уведомление
            warning_text = f"⚠️ Пользователь @{message.from_user.username} был забанен за отправку ссылки!"
            bot.send_message(chat_id, warning_text)
            
        except Exception as e:
            print(f"Ошибка при бане пользователя: {e}")

bot.infinity_polling(none_stop=True)
