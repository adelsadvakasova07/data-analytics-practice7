
import pandas as pd
import numpy as np
from pathlib import Path

# Используем seed Дня 6
SEED = 42

rng = np.random.default_rng(SEED)

# Загружаем исходные данные
source = Path("data/sales_100k.csv")

if not source.exists():
    raise FileNotFoundError("Не найден файл data/sales_100k.csv")

df = pd.read_csv(source)

# Создаём копию, исходник не изменяем
corrupted = df.copy()

# Выбираем строки для разных повреждений
count = 1000

selected = rng.choice(
    corrupted.index.to_numpy(),
    size=count * 6,
    replace=False
)

groups = [
    selected[i * count:(i + 1) * count]
    for i in range(6)
]

# 1. Пустое количество
corrupted.loc[groups[0], "quantity"] = np.nan

# 2. Неверная дата
corrupted.loc[groups[1], "date"] = "неверная дата"

# 3. Отрицательная цена
corrupted.loc[groups[2], "price"] = -100

# 4. Необычный статус
corrupted.loc[groups[3], "status"] = "unknown_status"

# 5. Собственный тип повреждения:
# несуществующий product_id
corrupted.loc[groups[4], "product_id"] = 999999

# 6. Лишние пробелы и разный регистр
corrupted.loc[groups[5], "status"] = "  PAID  "

# Добавляем дубликаты по стабильному sale_id
duplicates = corrupted.sample(
    n=1000,
    random_state=SEED
)

corrupted = pd.concat(
    [corrupted, duplicates],
    ignore_index=True
)

# Сохраняем только повреждённую копию
output = Path("data/sales_corrupted.csv")
corrupted.to_csv(output, index=False)

print("Повреждение данных завершено!")
print("Исходных строк:", len(df))
print("Строк после добавления повреждений:", len(corrupted))
print("Добавлено дубликатов:", len(duplicates))
print("Seed:", SEED)
print("Исходный файл сохранён без изменений.")
print("Повреждённый файл:", output)
