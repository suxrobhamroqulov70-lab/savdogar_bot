from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from database.db_manager import db
from keyboards.client_kb import main_menu, contact_kb
from keyboards.admin_kb import admin_main_menu
from utils.states import Registration
from config import ADMINS

router = Router()

@router.message(F.text.in_([
    "🏠 Bosh sahifa", "🏠 Bosh sahifaga qaytish", "🏠 Mijoz menyusiga qaytish", "🏠 Mijoz menyusi",
    "📱 Katalog", "💳 Muddatli to'lov", "🔍 Qidiruv", "❤️ Sevimlilar", "📞 Aloqa",
    "➕ Telefon qo‘shish", "📥 Buyurtmalar", "📊 Statistika", "👥 Mijozlar", "🚫 Blacklist", "📉 Qarzdorliklar",
    "Apple", "Samsung", "Xiaomi", "Honor", "Vivo", "iPad va Tablar"
]))
async def go_home(message: Message, state: FSMContext):
    await state.clear()
    
    # Check for Brands
    if message.text in ["Apple", "Samsung", "Xiaomi", "Honor", "Vivo", "iPad va Tablar"]:
        from handlers.client import select_brand_message
        return await select_brand_message(message)
    
    # Check for Admin buttons
    if message.from_user.id in ADMINS:
        if message.text == "👥 Mijozlar":
            from handlers.admin import show_users
            return await show_users(message)
        elif message.text == "📥 Buyurtmalar":
            from handlers.admin import list_orders
            return await list_orders(message)
        elif message.text == "📊 Statistika":
            from handlers.admin import show_stats
            return await show_stats(message)
        elif message.text == "🚫 Blacklist":
            # Assuming there is a blacklist view, otherwise just home
            await message.answer("Blacklist bo'limi (Admin):", reply_markup=admin_main_menu())
            return
        elif message.text == "📉 Qarzdorliklar":
            from handlers.admin import export_installments_excel
            return await export_installments_excel(message)
        elif message.text == "➕ Telefon qo‘shish":
            from handlers.admin import start_add_phone
            return await start_add_phone(message, state)

    # Check for Client buttons (including for admins if they hit them)
    if "Katalog" in message.text:
        from handlers.client import show_catalog
        return await show_catalog(message)
    elif "Muddatli to" in message.text:
        from handlers.client import main_installment_info
        return await main_installment_info(message)
    elif "Qidiruv" in message.text:
        from handlers.client import start_search
        return await start_search(message)
    elif "Sevimlilar" in message.text:
        from handlers.client import show_favorites
        return await show_favorites(message)
    elif "Aloqa" in message.text:
        from handlers.client import show_contact
        return await show_contact(message)
    
    # Default Home redirection
    if message.from_user.id in ADMINS:
        await message.answer("Asosiy sahifa (Admin):", reply_markup=admin_main_menu())
    else:
        await message.answer("Bosh sahifa:", reply_markup=main_menu())

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = await db.get_user(message.from_user.id)
    
    if message.from_user.id in ADMINS:
        await message.answer(
            f"Assalomu alaykum, Admin {message.from_user.full_name}!",
            reply_markup=admin_main_menu()
        )
        return

    if not user:
        await message.answer(
            "Assalomu alaykum! Xush kelibsiz.\nBotdan foydalanish uchun ro‘yxatdan o‘ting.\n\nIsm Familiyangizni kiriting:",
            reply_markup=ReplyKeyboardRemove()
        )
        await state.set_state(Registration.waiting_for_name)
    else:
        await message.answer(
            f"Xush kelibsiz, {user[2]}!",
            reply_markup=main_menu()
        )

@router.message(Registration.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Telefon raqamingizni yuboring:", reply_markup=contact_kb())
    await state.set_state(Registration.waiting_for_phone)

@router.message(Registration.waiting_for_phone, F.contact)
async def process_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    name = data['name']
    phone = message.contact.phone_number
    
    await db.add_user(message.from_user.id, name, phone)
    await message.answer(
        f"Ro‘yxatdan muvaffaqiyatli o‘tdingiz, {name}!",
        reply_markup=main_menu()
    )
    await state.clear()

