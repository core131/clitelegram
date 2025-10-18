"""
Main Telegram Bot - ME-CLI Bot
"""
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)
from datetime import datetime
import config
from database import Database
from utils.api_client import MEAPIClient

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialize database and API client
db = Database(config.DATABASE_PATH)
api_client = MEAPIClient()

# Conversation states
(
    WAITING_API_KEY,
    WAITING_PHONE_NUMBER,
    WAITING_OTP,
    MAIN_MENU,
    PACKAGE_MENU
) = range(5)

# User data keys
USER_DATA_API_KEY = "api_key"
USER_DATA_PHONE = "phone_number"
USER_DATA_SUBSCRIBER_ID = "subscriber_id"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start command handler"""
    user = update.effective_user
    telegram_id = user.id
    
    # Check if user exists in database
    user_data = db.get_user(telegram_id)
    
    welcome_message = (
        f"👋 Selamat datang di *ME-CLI Bot*, {user.first_name}!\n\n"
        "Bot ini adalah versi Telegram dari ME-CLI untuk mengelola paket internet Anda.\n\n"
    )
    
    if user_data and user_data['api_key']:
        # User already has API key
        welcome_message += (
            "✅ Anda sudah terdaftar dengan API Key.\n\n"
            "Gunakan /menu untuk melihat menu utama atau /login untuk menambah/ganti akun."
        )
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
        return ConversationHandler.END
    else:
        # New user, need API key
        welcome_message += (
            "🔑 *Cara mendapatkan API Key:*\n"
            "1. Chat dengan bot Telegram [@fykxt\\_bot](https://t.me/fykxt_bot)\n"
            "2. Kirim pesan `/viewkey`\n"
            "3. Copy API Key yang diberikan\n\n"
            "Silakan kirim API Key Anda:"
        )
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
        return WAITING_API_KEY

async def receive_api_key(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive and save API key"""
    api_key = update.message.text.strip()
    telegram_id = update.effective_user.id
    
    # Validate API key (basic validation)
    if len(api_key) < 10:
        await update.message.reply_text(
            "❌ API Key tidak valid. Silakan coba lagi atau gunakan /cancel untuk membatalkan."
        )
        return WAITING_API_KEY
    
    # Save API key
    db.save_user(telegram_id, api_key)
    context.user_data[USER_DATA_API_KEY] = api_key
    
    await update.message.reply_text(
        "✅ API Key berhasil disimpan!\n\n"
        "Sekarang silakan login dengan nomor XL Anda.\n"
        "Gunakan /login untuk memulai proses login."
    )
    
    return ConversationHandler.END

