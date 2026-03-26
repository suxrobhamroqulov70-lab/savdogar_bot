import aiohttp
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InputFile, FSInputFile
from aiogram.fsm.context import FSMContext
from database.db_manager import db
from keyboards.client_kb import (
    phone_kb, installment_months_kb, location_kb, main_menu, 
    brands_kb, models_paginated_kb, delivery_kb, variants_kb, catalog_menu,
    memory_kb
)
from keyboards.admin_kb import order_manage_kb
from utils.calculator import calculate_installment
from utils.states import OrderPhone, Registration
from config import ADMINS, BOT_TOKEN
import os

router = Router()

async def get_usd_rate():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/") as resp:
                data = await resp.json()
                for item in data:
                    if item['Ccy'] == 'USD':
                        return float(item['Rate'])
    except Exception as e:
        logging.error(f"Error fetching USD rate: {e}")
    return 12500.0 # fallback rate

@router.message(F.text.contains("Katalog"))
async def show_catalog(message: Message):
    await message.answer(
        "Iltimos, kerakli brendni tanlang:",
        reply_markup=catalog_menu()
    )

@router.message(F.text.in_(["Apple", "Samsung", "Xiaomi", "Honor", "Vivo", "iPad va Tablar"]))
async def select_brand_message(message: Message):
    brand = message.text
    models = await db.get_models_by_brand(brand)
    
    if not models:
        await message.answer(f"Hozircha **{brand}** modellar topilmadi.", parse_mode="Markdown")
        return
        
    await message.answer(
        f"**{brand}** modellarini tanlang:",
        reply_markup=models_paginated_kb(brand, models, page=1),
        parse_mode="Markdown"
    )

@router.callback_query(F.data.startswith("page_"))
async def paginate_models(callback: CallbackQuery):
    parts = callback.data.split("_")
    brand = parts[1]
    page = int(parts[2])
    models = await db.get_models_by_brand(brand)
    try:
        await callback.message.edit_reply_markup(
            reply_markup=models_paginated_kb(brand, models, page=page)
        )
    except: pass
    await callback.answer()

@router.callback_query(F.data.startswith("model_"))
async def select_model(callback: CallbackQuery):
    model = callback.data.split("_")[1]
    variants = await db.get_variants_by_model(model)
    if not variants:
        await callback.answer("Variantlar topilmadi.")
        return

    if len(variants) > 1:
        await callback.message.edit_text(
            f"📱 **{variants[0]['brand']} {model}**\n\nIltimos, xotira hajmini tanlang:",
            reply_markup=variants_kb(variants),
            parse_mode="Markdown"
        )
    else:
        await show_phone_details(callback, variants[0]['id'])
    await callback.answer()

@router.callback_query(F.data.startswith("variant_"))
async def select_variant(callback: CallbackQuery):
    phone_id = int(callback.data.split("_")[1])
    await show_phone_details(callback, phone_id)
    await callback.answer()

async def show_phone_details(callback: CallbackQuery, phone_id: int):
    phone = await db.get_phone(phone_id)
    if not phone: return
    condition_text = "✨ Yangi" if phone['condition'] == 'yangi' else "🛠 Ishlatilgan"
    text = (
        f"📱 **{phone['brand']} {phone['model']}**\n\n"
        f"💾 Xotira: {phone['memory']}\n"
        f"🎨 Holati: {condition_text}\n"
        f"🔋 Batareya: {phone['battery']}\n"
        f"📸 Kamera: {phone['camera']}\n"
        f"💰 Narx: {phone['price']:,} so'm"
    )
    if phone['image_id']:
        try:
            await callback.message.delete()
            await callback.message.answer_photo(phone['image_id'], caption=text, reply_markup=phone_kb(phone['id']), parse_mode="Markdown")
        except:
            await callback.message.answer(text, reply_markup=phone_kb(phone['id']), parse_mode="Markdown")
    else:
        await callback.message.edit_text(text, reply_markup=phone_kb(phone['id']), parse_mode="Markdown")

