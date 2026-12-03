
from pathlib import Path
import pandas as pd
import json
import hashlib
import subprocess
import sys

# Папка с результатами очистки
folder = Path("data/clean")

clean_file = folder / "sales.csv"
quarantine_file = folder / "quarantine.csv"
duplicates_file = folder / "duplicates.csv"
report_file = folder / "cleaning_report.json"

# Проверяем, что файлы существуют
for file in [
    clean_file,
    quarantine_file,
    duplicates_file,
    report_file
]:
    assert file.exists(), f"Файл не найден: {file}"

# Функция для проверки одинаковости файлов
def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# Запоминаем результаты первого запуска
files = [
    clean_file,
    quarantine_file,
    duplicates_file,
    report_file
]

hashes_before = {
    str(file): file_hash(file)
    for file in files
}

# Запускаем очистку повторно
subprocess.run(
    [sys.executable, "clean_sales.py"],
    check=True
)

# Проверяем, что повторный запуск дал те же результаты
hashes_after = {
    str(file): file_hash(file)
    for file in files
}

assert hashes_before == hashes_after, (
    "Ошибка: повторная очистка изменила результаты!"
)

print("1. Идемпотентность: успешно")

# Загружаем очищенные данные
clean = pd.read_csv(clean_file)

# Уникальность sale_id
assert clean["sale_id"].is_unique
print("2. sale_id уникальны: успешно")

# Цена неотрицательная
assert (clean["price"] >= 0).all()
print("3. Цена неотрицательная: успешно")

# Количество положительное
assert (clean["quantity"] > 0).all()
print("4. Количество положительное: успешно")

# Проверяем JSON-отчёт
with open(report_file, encoding="utf-8") as file:
    report = json.load(file)

assert report["input"] == (
    report["clean"]
    + report["duplicates"]
    + report["quarantine"]
)

print("5. Равенство количества строк: успешно")

# Проверяем, что в очищенных данных нет неизвестных статусов
assert clean["status"].isin(
    ["paid", "returned", "cancelled"]
).all()

print("6. Допустимые статусы: успешно")

print("\nВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
