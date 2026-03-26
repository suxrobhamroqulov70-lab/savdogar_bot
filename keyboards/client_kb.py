from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    kb = [
        [KeyboardButton(text="🏠 Bosh sahifaga qaytish")],
        [KeyboardButton(text="📱 Katalog"), KeyboardButton(text="💳 Muddatli to'lov")],
        [KeyboardButton(text="🔍 Qidiruv"), KeyboardButton(text="❤️ Sevimlilar")],
        [KeyboardButton(text="📞 Aloqa")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def phone_kb(phone_id):
    kb = [
        [InlineKeyboardButton(text="🛒 Sotib olish", callback_data=f"buy_{phone_id}")],
        [InlineKeyboardButton(text="💳 Muddatli to'lov", callback_data=f"installment_{phone_id}")],
        [InlineKeyboardButton(text="❤️ Sevimlilarga qo'shish", callback_data=f"fav_{phone_id}")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_models")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def catalog_menu():
    kb = [
        [KeyboardButton(text="Apple"), KeyboardButton(text="Samsung")],
        [KeyboardButton(text="Xiaomi"), KeyboardButton(text="Honor")],
        [KeyboardButton(text="Vivo")],
        [KeyboardButton(text="iPad va Tablar")],
        [KeyboardButton(text="🏠 Bosh sahifaga qaytish")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def brands_kb(brands):
    buttons = []
    for brand in brands:
        # Telegram callback_data limit is 64 bytes. brand_ + 50 chars is safe.
        safe_brand = brand[:50]
        buttons.append([InlineKeyboardButton(text=brand, callback_data=f"brand_{safe_brand}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def models_paginated_kb(brand, models, page=1, items_per_page=10):
    buttons = []
    
    # Calculate pagination
    total_pages = (len(models) + items_per_page - 1) // items_per_page
    start_idx = (page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    
    current_models = models[start_idx:end_idx]
    
    for model in current_models:
        safe_model = model[:50] # Increased limit
        buttons.append([InlineKeyboardButton(text=model, callback_data=f"model_{safe_model}")])
    
    # Navigation row
    nav_row = []
    if page > 1:
        nav_row.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"page_{brand}_{page-1}"))
    if page < total_pages:
        nav_row.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"page_{brand}_{page+1}"))
        
    if nav_row:
        buttons.append(nav_row)
        
    # We don't need "back to brands" because brands are now a ReplyKeyboard
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def delivery_kb():
    kb = [
        [InlineKeyboardButton(text="🚚 Yetkazib berish (Dastavka)", callback_data="delivery_yes")],
        [InlineKeyboardButton(text="🏠 Do'kondan olib ketish", callback_data="delivery_no")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def confirm_kb():
    kb = [
        [InlineKeyboardButton(text="✅ Ha, tasdiqlayman", callback_data="confirm_order"),
         InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_order")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def memory_kb():
    kb = [
        [InlineKeyboardButton(text="64 GB", callback_data="mem_64 GB"),
         InlineKeyboardButton(text="128 GB", callback_data="mem_128 GB")],
        [InlineKeyboardButton(text="256 GB", callback_data="mem_256 GB"),
         InlineKeyboardButton(text="512 GB", callback_data="mem_512 GB")],
        [InlineKeyboardButton(text="1 TB", callback_data="mem_1 TB"),
         InlineKeyboardButton(text="2 TB", callback_data="mem_2 TB")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def installment_months_kb():
    kb = [
        [InlineKeyboardButton(text="6 oy", callback_data="months_6"),
         InlineKeyboardButton(text="12 oy", callback_data="months_12")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def contact_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📲 Kontaktni yuborish", request_contact=True)]],
        resize_keyboard=True
    )
    
def variants_kb(variants):
    buttons = []
    for v in variants:
        text = f"{v['memory']} - {v['price']:,} so'm"
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"variant_{v['id']}")])
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_models")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def location_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]],
        resize_keyboard=True
    )