async def login(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start login process"""
    telegram_id = update.effective_user.id
    
    # Check if user has API key
    user_data = db.get_user(telegram_id)
    if not user_data or not user_data['api_key']:
        await update.message.reply_text(
            "❌ Anda belum memiliki API Key.\n"
            "Gunakan /start untuk mendaftar terlebih dahulu."
        )
        return ConversationHandler.END
    
    context.user_data[USER_DATA_API_KEY] = user_data['api_key']
    
    await update.message.reply_text(
        "📱 *Login ke MyXL*\n\n"
        "Silakan masukkan nomor XL Anda (format: 6281234567890)\n\n"
        "Gunakan /cancel untuk membatalkan.",
        parse_mode='Markdown'
    )
    
    return WAITING_PHONE_NUMBER

async def receive_phone_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive phone number and request OTP"""
    phone_number = update.message.text.strip()
    
    # Validate phone number
    if not phone_number.startswith("628") or len(phone_number) < 10 or len(phone_number) > 14:
        await update.message.reply_text(
            "❌ Nomor tidak valid.\n"
            "Pastikan nomor diawali dengan '628' dan memiliki panjang 10-14 digit.\n\n"
            "Silakan coba lagi atau gunakan /cancel untuk membatalkan."
        )
        return WAITING_PHONE_NUMBER
    
    # Request OTP
    await update.message.reply_text("⏳ Mengirim OTP...")
    
    result = api_client.get_otp(phone_number)
    
    if not result['success']:
        await update.message.reply_text(
            f"❌ Gagal mengirim OTP: {result['message']}\n\n"
            "Silakan coba lagi atau gunakan /cancel untuk membatalkan."
        )
        return WAITING_PHONE_NUMBER
    
    # Save phone number and subscriber_id
    context.user_data[USER_DATA_PHONE] = phone_number
    context.user_data[USER_DATA_SUBSCRIBER_ID] = result['subscriber_id']
    
    await update.message.reply_text(
        "✅ OTP berhasil dikirim ke nomor Anda!\n\n"
        "Silakan masukkan kode OTP (6 digit):"
    )
    
    return WAITING_OTP

async def receive_otp(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receive OTP and complete login"""
    otp = update.message.text.strip()
    
    # Validate OTP
    if not otp.isdigit() or len(otp) != 6:
        await update.message.reply_text(
            "❌ OTP tidak valid. Harus 6 digit angka.\n\n"
            "Silakan coba lagi atau gunakan /cancel untuk membatalkan."
        )
        return WAITING_OTP
    
    api_key = context.user_data.get(USER_DATA_API_KEY)
    phone_number = context.user_data.get(USER_DATA_PHONE)
    telegram_id = update.effective_user.id
    
    await update.message.reply_text("⏳ Memverifikasi OTP...")
    
    # Submit OTP
    result = api_client.submit_otp(api_key, phone_number, otp)
    
    if not result['success']:
        await update.message.reply_text(
            f"❌ Gagal login: {result['message']}\n\n"
            "Silakan gunakan /login untuk mencoba lagi."
        )
        return ConversationHandler.END
    
    # Save session
    db.save_session(telegram_id, phone_number, result['tokens'])
    
    await update.message.reply_text(
        "✅ *Login berhasil!*\n\n"
        f"Nomor: {phone_number}\n\n"
        "Gunakan /menu untuk melihat menu utama.",
        parse_mode='Markdown'
    )
    
    # Clear user data
    context.user_data.clear()
    
    return ConversationHandler.END

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show main menu"""
    telegram_id = update.effective_user.id
    
    # Check if user is logged in
    user_data = db.get_user(telegram_id)
    if not user_data:
        await update.message.reply_text(
            "❌ Anda belum terdaftar. Gunakan /start untuk memulai."
        )
        return
    
    session = db.get_active_session(telegram_id)
    if not session:
        await update.message.reply_text(
            "❌ Anda belum login. Gunakan /login untuk login."
        )
        return
    
    # Get user info
    await update.message.reply_text("⏳ Mengambil informasi akun...")
    
    # Refresh token if needed
    tokens = {
        "access_token": session['access_token'],
        "refresh_token": session['refresh_token'],
        "id_token": session['id_token']
    }
    
    # Get balance
    balance_result = api_client.get_balance(user_data['api_key'], session['id_token'])
    
    # Get profile
    profile_result = api_client.get_profile(
        user_data['api_key'],
        session['access_token'],
        session['id_token']
    )
    
    if not balance_result['success'] or not profile_result['success']:
        await update.message.reply_text(
            "❌ Gagal mengambil informasi akun. Silakan coba /login lagi."
        )
        return
    
    balance = balance_result['balance']
    profile = profile_result['profile']
    
    # Format expired date
    expired_at_dt = datetime.fromtimestamp(balance['expired_at']).strftime("%Y-%m-%d")
    
    # Create menu message
    menu_text = (
        "═══════════════════════════\n"
        f"📱 *Nomor:* {session['phone_number']}\n"
        f"📊 *Type:* {profile.get('subscription_type', 'N/A')}\n"
        f"💰 *Pulsa:* Rp {balance['remaining']}\n"
        f"📅 *Aktif sampai:* {expired_at_dt}\n"
        "═══════════════════════════\n\n"
        "*Menu:*\n"
        "/info - Lihat info akun\n"
        "/packages - Lihat paket saya\n"
        "/accounts - Kelola akun\n"
        "/help - Bantuan\n"
    )
    
    await update.message.reply_text(menu_text, parse_mode='Markdown')

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show account info"""
    telegram_id = update.effective_user.id
    
    user_data = db.get_user(telegram_id)
    if not user_data:
        await update.message.reply_text("❌ Anda belum terdaftar. Gunakan /start untuk memulai.")
        return
    
    session = db.get_active_session(telegram_id)
    if not session:
        await update.message.reply_text("❌ Anda belum login. Gunakan /login untuk login.")
        return
    
    await update.message.reply_text("⏳ Mengambil informasi akun...")
    
    # Get balance
    balance_result = api_client.get_balance(user_data['api_key'], session['id_token'])
    
    # Get profile
    profile_result = api_client.get_profile(
        user_data['api_key'],
        session['access_token'],
        session['id_token']
    )
    
    if not balance_result['success'] or not profile_result['success']:
        await update.message.reply_text("❌ Gagal mengambil informasi akun.")
        return
    
    balance = balance_result['balance']
    profile = profile_result['profile']
    
    expired_at_dt = datetime.fromtimestamp(balance['expired_at']).strftime("%Y-%m-%d %H:%M:%S")
    
    info_text = (
        "📱 *Informasi Akun*\n\n"
        f"*Nomor:* {session['phone_number']}\n"
        f"*Subscriber ID:* {profile.get('subscriber_id', 'N/A')}\n"
        f"*Type:* {profile.get('subscription_type', 'N/A')}\n"
        f"*Pulsa:* Rp {balance['remaining']}\n"
        f"*Aktif sampai:* {expired_at_dt}\n"
    )
    
    await update.message.reply_text(info_text, parse_mode='Markdown')

async def accounts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show accounts management"""
    telegram_id = update.effective_user.id
    
    user_data = db.get_user(telegram_id)
    if not user_data:
        await update.message.reply_text("❌ Anda belum terdaftar. Gunakan /start untuk memulai.")
        return
    
    sessions = db.get_all_sessions(telegram_id)
    
    if not sessions:
        await update.message.reply_text(
            "📱 *Kelola Akun*\n\n"
            "Anda belum memiliki akun yang tersimpan.\n\n"
            "Gunakan /login untuk menambah akun.",
            parse_mode='Markdown'
        )
        return
    
    # Create keyboard
    keyboard = []
    for session in sessions:
        active_marker = "✅ " if session['is_active'] else ""
        button_text = f"{active_marker}{session['phone_number']}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"switch_{session['phone_number']}")])
    
    keyboard.append([InlineKeyboardButton("➕ Tambah Akun Baru", callback_data="add_account")])
    keyboard.append([InlineKeyboardButton("🗑 Hapus Akun Aktif", callback_data="delete_active")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    accounts_text = (
        "📱 *Kelola Akun*\n\n"
        "Pilih akun untuk beralih atau tambah akun baru:"
    )
    
    await update.message.reply_text(accounts_text, reply_markup=reply_markup, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    telegram_id = update.effective_user.id
    data = query.data
    
    if data.startswith("switch_"):
        phone_number = data.replace("switch_", "")
        db.set_active_session(telegram_id, phone_number)
        await query.edit_message_text(
            f"✅ Berhasil beralih ke akun {phone_number}\n\n"
            "Gunakan /menu untuk melihat menu utama."
        )
    
    elif data == "add_account":
        await query.edit_message_text(
            "➕ Untuk menambah akun baru, gunakan perintah /login"
        )
    
    elif data == "delete_active":
        session = db.get_active_session(telegram_id)
        if session:
            db.delete_session(telegram_id, session['phone_number'])
            await query.edit_message_text(
                f"🗑 Akun {session['phone_number']} berhasil dihapus.\n\n"
                "Gunakan /accounts untuk melihat akun lainnya."
            )
        else:
            await query.edit_message_text("❌ Tidak ada akun aktif untuk dihapus.")

async def packages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user packages"""
    telegram_id = update.effective_user.id
    
    user_data = db.get_user(telegram_id)
    if not user_data:
        await update.message.reply_text("❌ Anda belum terdaftar. Gunakan /start untuk memulai.")
        return
    
    session = db.get_active_session(telegram_id)
    if not session:
        await update.message.reply_text("❌ Anda belum login. Gunakan /login untuk login.")
        return
    
    await update.message.reply_text("⏳ Mengambil daftar paket...")
    
    tokens = {
        "access_token": session['access_token'],
        "refresh_token": session['refresh_token'],
        "id_token": session['id_token']
    }
    
    result = api_client.get_packages(user_data['api_key'], tokens)
    
    if not result['success']:
        await update.message.reply_text(f"❌ Gagal mengambil paket: {result.get('message', 'Unknown error')}")
        return
    
    packages_list = result.get('packages', [])
    
    if not packages_list:
        await update.message.reply_text("📦 Anda belum memiliki paket aktif.")
        return
    
    packages_text = "📦 *Paket Aktif Anda:*\n\n"
    
    for idx, pkg in enumerate(packages_list[:10], 1):  # Limit to 10 packages
        packages_text += f"{idx}. {pkg.get('name', 'Unknown')}\n"
        packages_text += f"   💰 Harga: Rp {pkg.get('price', 0)}\n"
        packages_text += f"   📅 Masa aktif: {pkg.get('validity', 'N/A')}\n\n"
    
    await update.message.reply_text(packages_text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    help_text = (
        "🤖 *ME-CLI Bot - Bantuan*\n\n"
        "*Perintah Utama:*\n"
        "/start - Mulai bot dan daftar\n"
        "/login - Login dengan nomor XL\n"
        "/menu - Tampilkan menu utama\n"
        "/info - Lihat informasi akun\n"
        "/packages - Lihat paket aktif\n"
        "/accounts - Kelola akun\n"
        "/help - Tampilkan bantuan\n"
        "/cancel - Batalkan operasi\n\n"
        "*Cara Penggunaan:*\n"
        "1. Gunakan /start untuk mendaftar dengan API Key\n"
        "2. Gunakan /login untuk login dengan nomor XL\n"
        "3. Masukkan OTP yang dikirim ke nomor Anda\n"
        "4. Gunakan /menu untuk mengakses fitur\n\n"
        "*Mendapatkan API Key:*\n"
        "Chat [@fykxt\\_bot](https://t.me/fykxt_bot) dan kirim `/viewkey`\n\n"
        "Untuk bantuan lebih lanjut, hubungi developer."
    )
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel current operation"""
    await update.message.reply_text(
        "❌ Operasi dibatalkan.\n\n"
        "Gunakan /menu untuk kembali ke menu utama."
    )
    context.user_data.clear()
    return ConversationHandler.END

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Terjadi kesalahan. Silakan coba lagi atau hubungi administrator."
        )

def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    
    # Conversation handler for registration
    registration_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            WAITING_API_KEY: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_api_key)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    # Conversation handler for login
    login_handler = ConversationHandler(
        entry_points=[CommandHandler("login", login)],
        states={
            WAITING_PHONE_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_phone_number)],
            WAITING_OTP: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_otp)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    # Add handlers
    application.add_handler(registration_handler)
    application.add_handler(login_handler)
    application.add_handler(CommandHandler("menu", menu))
    application.add_handler(CommandHandler("info", info))
    application.add_handler(CommandHandler("accounts", accounts))
    application.add_handler(CommandHandler("packages", packages))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("cancel", cancel))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start bot
    logger.info("Bot started...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()