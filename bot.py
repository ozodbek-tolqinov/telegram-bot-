import logging
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import sqlite3
from collections import defaultdict
from aiogram.dispatcher.middlewares.base import BaseMiddleware
# from aiogram.dispatcher.middlewares import CancelHandler

API_TOKEN = '8375972076:AAHO9aZwHiZC89ap4zlzuxSdE_g9wsQ0EiY'
ADMIN_ID = 7756464667
CHANNEL_ID = -1002881092066
CHANNEL_USERNAME = '@IELTSGenie'

logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Database setup
conn = sqlite3.connect('database.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_message_id INTEGER,
    link TEXT
)''')

# Add table for message groups
cursor.execute('''CREATE TABLE IF NOT EXISTS message_groups (
    group_id INTEGER PRIMARY KEY AUTOINCREMENT,
    link TEXT
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS group_messages (
    group_id INTEGER,
    channel_message_id INTEGER,
    FOREIGN KEY(group_id) REFERENCES message_groups(group_id)
)''')

# Add user language preference table
cursor.execute('''CREATE TABLE IF NOT EXISTS user_languages (
    user_id INTEGER PRIMARY KEY,
    language TEXT
)''')

# Add table to track channel subscribers
cursor.execute('''CREATE TABLE IF NOT EXISTS channel_subscribers (
    user_id INTEGER PRIMARY KEY,
    is_subscribed INTEGER DEFAULT 0
)''')

# Majburiy obuna kanallari/guruhlarini saqlash uchun jadval
cursor.execute('''CREATE TABLE IF NOT EXISTS mandatory_channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    info TEXT
)''')
conn.commit()

# Temporary storage for admin messages before saving
admin_message_groups = defaultdict(list)

# Language texts
LANGUAGES = {
    'en': {
        'welcome': "Hello! Please choose your language:",
        'language_set': "Language set to English",
        'start': "Hello! This bot allows you to manage messages.",
        'invalid_link': "Invalid link format.",
        'message_not_found': "Message not found.",
        'failed_to_get': "Failed to get the message. An error occurred.",
        'admin_welcome': "Welcome to admin panel!",
        'send_message': "Send the message (text, video, file or other type).",
        'message_sent': "Message sent to channel and saved. Link:",
        'cant_send': "You can't send this type of message to the channel.",
        'no_permission': "You don't have permission to send this message.",
        'change_language': "Please choose your preferred language:",
        'language_changed': "Language successfully changed to {language}",
        'join_channel': "Please subscribe to the channels to use the bot!",
        'check_subscription': "Please verify you've joined the channel by clicking the button below:",
        'not_subscribed': "You must be a member of the channels to use the bot.",
        'subscribed': "Thank you for joining! You can now use the bot.",
        'save_group': "💾 Save Messages",
        'group_saved': "Messages saved as a group. Link:",
        'add_more': "➕ Add More Messages",
        'cancel_group': "❌ Cancel Group",
        'group_canceled': "Message group canceled.",
        'send_or_save': "Send another message or save the group:",
        'group_instructions': "You can now send multiple messages. After sending all messages, click 'Save Messages' to save them as a group.",
        'individual_links': "Individual message links:",
        'done_button': "✅ Done",
        'start_saving': "Please send the messages you want to save. Send ✅ when done.",
        'message_saved': "Message saved ✅ (send more or ✅ to finish)",
        'no_messages': "No messages saved."
    },
    'uz': {
        'welcome': "Salom! Iltimos, tilni tanlang:",
        'language_set': "Til O'zbekcha bo'ldi",
        'start': "Salom! Bu bot orqali xabarlarni boshqarishingiz mumkin.",
        'invalid_link': "Noto'g'ri formatdagi link.",
        'message_not_found': "Xabar topilmadi.",
        'failed_to_get': "Xabarni olib bo'lmadi. Xatolik yuz berdi.",
        'admin_welcome': "Admin panelga xush kelibsiz!",
        'send_message': "Xabarni yuboring (matn, video, fayl yoki boshqa turdagi).",
        'message_sent': "Xabar kanalga yuborildi va saqlandi. Link:",
        'cant_send': "Bu turdagi xabarni kanalga jo'natib bo'lmaydi.",
        'no_permission': "Siz bu xabarni yubora olmaysiz.",
        'change_language': "Iltimos, o'zingizga qulay tilni tanlang:",
        'language_changed': "Til muvaffaqiyatli o'zgartirildi: {language}",
        'join_channel': "Iltimos, botdan foydalanish uchun kanallarga a'zo bo'ling!",
        'check_subscription': "Quyidagi tugmani bosib kanalga a'zo ekanligingizni tasdiqlang:",
        'not_subscribed': "Botdan foydalanish uchun kanallarga a'zo bo'lishingiz kerak.",
        'subscribed': "A'zo bo'lganingiz uchun rahmat! Endi botdan foydalanishingiz mumkin.",
        'save_group': "💾 Xabarlarni Saqlash",
        'group_saved': "Xabarlar guruh sifatida saqlandi. Link:",
        'add_more': "➕ Yana Xabar Qo'shish",
        'cancel_group': "❌ Guruhni Bekor Qilish",
        'group_canceled': "Xabarlar guruhi bekor qilindi.",
        'send_or_save': "Yana xabar yuboring yoki guruhni saqlang:",
        'group_instructions': "Endi siz bir nechta xabar yuborishingiz mumkin. Barcha xabarlarni yuborgach, 'Xabarlarni Saqlash' tugmasini bosib ularni guruh sifatida saqlashingiz mumkin.",
        'individual_links': "Alohida xabar linklari:",
        'done_button': "✅ Tayyor",
        'start_saving': "Iltimos, saqlamoqchi bo'lgan xabarlaringizni yuboring. Tayyor bo'lganda ✅ tugmasini bosing.",
        'message_saved': "Xabar saqlandi ✅ (yana yuboring yoki ✅ tugmasini bosing)",
        'no_messages': "Hech qanday xabar saqlanmadi."
    },
    'ru': {
        'welcome': "Привет! Пожалуйста, выберите язык:",
        'language_set': "Язык изменен на Русский",
        'start': "Привет! Этот бот позволяет управлять сообщениями.",
        'invalid_link': "Неверный формат ссылки.",
        'message_not_found': "Сообщение не найдено.",
        'failed_to_get': "Не удалось получить сообщение. Произошла ошибка.",
        'admin_welcome': "Добро пожаловать в панель администратора!",
        'send_message': "Отправьте сообщение (текст, видео, файл или другой тип).",
        'message_sent': "Сообщение отправлено в канал и сохранено. Ссылка:",
        'cant_send': "Этот тип сообщения нельзя отправить в канал.",
        'no_permission': "У вас нет разрешения на отправку этого сообщения.",
        'change_language': "Пожалуйста, выберите предпочитаемый язык:",
        'language_changed': "Язык успешно изменен на {language}",
        'join_channel': "Пожалуйста, подпишитесь на каналы, чтобы использовать бота!",
        'check_subscription': "Пожалуйста, подтвердите подписку на канал, нажав кнопку ниже:",
        'not_subscribed': "Для использования бота вы должны быть участником каналов.",
        'subscribed': "Спасибо за подписку! Теперь вы можете использовать бота.",
        'save_group': "💾 Сохранить Сообщения",
        'group_saved': "Сообщения сохранены как группа. Ссылка:",
        'add_more': "➕ Добавить Ещё",
        'cancel_group': "❌ Отменить Группу",
        'group_canceled': "Группа сообщений отменена.",
        'send_or_save': "Отправьте еще сообщение или сохраните группу:",
        'group_instructions': "Теперь вы можете отправить несколько сообщений. После отправки всех сообщений нажмите 'Сохранить Сообщения', чтобы сохранить их как группу.",
        'individual_links': "Ссылки на отдельные сообщения:",
        'done_button': "✅ Готово",
        'start_saving': "Пожалуйста, отправьте сообщения, которые вы хотите сохранить. Отправьте ✅ когда закончите.",
        'message_saved': "Сообщение сохранено ✅ (отправьте еще или ✅ когда закончите)",
        'no_messages': "Нет сохраненных сообщений."
    }
}

# Language names for display
LANGUAGE_NAMES = {
    'en': "English 🇬🇧",
    'uz': "O'zbekcha 🇺🇿",
    'ru': "Русский 🇷🇺"
}

# Language selection keyboard
def get_language_keyboard():
    keyboard = [
        [KeyboardButton(text="🇬🇧 English"), KeyboardButton(text="🇺🇿 O'zbekcha"), KeyboardButton(text="🇷🇺 Русский")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Subscription check keyboard (inline) - fix for aiogram v3
def get_subscription_keyboard(lang):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=LANGUAGES[lang]['check_subscription'], url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
            [InlineKeyboardButton(text="✅ I've Joined", callback_data="check_subscription")]
        ]
    )
    return keyboard

# Get group action keyboard
def get_group_action_keyboard(lang):
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton(LANGUAGES[lang]['save_group'], callback_data="save_group"),
        InlineKeyboardButton(LANGUAGES[lang]['add_more'], callback_data="add_more"),
        InlineKeyboardButton(LANGUAGES[lang]['cancel_group'], callback_data="cancel_group")
    )
    return keyboard

# Admin panel tugmalari
def get_admin_panel_keyboard(lang):
    keyboard = [
        [KeyboardButton(text="📝 Xabar qo'shish"), KeyboardButton(text="➕ Kanal yoki guruh qo'shish")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Admin panelda kanal/guruh qo'shish/o'chirish tugmalari
def get_channel_manage_keyboard(lang):
    keyboard = [
        [KeyboardButton(text="➕ Kanal/guruh qo'shish"), KeyboardButton(text="➖ Kanal/guruh o'chirish")],
        [KeyboardButton(text="⬅️ Orqaga")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Kanal/guruh o'chirish uchun ro'yxat klaviaturasi
def get_channel_delete_keyboard():
    cursor.execute("SELECT id, info FROM mandatory_channels")
    rows = cursor.fetchall()
    keyboard = [[KeyboardButton(text=f"O'chirish: {row[1]}")] for row in rows]
    keyboard.append([KeyboardButton(text="⬅️ Orqaga")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Get user language
async def get_user_language(user_id):
    cursor.execute("SELECT language FROM user_languages WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    return result[0] if result else 'en'  # Default to English if not set

# Check if user is subscdone_buttonribed to channel
async def check_channel_subscription(user_id):
    try:
        # Check if user is admin (admin bypasses subscription check)
        if user_id == ADMIN_ID:
            return True
            
        # Check database cache first
        cursor.execute("SELECT is_subscribed FROM channel_subscribers WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        if result and result[0] == 1:
            return True
            
        # Check actual subscription status
        chat_member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if chat_member.status in ['member', 'administrator', 'creator']:
            # Update database cache
            cursor.execute("INSERT OR REPLACE INTO channel_subscribers (user_id, is_subscribed) VALUES (?, ?)", 
                          (user_id, 1))
            conn.commit()
            return True
        return False
    except Exception as e:
        logging.error(f"Error checking subscription: {e}")
        return False

# Majburiy obuna kanallari uchun inline tugmalar (aiogram v3 style)
def get_mandatory_channels_keyboard():
    cursor.execute("SELECT info FROM mandatory_channels")
    channels = cursor.fetchall()
    inline_keyboard = []
    for channel in channels:
        channel_info = channel[0]
        if channel_info.startswith("@"):
            url = f"https://t.me/{channel_info[1:]}"
        elif channel_info.startswith("https://t.me/"):
            url = channel_info
        else:
            url = None
        if url:
            inline_keyboard.append([InlineKeyboardButton(text=channel_info, url=url)])
        else:
            inline_keyboard.append([InlineKeyboardButton(text=channel_info, url="https://t.me/IELTSGenie")])
    inline_keyboard.append([InlineKeyboardButton(text="✅ Obuna bo'ldim", callback_data="check_subscription")])
    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        message = event if isinstance(event, types.Message) else None
        callback_query = event if isinstance(event, types.CallbackQuery) else None

        if message:
            if message.text in ["🇬🇧 English", "🇺🇿 O'zbekcha", "🇷🇺 Русский"]:
                return await handler(event, data)
            user_id = message.from_user.id
            lang = await get_user_language(user_id)
            not_subscribed = await check_all_mandatory_subscriptions(user_id)
            if not_subscribed:
                text = LANGUAGES[lang]['join_channel']
                await message.answer(text, reply_markup=get_mandatory_channels_keyboard())
                return
        elif callback_query:
            user_id = callback_query.from_user.id
            lang = await get_user_language(user_id)
            if callback_query.data == "check_subscription":
                not_subscribed = await check_all_mandatory_subscriptions(user_id)
                if not not_subscribed:
                    await callback_query.answer(LANGUAGES[lang]['subscribed'])
                    await callback_query.message.delete()
                    await start_command(callback_query.message)
                else:
                    await callback_query.answer(LANGUAGES[lang]['not_subscribed'], show_alert=True)
                    # Xatolikni oldini olish uchun reply_markup ni faqat o'zgarganida yangilang
                    # Faqat yangi xabar yuborish
                    await callback_query.message.answer(LANGUAGES[lang]['join_channel'], reply_markup=get_mandatory_channels_keyboard())
                return
        return await handler(event, data)

dp.message.middleware(SubscriptionMiddleware())
dp.callback_query.middleware(SubscriptionMiddleware())

# /start command
@dp.message(F.text.startswith('/start'))
async def start_command(message: types.Message):
    user_id = message.from_user.id
    cursor.execute("SELECT language FROM user_languages WHERE user_id = ?", (user_id,))
    lang_row = cursor.fetchone()
    if not lang_row:
        # Foydalanuvchi til tanlamagan bo'lsa, til tanlashni so'raymiz
        await message.answer(LANGUAGES['uz']['welcome'], reply_markup=get_language_keyboard())
        return
    lang = lang_row[0]
    # Til tanlangan bo'lsa, majburiy obunani tekshiramiz
    not_subscribed = await check_all_mandatory_subscriptions(user_id)
    if not_subscribed:
        text = LANGUAGES[lang]['join_channel']
        await message.answer(text, reply_markup=get_mandatory_channels_keyboard())
        return
    # ...existing code for /start (link orqali xabar yoki oddiy start)...
    if len(message.text.split()) > 1:
        link_id = message.text.split()[1]
        
        # Check if it's a group link
        if link_id.startswith('group_'):
            try:
                group_id = int(link_id.split('_')[1])
            except (ValueError, IndexError):
                await message.answer(LANGUAGES[lang]['invalid_link'])
                return

            logging.info(f"User {user_id} requested message group with group_id={group_id}.")
            
            # Get all messages in the group
            cursor.execute("SELECT gm.channel_message_id FROM group_messages gm JOIN message_groups mg ON gm.group_id = mg.group_id WHERE mg.group_id = ?", (group_id,))
            group_messages = cursor.fetchall()
            
            if group_messages:
                for msg_id in group_messages:
                    try:
                        await bot.copy_message(chat_id=message.chat.id, from_chat_id=CHANNEL_ID, message_id=msg_id[0])
                    except Exception as e:
                        logging.error(f"Failed to get group message {msg_id[0]}: {e}")
                        await message.answer(LANGUAGES[lang]['failed_to_get'])
            else:
                logging.warning(f"Message group not found: group_id={group_id}")
                await message.answer(LANGUAGES[lang]['message_not_found'])
        else:
            # Single message link
            try:
                link_id = int(link_id)
            except ValueError:
                await message.answer(LANGUAGES[lang]['invalid_link'])
                return

            logging.info(f"User {user_id} requested message with link_id={link_id}.")
            
            cursor.execute("SELECT channel_message_id FROM messages WHERE channel_message_id = ?", (link_id,))
            message_data = cursor.fetchone()
            
            if message_data:
                logging.info(f"Message found: channel_message_id={message_data[0]}")
                try:
                    await bot.copy_message(chat_id=message.chat.id, from_chat_id=CHANNEL_ID, message_id=message_data[0])
                except Exception as e:
                    logging.error(f"Failed to get message: {e}")
                    await message.answer(LANGUAGES[lang]['failed_to_get'])
            else:
                logging.warning(f"Message not found: link_id={link_id}")
                await message.answer(LANGUAGES[lang]['message_not_found'])
    else:
        await message.answer(LANGUAGES[lang]['start'])

# Handle subscription check callback
@dp.callback_query(F.data == 'check_subscription')
async def check_subscription_callback(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = await get_user_language(user_id)
    
    is_subscribed = await check_channel_subscription(user_id)
    if is_subscribed:
        await callback_query.answer(LANGUAGES[lang]['subscribed'])
        await callback_query.message.delete()
        
        # Send start message again
        await start_command(callback_query.message)
    else:
        await callback_query.answer(LANGUAGES[lang]['not_subscribed'], show_alert=True)

# /lang command - allows changing language
@dp.message(F.text.startswith('/lang'))
async def change_language_command(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    await message.answer(LANGUAGES[lang]['change_language'], reply_markup=get_language_keyboard())

# Til tanlashdan keyin majburiy obuna so'raladi
@dp.message(F.text.in_(["🇬🇧 English", "🇺🇿 O'zbekcha", "🇷🇺 Русский"]))
async def set_language(message: types.Message):
    user_id = message.from_user.id
    if message.text == "🇬🇧 English":
        language = 'en'
        language_name = LANGUAGE_NAMES['en']
    elif message.text == "🇺🇿 O'zbekcha":
        language = 'uz'
        language_name = LANGUAGE_NAMES['uz']
    elif message.text == "🇷🇺 Русский":
        language = 'ru'
        language_name = LANGUAGE_NAMES['ru']
    else:
        language = 'en'
        language_name = LANGUAGE_NAMES['en']
    cursor.execute("INSERT OR REPLACE INTO user_languages (user_id, language) VALUES (?, ?)", (user_id, language))
    conn.commit()
    current_lang = await get_user_language(user_id)
    confirmation_message = LANGUAGES[current_lang]['language_changed'].format(language=language_name)
    await message.answer(confirmation_message, reply_markup=types.ReplyKeyboardRemove())
    # Til tanlangandan keyin majburiy obuna so'raladi
    not_subscribed = await check_all_mandatory_subscriptions(user_id)
    if not_subscribed:
        text = LANGUAGES[current_lang]['join_channel']
        await message.answer(text, reply_markup=get_mandatory_channels_keyboard())
        return
    await message.answer(LANGUAGES[current_lang]['start'])

# Admin panel
@dp.message(F.text.startswith('/admin'))
async def admin_command(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        await message.answer("Admin panel:", reply_markup=get_admin_panel_keyboard(lang))

# Admin panel tugmasi handlerini o'zgartiring
@dp.message(F.text == "➕ Kanal yoki guruh qo'shish")
async def admin_channel_manage(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        await message.answer("Kanal/guruhni boshqarish:", reply_markup=get_channel_manage_keyboard(lang))

# Xabar qo'shish tugmasi handler
@dp.message(F.text == "📝 Xabar qo'shish")
async def admin_add_message(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        # Xabar qo'shish rejimini boshlaymiz
        admin_message_groups[message.from_user.id] = []
        await message.answer(LANGUAGES[lang]['start_saving'], reply_markup=types.ReplyKeyboardRemove())

# Kanal/guruh qo'shish tugmasi
@dp.message(F.text == "➕ Kanal/guruh qo'shish")
async def admin_add_channel(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        admin_add_channel_mode[message.from_user.id] = True
        await message.answer("Qo'shmoqchi bo'lgan kanal yoki guruh username yoki ID ni yuboring (masalan: @kanal_username yoki -1001234567890):", reply_markup=types.ReplyKeyboardRemove())

# Kanal/guruh o'chirish tugmasi
@dp.message(F.text == "➖ Kanal/guruh o'chirish")
async def admin_delete_channel_mode(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        admin_delete_channel_mode[message.from_user.id] = True
        await message.answer("O'chirmoqchi bo'lgan kanal/guruhni tanlang:", reply_markup=get_channel_delete_keyboard())

# Orqaga tugmasi
@dp.message(F.text == "⬅️ Orqaga")
async def admin_back_to_panel(message: types.Message):
    lang = await get_user_language(message.from_user.id)
    if message.from_user.id == ADMIN_ID:
        admin_add_channel_mode[message.from_user.id] = False
        admin_delete_channel_mode[message.from_user.id] = False
        # Xabar qo'shish rejimini ham to'xtatamiz
        admin_message_groups.pop(message.from_user.id, None)
        await message.answer("Admin panel:", reply_markup=get_admin_panel_keyboard(lang))

# Kanal/guruh qo'shish va o'chirish uchun flaglar
admin_add_channel_mode = {}
admin_delete_channel_mode = {}

# Kanal/guruh qo'shish va o'chirish handler
@dp.message()
async def handle_message(message: types.Message):
    lang = await get_user_language(message.from_user.id)

    # Check if it's a language selection message first
    if message.text in ["🇬🇧 English", "🇺🇿 O'zbekcha", "🇷🇺 Русский"]:
        return

    if message.from_user.id == ADMIN_ID:
        # Kanal/guruh qo'shish rejimi
        if admin_add_channel_mode.get(message.from_user.id):
            cursor.execute("INSERT INTO mandatory_channels (info) VALUES (?)", (message.text,))
            conn.commit()
            admin_add_channel_mode[message.from_user.id] = False
            await message.answer("Kanal yoki guruh qo'shildi.", reply_markup=get_channel_manage_keyboard(lang))
            return

        # Kanal/guruh o'chirish rejimi
        if admin_delete_channel_mode.get(message.from_user.id):
            if message.text.startswith("O'chirish: "):
                info = message.text.replace("O'chirish: ", "")
                cursor.execute("DELETE FROM mandatory_channels WHERE info = ?", (info,))
                conn.commit()
                await message.answer(f"{info} o'chirildi.", reply_markup=get_channel_manage_keyboard(lang))
            admin_delete_channel_mode[message.from_user.id] = False
            return

        # Xabar qo'shish rejimi: faqat admin_message_groups mavjud bo'lsa va done tugmasi bosilmagan bo'lsa
        if message.from_user.id in admin_message_groups:
            # Agar done tugmasi bosilgan bo'lsa, xabarlarni qabul qilishni to'xtatamiz va linkni avtomatik yuboramiz
            if message.text in [LANGUAGES['en']['done_button'], LANGUAGES['uz']['done_button'], LANGUAGES['ru']['done_button']]:
                messages = admin_message_groups.get(message.from_user.id, [])
                bot_info = await bot.get_me()
                if not messages:
                    await message.answer(LANGUAGES[lang]['no_messages'])
                elif len(messages) == 1:
                    msg_id = messages[0]
                    link = f"https://t.me/{bot_info.username}?start={msg_id}"
                    cursor.execute("INSERT OR IGNORE INTO messages (channel_message_id, link) VALUES (?, ?)", (msg_id, link))
                    conn.commit()
                    await message.answer(f"{LANGUAGES[lang]['message_sent']} {link}")
                else:
                    cursor.execute("INSERT INTO message_groups (link) VALUES (?)", (f"https://t.me/{bot_info.username}?start=group_{len(messages)}",))
                    group_id = cursor.lastrowid
                    for msg_id in messages:
                        cursor.execute("INSERT INTO group_messages (group_id, channel_message_id) VALUES (?, ?)", (group_id, msg_id))
                    group_link = f"https://t.me/{bot_info.username}?start=group_{group_id}"
                    response_message = f"{LANGUAGES[lang]['group_saved']}\n\n"
                    response_message += f"📦 Guruh linki: {group_link}\n\n"
                    response_message += f"📌 {LANGUAGES[lang]['individual_links']}\n"
                    for idx, msg_id in enumerate(messages, start=1):
                        individual_link = f"https://t.me/{bot_info.username}?start={msg_id}"
                        cursor.execute("INSERT OR IGNORE INTO messages (channel_message_id, link) VALUES (?, ?)", (msg_id, individual_link))
                        response_message += f"- {idx}-xabar: {individual_link}\n"
                    conn.commit()
                    await message.answer(response_message)
                # Xabarlarni qabul qilish rejimini to'xtatamiz
                admin_message_groups.pop(message.from_user.id, None)
                return
            # Xabarlarni qabul qilish va saqlash
            try:
                sent_message = None
                if message.text:
                    sent_message = await bot.send_message(CHANNEL_ID, message.text)
                elif message.photo:
                    sent_message = await bot.send_photo(CHANNEL_ID, photo=message.photo[-1].file_id, caption=message.caption)
                elif message.video:
                    sent_message = await bot.send_video(CHANNEL_ID, video=message.video.file_id, caption=message.caption)
                elif message.document:
                    sent_message = await bot.send_document(CHANNEL_ID, document=message.document.file_id, caption=message.caption)
                else:
                    await message.answer(LANGUAGES[lang]['cant_send'])
                    return

                if sent_message:
                    admin_message_groups[message.from_user.id].append(sent_message.message_id)
                    done_button = LANGUAGES[lang]['done_button']
                    reply_markup = ReplyKeyboardMarkup(
                        keyboard=[[KeyboardButton(text=done_button)]],
                        resize_keyboard=True,
                        one_time_keyboard=True
                    )
                    await message.answer(LANGUAGES[lang]['message_saved'], reply_markup=reply_markup)
            except Exception as e:
                logging.error(f"Error sending message: {e}")
                await message.answer(LANGUAGES[lang]['cant_send'])
        else:
            pass
    else:
        await message.answer(LANGUAGES[lang]['no_permission'])

# ✅ Done tugmasi handler
@dp.message(F.text.in_([LANGUAGES['en']['done_button'], LANGUAGES['uz']['done_button'], LANGUAGES['ru']['done_button']]))
async def finish_saving(message: types.Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)

    # Faqat admin va xabar qo'shish rejimida ishlasin
    if user_id != ADMIN_ID:
        await message.answer(LANGUAGES[lang]['no_permission'])
        return

    # Xabarlarni olish: agar admin_message_groups allaqachon pop qilingan bo'lsa, uni oldindan saqlab qo'yamiz
    messages = admin_message_groups.get(user_id, [])
    # Agar xabarlar yo'q bo'lsa, link yuborilmaydi
    if not messages:
        await message.answer(LANGUAGES[lang]['no_messages'])
        return

    bot_info = await bot.get_me()

    # Linklarni yuborish
    if len(messages) == 1:
        msg_id = messages[0]
        link = f"https://t.me/{bot_info.username}?start={msg_id}"
        cursor.execute("INSERT OR IGNORE INTO messages (channel_message_id, link) VALUES (?, ?)", (msg_id, link))
        conn.commit()
        await message.answer(f"{LANGUAGES[lang]['message_sent']} {link}")
    else:
        cursor.execute("INSERT INTO message_groups (link) VALUES (?)", (f"https://t.me/{bot_info.username}?start=group_{len(messages)}",))
        group_id = cursor.lastrowid
        for msg_id in messages:
            cursor.execute("INSERT INTO group_messages (group_id, channel_message_id) VALUES (?, ?)", (group_id, msg_id))
        group_link = f"https://t.me/{bot_info.username}?start=group_{group_id}"
        response_message = f"{LANGUAGES[lang]['group_saved']}\n\n"
        response_message += f"📦 Guruh linki: {group_link}\n\n"
        response_message += f"📌 {LANGUAGES[lang]['individual_links']}\n"
        for idx, msg_id in enumerate(messages, start=1):
            individual_link = f"https://t.me/{bot_info.username}?start={msg_id}"
            cursor.execute("INSERT OR IGNORE INTO messages (channel_message_id, link) VALUES (?, ?)", (msg_id, individual_link))
            response_message += f"- {idx}-xabar: {individual_link}\n"
        conn.commit()
        await message.answer(response_message)

    # Xabarlarni qabul qilish rejimini to'xtatamiz
    admin_message_groups.pop(user_id, None)

# Majburiy obuna tekshiruvi (foydalanuvchi uchun)
async def check_all_mandatory_subscriptions(user_id):
    cursor.execute("SELECT info FROM mandatory_channels")
    channels = cursor.fetchall()
    not_subscribed = []
    for channel in channels:
        channel_info = channel[0]
        try:
            chat_member = await bot.get_chat_member(chat_id=channel_info, user_id=user_id)
            if chat_member.status not in ['member', 'administrator', 'creator']:
                not_subscribed.append(channel_info)
        except Exception:
            not_subscribed.append(channel_info)
    return not_subscribed

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())