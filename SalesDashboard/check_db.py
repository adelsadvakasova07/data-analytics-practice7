
import sqlite3

conn = sqlite3.connect("shop.db")

cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM sales")
count = cursor.fetchone()[0]

print("ПРОВЕРКА БАЗЫ ДАННЫХ")
print("----------------------")
print("Количество записей:", count)

cursor.execute("SELECT * FROM sales")

for row in cursor.fetchall():
    print(row)

if count >= 20:
    print("\nУСПЕХ! В базе минимум 20 записей.")
else:
    print("\nВНИМАНИЕ! Нужно добавить еще записи.")

conn.close()
