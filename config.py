import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Admin IDs
ADMINS = [int(admin_id) for admin_id in os.getenv("ADMINS", "0").split(",") if admin_id.isdigit()]

# Database configuration
DB_NAME = "database.db"

# Installment settings (percentages)
INTEREST_6_MONTHS = 20  # 20%
INTEREST_12_MONTHS = 35 # 35%