@router.callback_query(F.data.startswith("buy_"))
async def start_buy(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Iltimos, avval ro'yxatdan o'ting! (/start)", show_alert=True)
        return
    phone_id = int(callback.data.split("_")[1])
    phone = await db.get_phone(phone_id)
    await state.update_data(phone_id=phone_id, price=phone['price'], payment_type="Naqd")
    await callback.message.answer("Iltimos, xotira hajmini tanlang:", reply_markup=memory_kb())
    await state.set_state(OrderPhone.waiting_for_memory_selection)
    await callback.answer()

@router.callback_query(F.data.startswith("installment_"))
async def start_installment(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Iltimos, avval ro'yxatdan o'ting! (/start)", show_alert=True)
        return
    phone_id = int(callback.data.split("_")[1])
    phone = await db.get_phone(phone_id)
    await state.update_data(phone_id=phone_id, price=phone['price'], payment_type="Muddatli to'lov")
    await callback.message.answer("Iltimos, xotira hajmini tanlang:", reply_markup=memory_kb())
    await state.set_state(OrderPhone.waiting_for_memory_selection)
    await callback.answer()

@router.callback_query(OrderPhone.waiting_for_memory_selection, F.data.startswith("mem_"))
async def process_memory_selection(callback: CallbackQuery, state: FSMContext):
    selected_memory = callback.data.split("_")[1]
    await state.update_data(selected_memory=selected_memory)
    
    data = await state.get_data()
    payment_type = data['payment_type']
    
    if payment_type == "Naqd":
        await callback.message.answer("Sotib olish turini tanlang:", reply_markup=delivery_kb())
        await state.set_state(OrderPhone.waiting_for_delivery_choice) # Set state for delivery choice
    else:
        phone = await db.get_phone(data['phone_id'])
        await callback.message.answer(f"📱 {phone['brand']} {phone['model']} uchun muddatni tanlang:", reply_markup=installment_months_kb())
        await state.set_state(OrderPhone.waiting_for_installment_month)
    
    await callback.answer()

@router.callback_query(F.data.startswith("months_"))
async def process_months(callback: CallbackQuery, state: FSMContext):
    months = int(callback.data.split("_")[1])
    await state.update_data(months=months)
    await callback.message.answer("Boshlang‘ich to‘lov summasini kiriting (raqamda yoki $ bilan):")
    await state.set_state(OrderPhone.waiting_for_initial_payment)
    await callback.answer()

@router.message(OrderPhone.waiting_for_initial_payment)
async def process_initial_payment(message: Message, state: FSMContext):
    text = message.text.strip().lower()
    initial_payment = 0.0
    if "$" in text or "usd" in text:
        num_str = "".join(c for c in text if c.isdigit() or c == '.')
        try:
            usd_rate = await get_usd_rate()
            initial_payment = float(num_str) * usd_rate
            await message.answer(f"💱 Kurs: 1$ = {usd_rate:,.0f} so'm\n💵 Summa: {initial_payment:,.0f} so'm")
        except:
            await message.answer("Xato summa! Masalan: 200$")
            return
    else:
        try:
            num = float(text.replace(' ', '').replace(',', ''))
            if num < 5000: # Auto-detect USD if < 5000
                usd_rate = await get_usd_rate()
                initial_payment = num * usd_rate
                await message.answer(f"💱 Kurs: 1$ = {usd_rate:,.0f}\n💵 Summa: {initial_payment:,.0f} so'm")
            else:
                initial_payment = num
        except:
            await message.answer("Faqat raqam kiriting.")
            return
    
    data = await state.get_data()
    res = calculate_installment(data['price'], initial_payment, data['months'])
    if initial_payment >= data['price']:
        await message.answer("Boshlang'ich to'lov xato!")
        return
        
    await state.update_data(initial_payment=initial_payment, monthly_payment=res['monthly_payment'], total_price=res['total_sum'], percent=res['percent'])
    await message.answer(
        f"📊 **Natija:**\n💰 Telefon: {data['price']:,} so'm\n💸 Boshlang'ich: {initial_payment:,.0f} so'm\n📅 Muddat: {data['months']} oy\n💳 Oylik: {res['monthly_payment']:,.0f} so'm\n\nPasport seria va raqamingizni kiriting:",
        parse_mode="Markdown"
    )
    await state.set_state(OrderPhone.waiting_for_passport)

@router.message(OrderPhone.waiting_for_passport)
async def process_passport(message: Message, state: FSMContext):
    await state.update_data(passport=message.text)
    await message.answer("Sotib olish turini tanlang:", reply_markup=delivery_kb())
    await state.set_state(OrderPhone.waiting_for_delivery_choice)

@router.callback_query(OrderPhone.waiting_for_delivery_choice, F.data.startswith("delivery_"))
async def process_delivery_choice(callback: CallbackQuery, state: FSMContext):
    choice = callback.data.split("_")[1]
    delivery_fee = 30000 if choice == "yes" else 0
    await state.update_data(delivery=(choice == "yes"), delivery_fee=delivery_fee)
    
    if choice == "yes":
        await callback.message.answer("📍 Lokatsiyangizni yuboring:", reply_markup=location_kb())
        await state.set_state(OrderPhone.waiting_for_location)
    else:
        await callback.message.answer("Tasdiqlash uchun lokatsiyangizni yuboring:", reply_markup=location_kb())
        await state.set_state(OrderPhone.waiting_for_location)
    await callback.answer()

@router.message(OrderPhone.waiting_for_location, F.location)
async def process_location(message: Message, state: FSMContext):
    try:
        data = await state.get_data()
        phone = await db.get_phone(data['phone_id'])
        user = await db.get_user(message.from_user.id)
        
        delivery_fee = data.get('delivery_fee', 0)
        
        # Extracting values for create_order from state data
        payment_type = data['payment_type']
        initial_payment = data.get('initial_payment', 0)
        percent = data.get('percent', 0)
        months = data.get('months', 0)
        monthly_payment = data.get('monthly_payment', 0)
        
        total_price = (data.get('total_price') or data['price']) + delivery_fee
        
        order_id = await db.create_order(
            user_id=message.from_user.id,
            phone_id=data['phone_id'],
            imei="", # Changed from "kutilmoqda" to "" as per instruction
            payment_type=payment_type,
            initial_payment=initial_payment,
            percent=percent,
            months=months,
            monthly_payment=monthly_payment,
            total_price=total_price,
            passport=data.get('passport', ''), # Changed from "Naqd" to "" as per instruction
            selected_memory=data.get('selected_memory') # Added as per instruction
        )
        
        await message.answer("⏳ Buyurtmangiz qabul qilindi! Admin tasdiqlashini kuting.", reply_markup=main_menu())
        
        admin_text = (
            f"🔔 **Yangi buyurtma #{order_id}**\n"
            f"👤 {user[2]} ({user[3]})\n"
            f"📱 {phone['brand']} {phone['model']} ({phone['memory']})\n"
            f"💰 {total_price:,.0f} so'm ({data['payment_type']})\n"
            f"🛂 Pasport: {data.get('passport', 'N/A')}\n\n"
            f"IMEI kiriting:"
        )
        for admin_id in ADMINS:
            try: await message.bot.send_message(admin_id, admin_text, reply_markup=order_manage_kb(order_id), parse_mode="Markdown")
            except: pass
        await state.clear()
    except Exception as e:
        logging.exception(e)
        await message.answer("Xatolik!")

@router.callback_query(F.data == "back_to_brands")
async def back_to_brands(callback: CallbackQuery):
    await callback.message.delete()
    await callback.message.answer("Brendni tanlang:", reply_markup=catalog_menu())

@router.callback_query(F.data == "back_to_models")
async def back_to_models(callback: CallbackQuery):
    await back_to_brands(callback)

@router.message(F.text.contains("Muddatli to"))
async def main_installment_info(message: Message):
    await message.answer("Katalogdan telefon tanlang va 'Muddatli to'lov' tugmasini bosing.")

@router.message(F.text.contains("Aloqa"))
async def show_contact(message: Message):
    await message.answer("☎️ +998 90 123 45 67\n📍 Abu Saxiy bozori")

@router.message(F.text.contains("Qidiruv"))
async def start_search(message: Message):
    await message.answer("Model nomini yozing:")

@router.message(F.text.contains("Sevimlilar"))
async def show_favorites(message: Message):
    await message.answer("Hali sevimlilar yo'q.")
