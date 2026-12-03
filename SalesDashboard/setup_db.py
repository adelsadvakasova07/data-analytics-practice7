
import sqlite3

conn = sqlite3.connect("shop.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL,
    date TEXT NOT NULL
)
""")

count = conn.execute(
    "SELECT COUNT(*) FROM sales"
).fetchone()[0]

new_sales = [
    ("Ноутбук", "Электроника", 350000, 1, "2026-11-11"),
    ("Клавиатура", "Аксессуары", 15000, 4, "2026-11-12"),
    ("Монитор", "Электроника", 120000, 2, "2026-11-13"),
    ("Наушники", "Аксессуары", 25000, 5, "2026-11-14"),
    ("Телефон", "Электроника", 250000, 1, "2026-11-15"),
    ("Планшет", "Электроника", 180000, 3, "2026-11-16"),
    ("Часы", "Аксессуары", 45000, 2, "2026-11-17"),
    ("Мышь", "Аксессуары", 8000, 8, "2026-11-18"),
    ("Ноутбук", "Электроника", 350000, 2, "2026-11-19"),
    ("Монитор", "Электроника", 120000, 3, "2026-11-20")
]

if count < 20:
    needed = 20 - count

    conn.executemany("""
    INSERT INTO sales
    (product, category, price, quantity, date)
    VALUES (?, ?, ?, ?, ?)
    """, new_sales[:needed])

    conn.commit()

    print("Добавлено записей:", needed)
else:
    print("В базе уже достаточно записей.")

conn.close()

print("База данных готова!")

