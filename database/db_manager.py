import aiosqlite
import logging
from config import DB_NAME

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tg_id INTEGER UNIQUE,
                    name TEXT,
                    phone TEXT,
                    role TEXT DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Phones table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS phones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    brand TEXT,
                    model TEXT,
                    price REAL,
                    memory TEXT,
                    color TEXT,
                    battery TEXT,
                    camera TEXT,
                    imei1 TEXT UNIQUE,
                    imei2 TEXT UNIQUE,
                    condition TEXT DEFAULT 'yangi',
                    image_id TEXT,
                    status TEXT DEFAULT 'available',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Migration: Add columns if they don't exist
            try:
                await db.execute("ALTER TABLE phones ADD COLUMN condition TEXT DEFAULT 'yangi'")
            except: pass
            try:
                await db.execute("ALTER TABLE phones ADD COLUMN image_id TEXT")
            except: pass
            
            # Orders table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    phone_id INTEGER,
                    imei TEXT,
                    payment_type TEXT,
                    initial_payment REAL,
                    percent REAL,
                    months INTEGER,
                    monthly_payment REAL,
                    total_price REAL,
                    passport TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (tg_id),
                    FOREIGN KEY (phone_id) REFERENCES phones (id)
                )
            """)
            
            # Migration: Add columns if they don't exist
            try:
                await db.execute("ALTER TABLE orders ADD COLUMN passport TEXT")
            except: pass
            try:
                await db.execute("ALTER TABLE orders ADD COLUMN selected_memory TEXT")
            except: pass
            
            # Payments table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    month_number INTEGER,
                    amount REAL,
                    paid BOOLEAN DEFAULT FALSE,
                    paid_at TIMESTAMP,
                    FOREIGN KEY (order_id) REFERENCES orders (id)
                )
            """)
            
            # Favorites table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    phone_id INTEGER,
                    FOREIGN KEY (user_id) REFERENCES users (tg_id),
                    FOREIGN KEY (phone_id) REFERENCES phones (id)
                )
            """)
            
            # Blacklist table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS blacklist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE,
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (tg_id)
                )
            """)
            
            await db.commit()
            logging.info("Database tables created successfully.")

    # User operations
    async def add_user(self, tg_id, name, phone, role='user'):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (tg_id, name, phone, role) VALUES (?, ?, ?, ?)",
                (tg_id, name, phone, role)
            )
            await db.commit()

    async def get_user(self, tg_id):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,)) as cursor:
                return await cursor.fetchone()

    # Phone operations
    async def add_phone(self, brand, model, price, memory, color, battery, camera, imei1, imei2, condition='yangi', image_id=None):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """INSERT INTO phones 
                   (brand, model, price, memory, color, battery, camera, imei1, imei2, condition, image_id) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (brand, model, price, memory, color, battery, camera, imei1, imei2, condition, image_id)
            )
            await db.commit()
            return cursor.lastrowid

    async def bulk_add_phones(self, phones_list):
        """
        phones_list: list of tuples (brand, model, price, memory, color, battery, camera, imei1, imei2, condition, image_id)
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.executemany(
                """INSERT INTO phones 
                   (brand, model, price, memory, color, battery, camera, imei1, imei2, condition, image_id) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                phones_list
            )
            await db.commit()

    async def get_phones(self, status='available'):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM phones WHERE status = ?", (status,)) as cursor:
                return await cursor.fetchall()

    async def get_phone(self, phone_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM phones WHERE id = ?", (phone_id,)) as cursor:
                return await cursor.fetchone()

    async def create_order(self, user_id, phone_id, imei, payment_type, initial_payment, percent, months, monthly_payment, total_price, passport, selected_memory=None):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """INSERT INTO orders 
                   (user_id, phone_id, imei, payment_type, initial_payment, percent, months, monthly_payment, total_price, passport, selected_memory) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (user_id, phone_id, imei, payment_type, initial_payment, percent, months, monthly_payment, total_price, passport, selected_memory)
            )
            await db.commit()
            return cursor.lastrowid

    async def update_order_imei(self, order_id, imei, status='confirmed'):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE orders SET imei = ?, status = ? WHERE id = ?",
                (imei, status, order_id)
            )
            await db.commit()

    async def get_order_details(self, order_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT o.*, u.name as user_name, u.phone as user_phone, 
                          p.brand, p.model, p.price as phone_price,
                          COALESCE(o.selected_memory, p.memory) as memory
                   FROM orders o
                   JOIN users u ON o.user_id = u.tg_id
                   JOIN phones p ON o.phone_id = p.id
                   WHERE o.id = ?""", (order_id,)
            ) as cursor:
                return await cursor.fetchone()
            
    async def get_orders(self, status='pending'):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT o.*, u.name, u.phone, p.model, p.brand 
                   FROM orders o
                   JOIN users u ON o.user_id = u.tg_id
                   JOIN phones p ON o.phone_id = p.id
                   WHERE o.status = ?""", (status,)
            ) as cursor:
                return await cursor.fetchall()

    async def get_brands(self):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT DISTINCT brand FROM phones ORDER BY brand ASC") as cursor:
                brands = await cursor.fetchall()
                return [b[0] for b in brands]

    async def get_models_by_brand(self, brand):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT model FROM phones WHERE brand = ? GROUP BY model ORDER BY MIN(id) ASC", (brand,)) as cursor:
                models = await cursor.fetchall()
                return [m[0] for m in models]

    async def get_variants_by_model(self, model):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM phones WHERE model = ? ORDER BY price ASC", (model,)) as cursor:
                return await cursor.fetchall()

    async def get_stats(self):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                users_count = (await cursor.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM phones") as cursor:
                phones_count = (await cursor.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM orders") as cursor:
                orders_count = (await cursor.fetchone())[0]
            return {
                'users': users_count,
                'phones': phones_count,
                'orders': orders_count
            }

    async def get_all_users(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users ORDER BY created_at DESC") as cursor:
                return await cursor.fetchall()

    async def get_installment_orders(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT o.*, u.name as user_name, u.phone as user_phone, 
                          p.brand, p.model, p.memory
                   FROM orders o
                   JOIN users u ON o.user_id = u.tg_id
                   JOIN phones p ON o.phone_id = p.id
                   WHERE o.payment_type = ?
                   ORDER BY o.created_at DESC""", ("Muddatli to'lov",)
            ) as cursor:
                return await cursor.fetchall()

# Initialize database instance
db = Database(DB_NAME)
