import telebot # библиотека telebot
from config import token # импорт токена
import re
import time

bot = telebot.TeleBot(token) 

user_warnings = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Я бот-администратор. Доступные команды:\n"
                         "/start - показать это сообщение\n"
                         "/ban - забанить пользователя (в ответ на сообщение)\n"
                         "/warn - выдать предупреждение\n"
                         "/warns - посмотреть предупреждения\n"
                         "/mute - ограничить отправку сообщений\n"
                         "/unban - разбанить пользователя\n"
                         "/info - информация о пользователе")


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

@bot.message_handler(commands=['unban'])
def unban_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        try:
            bot.unban_chat_member(chat_id, user_id)
            bot.reply_to(message, "Пользователь разбанен.")
        except Exception as e:
            bot.reply_to(message, f"Ошибка: {e}")
    else:
        bot.reply_to(message, "Используйте команду в ответ на сообщение пользователя.")

@bot.message_handler(commands=['warn'])
def warn_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        user_status = bot.get_chat_member(chat_id, user_id).status
        
        if user_status in ['administrator', 'creator']:
            bot.reply_to(message, "Нельзя выдать предупреждение администратору.")
            return
        
        # Создаем уникальный ключ для пользователя в чате
        warn_key = f"{chat_id}_{user_id}"
        
        if warn_key not in user_warnings:
            user_warnings[warn_key] = 0
        
        user_warnings[warn_key] += 1
        warns_count = user_warnings[warn_key]
        
        username = message.reply_to_message.from_user.username
        warn_message = f"⚠️ Пользователю {'@' + username if username else 'пользователю'} выдано предупреждение ({warns_count}/3)"
        
        if warns_count >= 3:
            try:
                bot.ban_chat_member(chat_id, user_id)
                warn_message += "\n🚫 Пользователь забанен за превышение лимита предупреждений!"
                del user_warnings[warn_key]  # Очищаем варны после бана
            except Exception as e:
                warn_message += f"\nОшибка при бане: {e}"
        
        bot.reply_to(message, warn_message)
    else:
        bot.reply_to(message, "Используйте команду в ответ на сообщение пользователя.")

@bot.message_handler(commands=['warns'])
def show_warns(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        warn_key = f"{chat_id}_{user_id}"
        
        warns_count = user_warnings.get(warn_key, 0)
        username = message.reply_to_message.from_user.username
        bot.reply_to(message, f"{'@' + username if username else 'Пользователь'} имеет {warns_count}/3 предупреждений")
    else:
        bot.reply_to(message, "Используйте команду в ответ на сообщение пользователя.")


@bot.message_handler(commands=['mute'])
def mute_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        user_status = bot.get_chat_member(chat_id, user_id).status
        
        if user_status in ['administrator', 'creator']:
            bot.reply_to(message, "Нельзя замутить администратора.")
            return
        
        # Мут на 1 час (3600 секунд)
        until_date = int(time.time()) + 3600
        try:
            bot.restrict_chat_member(chat_id, user_id, until_date=until_date, can_send_messages=False)
            username = message.reply_to_message.from_user.username
            bot.reply_to(message, f"{'@' + username if username else 'Пользователь'} заглушен на 1 час.")
        except Exception as e:
            bot.reply_to(message, f"Ошибка: {e}")
    else:
        bot.reply_to(message, "Используйте команду в ответ на сообщение пользователя.")

@bot.message_handler(commands=['info'])
def user_info(message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        info_text = f"👤 Информация о пользователе:\n"
        info_text += f"ID: {user.id}\n"
        info_text += f"Имя: {user.first_name}\n"
        if user.last_name:
            info_text += f"Фамилия: {user.last_name}\n"
        if user.username:
            info_text += f"Username: @{user.username}\n"
        info_text += f"Язык: {user.language_code or 'Не указан'}"
        
        bot.reply_to(message, info_text)
    else:
        bot.reply_to(message, "Используйте команду в ответ на сообщение пользователя.")

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    new_members = message.new_chat_members
    for member in new_members:
        welcome_text = f"🎉 Добро пожаловать, {member.first_name}!"
        if member.username:
            welcome_text += f" (@{member.username})"
        welcome_text += "\n\nПожалуйста, ознакомьтесь с правилами чата."
        bot.send_message(message.chat.id, welcome_text)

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
