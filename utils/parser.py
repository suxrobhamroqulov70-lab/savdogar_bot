import re

def parse_bulk_phones(text, default_brand="Unknown"):
    """
    Parses a block of text into a list of phone dictionaries.
    Example line: iPhone 15 Pro Max 256GB - 1200$ [Yangi]
    """
    phones = []
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    for line in lines:
        # Try to find price (numbers at the end or after a dash/dollar)
        price_match = re.search(r'(\d+[\d\s,.]*)\s*(\$|so.m|sum)?$', line, re.IGNORECASE)
        price = 0
        if price_match:
            price_str = price_match.group(1).replace(' ', '').replace(',', '').replace('.', '')
            try:
                price = float(price_str)
                line = line[:price_match.start()].strip(' -')
            except:
                pass
        
        # Try to find condition [Yangi] or [Ishlatilgan]
        condition = "yangi"
        if "ishlatilgan" in line.lower() or "[ishlatilgan]" in line.lower():
            condition = "ishlatilgan"
            line = re.sub(r'\[?ishlatilgan\]?', '', line, flags=re.IGNORECASE).strip()
        elif "yangi" in line.lower() or "[yangi]" in line.lower():
            condition = "yangi"
            line = re.sub(r'\[?yangi\]?', '', line, flags=re.IGNORECASE).strip()

        # Try to find battery (e.g., 5000mAh, ~4700 mAh)
        battery_match = re.search(r'(\d+|\~\d+)\s*(mAh)', line, re.IGNORECASE)
        battery = "5000mAh"
        if battery_match:
            battery = battery_match.group(0).strip()
            line = line.replace(battery_match.group(0), '').strip()
        
        # Clean up emojis and extra symbols
        line = re.sub(r'[🔋💰📱✨🛠📦🔹🔹🔹—\-]', ' ', line).strip()
        line = re.sub(r'\s+', ' ', line).strip()

        # Try to find memory (e.g., 128GB, 256 GB)
        memory_match = re.search(r'(\d+\s*GB)', line, re.IGNORECASE)
        memory = "Noma'lum"
        if memory_match:
            memory = memory_match.group(1).upper().replace(' ', '')
            line = line.replace(memory_match.group(1), '').strip()
        
        # What remains is brand and model
        parts = line.split(maxsplit=1)
        if len(parts) >= 2:
            brand = parts[0]
            model = parts[1].strip()
        else:
            brand = default_brand
            model = line.strip()
            
        phones.append({
            'brand': brand,
            'model': model,
            'price': price,
            'memory': memory,
            'condition': condition,
            'color': "Qora", 
            'battery': battery,
            'camera': "Asosiy",
            'imei1': None,
            'imei2': None,
            'image_id': None
        })
        
    return phones
