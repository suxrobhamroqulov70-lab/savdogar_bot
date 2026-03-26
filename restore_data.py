import asyncio
import sqlite3
import re
from database.db_manager import db

async def restore():
    # Clear current phones
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM phones')
    conn.commit()
    conn.close()

    try:
        with open('brands.txt', 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("brands.txt not found!")
        return

    # 1. Restore iPhones from brands.txt
    current_brand = "Apple"
    current_model = "iPhone"
    count = 0

    for line in lines:
        line = line.strip()
        if not line: continue
        
        # Determine if it's a header or model block
        if "📱" in line:
            # It's a specific model or category
            cleaned = line.replace("📱", "").strip()
            if "seriya" in cleaned or "modellari" in cleaned:
                # Just a header, skip adding as phone
                continue
            current_model = cleaned
            continue # Moved to model block
            
        elif any(emoji in line for emoji in ["🔥", "🔹", "✨"]):
            # Just ignore these fancy headers
            continue
            
        # Parse model line (format: Model — Price)
        if "—" in line and "so‘m" in line:
            parts = line.split("—")
            model_part = parts[0].strip()
            price_part = parts[1].strip()
            
            # If model_part starts with "128 GB" or similar, use current_model
            if "GB" in model_part or "TB" in model_part:
                full_model_name = current_model
                memory_val = model_part
            else:
                full_model_name = model_part
                memory_val = "Turli xil"
            
            # Price parsing
            price_match = re.search(r'(\d+\.?\d*)', price_part.replace(' ', ''))
            price = 0
            if price_match:
                # If it's like 11.5 mln
                val = float(price_match.group(1))
                if "mln" in price_part:
                    price = val * 1_000_000
                else:
                    price = val
            
            await db.add_phone(
                brand=current_brand,
                model=full_model_name,
                price=price,
                memory=memory_val,
                color="Qora / Oq",
                battery="Yaxshi",
                camera="A'lo",
                imei1=f"RESTORED_{count}_1",
                imei2=f"RESTORED_{count}_2"
            )
            count += 1

    # 2. Add some placeholder data for other brands as requested
    other_brands = {
        "Samsung": ["Galaxy S24 Ultra", "Galaxy A54", "Galaxy Z Fold 5"],
        "Xiaomi": ["Redmi Note 13 Pro", "Xiaomi 14", "Poco F5"],
        "Honor": ["Honor Magic 6 Pro", "Honor 90"],
        "Vivo": ["Vivo V30", "Vivo Y36"],
        "iPad va Tablar": ["iPad Air M2", "Samsung Galaxy Tab S9"]
    }
    
    for brand, models in other_brands.items():
        for model in models:
            await db.add_phone(
                brand=brand,
                model=model,
                price=5_000_000,
                memory="256 GB",
                color="Standart",
                battery="Yaxshi",
                camera="A'lo",
                imei1=f"DUMMY_{brand}_{count}_1",
                imei2=f"DUMMY_{brand}_{count}_2"
            )
            count += 1

    print(f"Successfully restored and added {count} phones.")

if __name__ == "__main__":
    asyncio.run(restore())
