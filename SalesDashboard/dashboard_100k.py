
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# НАСТРОЙКИ СТРАНИЦЫ
# =====================================

st.set_page_config(
    page_title="Аналитика интернет-магазина",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Аналитика интернет-магазина")
st.caption("Анализ 100 000 продаж за 2025 год")

# =====================================
# ЗАГРУЗКА ДАННЫХ
# =====================================

@st.cache_data
def load_data():
    data = pd.read_csv("data/sales_100k.csv")
    data["date"] = pd.to_datetime(data["date"])
    return data

try:
    df = load_data()
except FileNotFoundError:
    st.error("Не найден файл data/sales_100k.csv. Проверь папку проекта.")
    st.stop()

# =====================================
# ФИЛЬТРЫ
# =====================================

st.sidebar.header("Фильтры")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Выбери период",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

categories = sorted(df["category"].unique())

selected_categories = st.sidebar.multiselect(
    "Выбери категории",
    options=categories,
    default=categories
)

# Проверяем выбор дат
if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.warning("Выбери начальную и конечную даты.")
    st.stop()

start_date, end_date = date_range

# Проверяем пустой выбор категорий
if not selected_categories:
    st.warning("Выбери хотя бы одну категорию в меню слева.")
    st.stop()

# Применяем фильтры
filtered = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["category"].isin(selected_categories))
].copy()

if filtered.empty:
    st.warning("По выбранным фильтрам продаж не найдено.")
    st.stop()

# =====================================
# РАСЧЕТЫ
# =====================================

paid = filtered[filtered["status"] == "paid"].copy()
paid["revenue"] = paid["price"] * paid["quantity"]

total_revenue = paid["revenue"].sum()
total_orders = filtered["order_id"].nunique()
total_customers = filtered["customer_id"].nunique()

return_rate = (
    (filtered["status"] == "returned").mean() * 100
)

order_checks = paid.groupby("order_id")["revenue"].sum()
average_check = order_checks.mean() if len(order_checks) else 0

# =====================================
# ОСНОВНЫЕ ПОКАЗАТЕЛИ
# =====================================

st.subheader("Основные показатели")

col1, col2, col3 = st.columns(3)

col1.metric("Выручка", f"{total_revenue:,.0f} ₸")
col2.metric("Количество заказов", f"{total_orders:,}")
col3.metric("Количество клиентов", f"{total_customers:,}")

col4, col5, col6 = st.columns(3)

col4.metric("Средний чек", f"{average_check:,.0f} ₸")
col5.metric("Доля возвратов", f"{return_rate:.2f}%")
col6.metric("Количество строк", f"{len(filtered):,}")

st.divider()

# =====================================
# ГРАФИК 1. ВЫРУЧКА ПО МЕСЯЦАМ
# =====================================

st.subheader("📈 Выручка по месяцам")

if not paid.empty:
    monthly = (
        paid.groupby(paid["date"].dt.to_period("M"))["revenue"]
        .sum()
        .reset_index()
    )

    monthly["date"] = monthly["date"].astype(str)

    fig_monthly = px.line(
        monthly,
        x="date",
        y="revenue",
        markers=True,
        title="Изменение выручки по месяцам",
        labels={
            "date": "Месяц",
            "revenue": "Выручка, тенге"
        }
    )

    st.plotly_chart(fig_monthly, use_container_width=True)
else:
    st.info("Нет оплаченных продаж за выбранный период.")

# =====================================
# ГРАФИК 2. ТОП-10 ТОВАРОВ
# =====================================

st.subheader("🏆 ТОП-10 товаров")

if not paid.empty:
    top_products = (
        paid.groupby("product")["revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_products = px.bar(
        top_products.sort_values("revenue"),
        x="revenue",
        y="product",
        orientation="h",
        title="ТОП-10 товаров по выручке",
        labels={
            "revenue": "Выручка, тенге",
            "product": "Товар"
        }
    )

    st.plotly_chart(fig_products, use_container_width=True)
else:
    st.info("Нет данных для рейтинга товаров.")

# =====================================
# ГРАФИК 3. ДОЛИ КАТЕГОРИЙ
# =====================================

st.subheader("📦 Доли категорий")

if not paid.empty:
    category_data = (
        paid.groupby("category")["revenue"]
        .sum()
        .reset_index()
    )

    fig_categories = px.pie(
        category_data,
        names="category",
        values="revenue",
        title="Доля категорий в выручке"
    )

    st.plotly_chart(fig_categories, use_container_width=True)
else:
    st.info("Нет данных для диаграммы категорий.")

# =====================================
# ГРАФИК 4. РАСПРЕДЕЛЕНИЕ ЧЕКОВ
# =====================================

st.subheader("💰 Распределение чеков")

if not order_checks.empty:
    checks_df = order_checks.reset_index()
    checks_df.columns = ["order_id", "check"]

    fig_checks = px.histogram(
        checks_df,
        x="check",
        nbins=30,
        title="Распределение суммы заказов",
        labels={
            "check": "Сумма заказа, тенге",
            "count": "Количество заказов"
        }
    )

    st.plotly_chart(fig_checks, use_container_width=True)
else:
    st.info("Нет оплаченных заказов для распределения чеков.")

# =====================================
# ТАБЛИЦА ПРОДАЖ
# =====================================

st.subheader("📋 Таблица продаж")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

# =====================================
# СКАЧИВАНИЕ ДАННЫХ
# =====================================

csv_data = filtered.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="📥 Скачать данные CSV",
    data=csv_data,
    file_name="filtered_sales_100k.csv",
    mime="text/csv"
)

st.success("Дашборд успешно загружен!")
st.caption("Примечание: данные синтетические, созданы программно.")

# =====================================
# ОТЧЁТ ОБ ОЧИСТКЕ ДАННЫХ
# =====================================

import json
from pathlib import Path

st.divider()
st.subheader("🧹 Качество и очистка данных")

report_path = Path("data/clean/cleaning_report.json")

if report_path.exists():
    with open(report_path, encoding="utf-8") as file:
        cleaning_report = json.load(file)

    rejected_percent = cleaning_report["rejected_percent"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Доля отклонённых строк",
        f"{rejected_percent:.2f}%"
    )
    col2.metric(
        "Дубликаты",
        f'{cleaning_report["duplicates"]:,}'
    )
    col3.metric(
        "Карантин",
        f'{cleaning_report["quarantine"]:,}'
    )

    report_bytes = report_path.read_bytes()

    st.download_button(
        "📥 Скачать JSON-отчёт очистки",
        data=report_bytes,
        file_name="cleaning_report.json",
        mime="application/json"
    )
else:
    st.warning("Отчёт очистки пока не найден.")
