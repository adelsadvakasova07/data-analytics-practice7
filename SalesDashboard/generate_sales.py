
import numpy as np
import pandas as pd
from pathlib import Path

# Настройки генерации
SEED = 42  # Позже заменим на твой индивидуальный seed
N = 100_000
N_ORDERS = 65_000

rng = np.random.default_rng(SEED)

# Категории товаров
categories = np.array([
    "Электроника",
    "Книги",
    "Дом",
    "Спорт"
])

# Создаём каталог из 100 товаров
product_ids = np.arange(1, 101)

product_categories = rng.choice(
    categories,
    size=100
)

product_names = np.array([
    f"Товар {i:03d}" for i in product_ids
])

product_prices = rng.integers(
    500, 60001, size=100
)

# Создаём информацию о заказах
order_customers = rng.integers(
    1, 12001, size=N_ORDERS
)

order_dates = (
    pd.Timestamp("2025-01-01")
    + pd.to_timedelta(
        rng.integers(0, 365, size=N_ORDERS),
        unit="D"
    )
)

# Каждому заказу назначаем хотя бы одну строку
order_ids = np.concatenate([
    np.arange(1, N_ORDERS + 1),
    rng.integers(1, N_ORDERS + 1, size=N - N_ORDERS)
])

rng.shuffle(order_ids)

# Выбираем товары
selected_products = rng.integers(
    1, 101, size=N
)

# Создаём таблицу продаж
df = pd.DataFrame({
    "sale_id": np.arange(1, N + 1),
    "order_id": order_ids,
    "customer_id": order_customers[order_ids - 1],
    "date": order_dates[order_ids - 1],
    "product_id": selected_products,
    "product": product_names[selected_products - 1],
    "category": product_categories[selected_products - 1],
    "quantity": rng.integers(1, 6, size=N),
    "price": product_prices[selected_products - 1],
    "status": rng.choice(
        ["paid", "returned", "cancelled"],
        size=N,
        p=[0.90, 0.06, 0.04]
    )
})

# Сохранение CSV
Path("data").mkdir(exist_ok=True)

df.to_csv(
    "data/sales_100k.csv",
    index=False
)

# Проверки
assert len(df) == 100_000
assert df["sale_id"].is_unique
assert df["customer_id"].notna().all()
assert df["date"].notna().all()

check = df.groupby("order_id").agg(
    customers=("customer_id", "nunique"),
    dates=("date", "nunique")
)

assert check["customers"].max() == 1
assert check["dates"].max() == 1

print("Генерация завершена!")
print("Количество строк:", len(df))
print("Количество заказов:", df["order_id"].nunique())
print("Количество клиентов:", df["customer_id"].nunique())
print("Количество товаров:", df["product_id"].nunique())
print("Пропущенные значения:", df.isna().sum().sum())
print("Seed:", SEED)
print("Файл сохранён: data/sales_100k.csv")
