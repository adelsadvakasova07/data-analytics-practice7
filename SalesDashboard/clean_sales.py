
from pathlib import Path
import pandas as pd
import json

# =====================================
# НАСТРОЙКИ
# =====================================

SOURCE = Path("data/sales_corrupted.csv")
OUTPUT_DIR = Path("data/clean")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if not SOURCE.exists():
    raise FileNotFoundError("Не найден data/sales_corrupted.csv")

# Загружаем исходный файл
raw = pd.read_csv(SOURCE, dtype="string")

input_count = len(raw)

# Нормализуем названия столбцов
raw.columns = raw.columns.str.strip().str.lower()

# Проверяем необходимые столбцы
required = [
    "sale_id", "order_id", "customer_id", "date",
    "product_id", "product", "category",
    "quantity", "price", "status"
]

missing_columns = set(required) - set(raw.columns)

if missing_columns:
    raise ValueError(f"Отсутствуют столбцы: {missing_columns}")

# Сохраняем исходные строки и номера
raw.insert(0, "source_row", range(1, len(raw) + 1))

# =====================================
# НОРМАЛИЗАЦИЯ
# =====================================

for column in ["status", "product", "category"]:
    raw[column] = raw[column].str.strip()

raw["status"] = raw["status"].str.lower()

# Преобразование чисел
for column in ["sale_id", "order_id", "customer_id",
               "product_id", "quantity"]:
    raw[column] = pd.to_numeric(raw[column], errors="coerce")

# Цена может содержать запятую
raw["price"] = pd.to_numeric(
    raw["price"].str.replace(",", ".", regex=False),
    errors="coerce"
)

# Дата
raw["date"] = pd.to_datetime(raw["date"], errors="coerce")

# =====================================
# ОПРЕДЕЛЕНИЕ ОШИБОК
# =====================================

reasons = {
    "missing_sale_id": raw["sale_id"].isna(),
    "invalid_order_id": raw["order_id"].isna(),
    "invalid_customer_id": raw["customer_id"].isna(),
    "missing_product_id": raw["product_id"].isna(),
    "unknown_product_id": (
        raw["product_id"].notna()
        & ~raw["product_id"].between(1, 100)
    ),
    "invalid_date": raw["date"].isna(),
    "invalid_quantity": (
        raw["quantity"].isna() | raw["quantity"].le(0)
    ),
    "invalid_price": (
        raw["price"].isna() | raw["price"].lt(0)
    ),
    "invalid_status": ~raw["status"].isin(
        ["paid", "returned", "cancelled"]
    )
}

# Считаем все причины отдельно
for name, mask in reasons.items():
    reasons[name] = mask.fillna(True)

# Любая ошибка означает карантин
invalid_mask = pd.Series(False, index=raw.index)

for mask in reasons.values():
    invalid_mask |= mask

# =====================================
# КАРАНТИН
# =====================================

quarantine = raw.loc[invalid_mask].copy()

quarantine["reasons"] = raw.loc[invalid_mask].index.map(
    lambda index: "; ".join(
        name for name, mask in reasons.items()
        if bool(mask.loc[index])
    )
)

# =====================================
# ДУБЛИКАТЫ
# =====================================

candidates = raw.loc[~invalid_mask].copy()

duplicate_mask = candidates.duplicated(
    subset=["sale_id"],
    keep="first"
)

duplicates = candidates.loc[duplicate_mask].copy()

duplicates["reasons"] = "duplicate_sale_id"

# =====================================
# ЧИСТЫЕ ДАННЫЕ
# =====================================

clean = candidates.loc[~duplicate_mask].copy()

# =====================================
# СОХРАНЕНИЕ ФАЙЛОВ
# =====================================

clean.to_csv(OUTPUT_DIR / "sales.csv", index=False)
quarantine.to_csv(OUTPUT_DIR / "quarantine.csv", index=False)
duplicates.to_csv(OUTPUT_DIR / "duplicates.csv", index=False)

# =====================================
# ЖУРНАЛ ОЧИСТКИ JSON
# =====================================

reason_counts = {
    name: int(mask.sum())
    for name, mask in reasons.items()
}

result = {
    "input": int(input_count),
    "clean": int(len(clean)),
    "duplicates": int(len(duplicates)),
    "quarantine": int(len(quarantine)),
    "reasons": reason_counts,
    "rejected_percent": round(
        (len(duplicates) + len(quarantine)) / input_count * 100,
        2
    )
}

# Проверка равенства
assert input_count == (
    len(clean) + len(duplicates) + len(quarantine)
)

with open(
    OUTPUT_DIR / "cleaning_report.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(result, file, ensure_ascii=False, indent=4)

# =====================================
# ИТОГ
# =====================================

print("\n=== РЕЗУЛЬТАТ ОЧИСТКИ ===")
print("Входных строк:", input_count)
print("Чистых строк:", len(clean))
print("Дубликатов:", len(duplicates))
print("Карантин:", len(quarantine))

print("\n=== ПРИЧИНЫ ОТКЛОНЕНИЯ ===")

for name, count in reason_counts.items():
    print(f"{name}: {count}")

print("\nДоля отклонённых строк:", result["rejected_percent"], "%")

print("\nПроверка input = clean + duplicates + quarantine пройдена!")
print("Файлы сохранены в data/clean/")
