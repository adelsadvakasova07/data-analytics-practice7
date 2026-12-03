
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Загружаем данные
df = pd.read_csv("data/sales_100k.csv")
df["date"] = pd.to_datetime(df["date"])

# Учитываем только оплаченные продажи
paid = df[df["status"] == "paid"].copy()

# Выручка по каждой строке
paid["revenue"] = paid["price"] * paid["quantity"]

# Папка для графиков
Path("charts_100k").mkdir(exist_ok=True)

# =====================================
# 1. ОСНОВНЫЕ ПОКАЗАТЕЛИ
# =====================================

total_rows = len(df)
total_orders = df["order_id"].nunique()
total_customers = df["customer_id"].nunique()

return_rate = (df["status"] == "returned").mean() * 100

total_revenue = paid["revenue"].sum()

# Средний чек считаем по заказам, а не по строкам
order_checks = paid.groupby("order_id")["revenue"].sum()
average_check = order_checks.mean()

print("\n=== ОСНОВНЫЕ ПОКАЗАТЕЛИ ===")
print("Количество строк:", total_rows)
print("Количество заказов:", total_orders)
print("Количество клиентов:", total_customers)
print(f"Доля возвратов: {return_rate:.2f}%")
print(f"Общая выручка: {total_revenue:,.2f} тенге")
print(f"Средний чек: {average_check:,.2f} тенге")

# =====================================
# 2. МЕСЯЧНАЯ ВЫРУЧКА
# =====================================

monthly_revenue = (
    paid.groupby(paid["date"].dt.to_period("M"))["revenue"]
    .sum()
)

monthly_revenue.index = monthly_revenue.index.astype(str)

assert np.isclose(monthly_revenue.sum(), total_revenue)

print("\n=== МЕСЯЧНАЯ ВЫРУЧКА ===")
print(monthly_revenue)

# =====================================
# 3. СРАВНЕНИЕ ПЕРИОДОВ
# =====================================

first_three = monthly_revenue.iloc[:3].sum()
last_three = monthly_revenue.iloc[-3:].sum()

change = (
    (last_three - first_three) / first_three * 100
    if first_three != 0 else 0
)

print("\n=== СРАВНЕНИЕ ПЕРИОДОВ ===")
print(f"Выручка за первые 3 месяца: {first_three:,.2f} тенге")
print(f"Выручка за последние 3 месяца: {last_three:,.2f} тенге")
print(f"Изменение выручки: {change:.2f}%")

# =====================================
# 4. ТОП-10 ТОВАРОВ
# =====================================

top_products = (
    paid.groupby(["product_id", "product"])
    .agg(
        revenue=("revenue", "sum"),
        quantity=("quantity", "sum")
    )
    .nlargest(10, "revenue")
    .reset_index()
)

print("\n=== ТОП-10 ТОВАРОВ ===")
print(top_products.to_string(index=False))

# =====================================
# 5. ДОЛИ КАТЕГОРИЙ
# =====================================

category_revenue = (
    paid.groupby("category")["revenue"].sum()
)

category_shares = (
    category_revenue / total_revenue * 100
)

print("\n=== ДОЛИ КАТЕГОРИЙ ===")
print(category_shares.round(2))

# =====================================
# 6. СОЗДАНИЕ ГРАФИКОВ
# =====================================

# График 1: выручка по месяцам
plt.figure(figsize=(12, 6))
plt.plot(monthly_revenue.index, monthly_revenue.values, marker="o")
plt.title("Выручка по месяцам")
plt.xlabel("Месяц")
plt.ylabel("Выручка, тенге")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("charts_100k/monthly_revenue.png")
plt.close()

# График 2: ТОП-10 товаров
plt.figure(figsize=(10, 6))
plt.barh(
    top_products["product"].iloc[::-1],
    top_products["revenue"].iloc[::-1]
)
plt.title("ТОП-10 товаров по выручке")
plt.xlabel("Выручка, тенге")
plt.tight_layout()
plt.savefig("charts_100k/top10_products.png")
plt.close()

# График 3: доли категорий
plt.figure(figsize=(8, 8))
plt.pie(
    category_revenue.values,
    labels=category_revenue.index,
    autopct="%1.1f%%"
)
plt.title("Доли категорий в выручке")
plt.tight_layout()
plt.savefig("charts_100k/category_shares.png")
plt.close()

# График 4: распределение средних чеков
plt.figure(figsize=(10, 6))
plt.hist(order_checks.values, bins=30, edgecolor="black")
plt.title("Распределение чеков заказов")
plt.xlabel("Сумма заказа, тенге")
plt.ylabel("Количество заказов")
plt.tight_layout()
plt.savefig("charts_100k/check_distribution.png")
plt.close()

# =====================================
# 7. ТРИ ЧИСЛОВЫХ ВЫВОДА
# =====================================

best_product = top_products.iloc[0]
best_category = category_shares.idxmax()

print("\n=== ТРИ ВЫВОДА ===")
print(
    f"1. Самый доходный товар — {best_product['product']}, "
    f"выручка {best_product['revenue']:,.0f} тенге."
)
print(
    f"2. Самая прибыльная категория по выручке — "
    f"{best_category} ({category_shares[best_category]:.2f}%)."
)
print(
    f"3. Выручка последних трёх месяцев "
    f"{'увеличилась' if change >= 0 else 'уменьшилась'} "
    f"на {abs(change):.2f}% относительно первых трёх месяцев."
)

print("\nПримечание: данные синтетические, созданы программно.")

# =====================================
# 8. ПРОВЕРКИ
# =====================================

assert len(df) == 100_000
assert df["sale_id"].is_unique
assert np.isclose(monthly_revenue.sum(), total_revenue)
assert (paid["status"] == "paid").all()

print("\nВсе проверки успешно пройдены!")
print("4 графика сохранены в папке charts_100k.")

