
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os

# Создание папки для графиков
os.makedirs("charts", exist_ok=True)

# Подключение к базе данных
conn = sqlite3.connect("shop.db")

df = pd.read_sql_query(
    "SELECT * FROM sales",
    conn
)

conn.close()

# Расчет выручки
df["revenue"] = df["price"] * df["quantity"]

print("АНАЛИЗ ПРОДАЖ")
print("--------------------")

print("Общая выручка:", df["revenue"].sum(), "тенге")
print("Продано товаров:", df["quantity"].sum())
print("Количество продаж:", len(df))
print("Средняя цена:", round(df["price"].mean(), 2))

# График 1: Выручка по товарам
products = df.groupby("product")["revenue"].sum()

plt.figure(figsize=(10, 5))
products.plot(kind="bar")
plt.title("Выручка по товарам")
plt.xlabel("Товары")
plt.ylabel("Выручка (тенге)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("charts/products.png")
plt.close()

# График 2: Продажи по категориям
categories = df.groupby("category")["quantity"].sum()

plt.figure(figsize=(7, 7))
categories.plot(kind="pie", autopct="%1.1f%%")
plt.title("Продажи по категориям")
plt.ylabel("")
plt.tight_layout()
plt.savefig("charts/categories.png")
plt.close()

# График 3: Выручка по датам
daily = df.groupby("date")["revenue"].sum()

plt.figure(figsize=(10, 5))
daily.plot(kind="line", marker="o")
plt.title("Динамика выручки")
plt.xlabel("Дата")
plt.ylabel("Выручка (тенге)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/daily.png")
plt.close()

print("\nТри графика успешно сохранены в папку charts!")
