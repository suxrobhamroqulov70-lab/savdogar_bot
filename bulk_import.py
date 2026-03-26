import asyncio
import re
from database.db_manager import db
from config import DB_NAME

TEXT = """
iPhone 15 — 9 – 11 mln so‘m
iPhone 15 Plus — 10 – 12 mln so‘m
iPhone 15 Pro — 13 – 16 mln so‘m
iPhone 15 Pro Max — 15 – 18 mln so‘m
iPhone 14 — 8 – 10 mln so‘m
iPhone 14 Plus — 9 – 11 mln so‘m
iPhone 14 Pro — 11 – 14 mln so‘m
iPhone 14 Pro Max — 13 – 16 mln so‘m
iPhone 13 — 7 – 9 mln so‘m
iPhone 13 mini — 6.5 – 8 mln so‘m
iPhone 13 Pro — 9 – 11 mln so‘m
iPhone 13 Pro Max — 10 – 13 mln so‘m
iPhone 12 — 5.5 – 7 mln so‘m
iPhone 12 mini — 5 – 6.5 mln so‘m
iPhone 12 Pro — 7 – 9 mln so‘m
iPhone 12 Pro Max — 8 – 10 mln so‘m
iPhone 11 — 4 – 5.5 mln so‘m
iPhone 11 Pro — 5.5 – 7 mln so‘m
iPhone 11 Pro Max — 6 – 8 mln so‘m
iPhone XS — 3 – 4 mln so‘m
iPhone XS Max — 3.5 – 4.5 mln so‘m
iPhone XR — 3 – 4 mln so‘m
iPhone X — 2.5 – 3.5 mln so‘m
iPhone 8 — 2 – 2.8 mln so‘m
iPhone 8 Plus — 2.5 – 3.2 mln so‘m
iPhone 7 — 1.5 – 2.2 mln so‘m
iPhone 7 Plus — 2 – 2.7 mln so‘m
"""

MEMORIES = ["64GB", "128GB", "256GB", "512GB", "1TB", "2TB"]

async def run_import():
    await db.create_tables()
    lines = TEXT.strip().split('\n')
    
    count = 0
    for line in lines:
        if '—' not in line:
            continue
            
        parts = line.split('—')
        model_full = parts[0].strip()
        price_part = parts[1].strip()
        
        # Extract first price number (e.g. 9 from "9 - 11 mln so'm")
        price_match = re.search(r'(\d+\.?\d*)', price_part)
        if not price_match:
            continue
            
        base_price = float(price_match.group(1)) * 1_000_000
        
        for mem in MEMORIES:
            # Skip high memories for old models (heuristic)
            if ("iPhone 7" in model_full or "iPhone 8" in model_full) and mem in ["512GB", "1TB", "2TB"]:
                continue
            
            # Adjust price based on memory
            mem_price = base_price
            if mem == "128GB": mem_price += 500_000
            elif mem == "256GB": mem_price += 1_500_000
            elif mem == "512GB": mem_price += 3_000_000
            elif mem == "1TB": mem_price += 5_000_000
            elif mem == "2TB": mem_price += 8_000_000
            
            await db.add_phone(
                brand="Apple",
                model=model_full,
                price=mem_price,
                memory=mem,
                color="Qora / Oq / Ko'k",
                battery="Yaxshi",
                camera="A'lo",
                imei1=f"IMEI1_{model_full}_{mem}_{count}",
                imei2=f"IMEI2_{model_full}_{mem}_{count}"
            )
            count += 1
            
    print(f"Barcha {count} ta telefon varianti bazaga qo'shildi!")

if __name__ == "__main__":
    asyncio.run(run_import())
