from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def admin_main_menu():
    kb = [
        [KeyboardButton(text="🏠 Bosh sahifaga qaytish")],
        [KeyboardButton(text="➕ Telefon qo‘shish"), KeyboardButton(text="📥 Buyurtmalar")],
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="🚫 Blacklist")],
        [KeyboardButton(text="👥 Mijozlar"), KeyboardButton(text="📉 Qarzdorliklar")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def order_manage_kb(order_id):
    kb = [
        [InlineKeyboardButton(text="✅ IMEI kiritish va Tasdiqlash", callback_data=f"imei_start_{order_id}"),
         InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_{order_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def condition_kb():
    kb = [
        [KeyboardButton(text="Yangi"), KeyboardButton(text="Ishlatilgan")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def skip_kb():
    kb = [
        [KeyboardButton(text="🗑 Rasmsiz qoldirish")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
