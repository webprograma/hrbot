from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
import logging
import os

logging.basicConfig(level=logging.INFO)

# Holatlar
ASK_NAME, ASK_PHONE, ASK_PHOTO, ASK_FAMILY, ASK_AGE, ASK_LANG, ASK_EXPERIENCE, ASK_SHIFT, CONFIRM = range(9)

# Admin ID
ADMIN_CHAT_ID = 6951429761  # <-- o'zingizning Telegram ID

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salom! Smartworld jamoasiga ariza topshirish uchun kichik anketa to‘ldiramiz. "
        "Bu atigi 1 daqiqa vaqt oladi 💼\n\n"
        "Boshlash uchun pastdagi tugmani bosing 👇",
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("Boshlash")]], resize_keyboard=True)
    )

# Ism so'raladi
async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✍️ Ismingizni yozing:", reply_markup=ReplyKeyboardRemove())
    return ASK_NAME

async def ask_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    button = [[KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)]]
    await update.message.reply_text("📱 Telefon raqamingizni yuboring 👇", reply_markup=ReplyKeyboardMarkup(button, resize_keyboard=True))
    return ASK_PHONE

async def ask_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    if contact:
        context.user_data["phone"] = contact.phone_number
    else:
        context.user_data["phone"] = update.message.text
    await update.message.reply_text("📸 Iltimos, rasm yuboring (selfi ham bo‘ladi).", reply_markup=ReplyKeyboardRemove())
    return ASK_PHOTO

async def ask_family(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_file = await update.message.photo[-1].get_file()
    photo_path = f"user_{update.effective_user.id}.jpg"
    await photo_file.download_to_drive(photo_path)
    context.user_data["photo_path"] = photo_path

    keyboard = [[KeyboardButton("Turmush qurganman"), KeyboardButton("Turmush qurmaganman")]]
    await update.message.reply_text("💍 Oilaviy holatingizni tanlang:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return ASK_FAMILY

async def ask_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["family"] = update.message.text
    keyboard = [[KeyboardButton("18-22"), KeyboardButton("23-26")], [KeyboardButton("27-30"), KeyboardButton("30+")]]
    await update.message.reply_text("🕐 Yosh oralig‘ingiz:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return ASK_AGE

async def ask_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["age"] = update.message.text
    keyboard = [[KeyboardButton("Rus+Uzbek"), KeyboardButton("Faqat Uzbek"), KeyboardButton("Faqat Rus")]]
    await update.message.reply_text("🌐 Til bilimingiz:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return ASK_LANG

async def ask_experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["language"] = update.message.text
    keyboard = [[KeyboardButton("Tajriba bor"), KeyboardButton("Tajriba yo'q")]]
    await update.message.reply_text("💼 Sotuv tajribangiz bormi?", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return ASK_EXPERIENCE

async def ask_shift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["experience"] = update.message.text
    keyboard = [[KeyboardButton("09:00-18:00"), KeyboardButton("12:00-21:00"), KeyboardButton("Ikkalasi ham bo'ladi")]]
    await update.message.reply_text("🕓 Sizga qaysi smena qulay?", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return ASK_SHIFT

async def finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["shift"] = update.message.text
    data = context.user_data

    # Matn tayyorlash
    caption = (
        f"📝 *Yangi ariza!*\n\n"
        f"👤 Ism: {data['name']}\n"
        f"📱 Tel: {data['phone']}\n"
        f"💍 Oilaviy holati: {data['family']}\n"
        f"🕐 Yosh: {data['age']}\n"
        f"🌐 Til: {data['language']}\n"
        f"💼 Tajriba: {data['experience']}\n"
        f"🕓 Smena: {data['shift']}\n"
    )

    # Rasm va matn bir xabar sifatida admin'ga yuborish
    with open(data["photo_path"], "rb") as photo:
        await context.bot.send_photo(
            chat_id=ADMIN_CHAT_ID,
            photo=photo,
            caption=caption,
            parse_mode="Markdown"
        )

    await update.message.reply_text("✅ Arizangiz yuborildi! Tez orada bog‘lanamiz 🌿", reply_markup=ReplyKeyboardRemove())

    # Faylni o'chirish
    if os.path.exists(data["photo_path"]):
        os.remove(data["photo_path"])

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Ariza bekor qilindi.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def main():
    TOKEN = "8502557213:AAGH81QcJvWn2Bd7MK92LorL3nk29SLWxHg"
    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start), MessageHandler(filters.Regex("^Boshlash$"), ask_name)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_phone)],
            ASK_PHONE: [MessageHandler(filters.CONTACT | (filters.TEXT & ~filters.COMMAND), ask_photo)],
            ASK_PHOTO: [MessageHandler(filters.PHOTO, ask_family)],
            ASK_FAMILY: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_age)],
            ASK_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_language)],
            ASK_LANG: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_experience)],
            ASK_EXPERIENCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_shift)],
            ASK_SHIFT: [MessageHandler(filters.TEXT & ~filters.COMMAND, finish)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
