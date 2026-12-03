
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px

# Настройки страницы
st.set_page_config(
    page_title="Аналитика магазина",
    page_icon="📊",
    layout="wide"
)

# Создание базы данных
conn = sqlite3.connect("shop.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    category TEXT,
    price REAL,
    quantity INTEGER,
    date TEXT
)
""")

# Добавление тестовых данных, если база пустая
count = conn.execute(
    "SELECT COUNT(*) FROM sales"
).fetchone()[0]

if count == 0:
    data = [
        ("Ноутбук", "Электроника", 350000, 2, "2026-11-01"),
        ("Телефон", "Электроника", 250000, 3, "2026-11-02"),
        ("Мышь", "Аксессуары", 8000, 10, "2026-11-03"),
        ("Клавиатура", "Аксессуары", 15000, 5, "2026-11-04"),
        ("Монитор", "Электроника", 120000, 4, "2026-11-05"),
        ("Наушники", "Аксессуары", 25000, 7, "2026-11-06"),
        ("Планшет", "Электроника", 180000, 2, "2026-11-07"),
        ("Часы", "Аксессуары", 45000, 3, "2026-11-08"),
        ("Телефон", "Электроника", 250000, 2, "2026-11-09"),
        ("Мышь", "Аксессуары", 8000, 15, "2026-11-10")
    ]

    conn.executemany("""
    INSERT INTO sales
    (product, category, price, quantity, date)
    VALUES (?, ?, ?, ?, ?)
    """, data)

    conn.commit()

# Получение данных
df = pd.read_sql_query(
    "SELECT * FROM sales",
    conn
)

conn.close()

# Расчет выручки
df["revenue"] = df["price"] * df["quantity"]

# Заголовок
st.title("📊 Аналитика интернет-магазина")
st.write("Интерактивная система анализа продаж")

st.divider()

# Фильтры
st.sidebar.header("Фильтры")

categories = sorted(df["category"].unique())
products = sorted(df["product"].unique())

selected_categories = st.sidebar.multiselect(
    "Выберите категории",
    categories,
    default=categories
)

selected_products = st.sidebar.multiselect(
    "Выберите товары",
    products,
    default=products
)

# Фильтрация
filtered = df[
    (df["category"].isin(selected_categories)) &
    (df["product"].isin(selected_products))
]

# Показатели
st.subheader("Основные показатели")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Общая выручка",
    f'{filtered["revenue"].sum():,.0f} ₸'
)

col2.metric(
    "Продано товаров",
    int(filtered["quantity"].sum())
)

col3.metric(
    "Количество продаж",
    len(filtered)
)

average_price = (
    filtered["price"].mean()
    if not filtered.empty else 0
)

col4.metric(
    "Средняя цена",
    f"{average_price:,.0f} ₸"
)

st.divider()

if not filtered.empty:

    # График 1: Выручка по товарам
    st.subheader("Выручка по товарам")

    chart = (
        filtered.groupby("product", as_index=False)
        ["revenue"].sum()
    )

    fig1 = px.bar(
        chart,
        x="product",
        y="revenue",
        color="product",
        title="Доход от каждого товара",
        labels={
            "product": "Товар",
            "revenue": "Выручка (₸)"
        }
    )

    st.plotly_chart(fig1, use_container_width=True)

    # График 2: Категории
    st.subheader("Продажи по категориям")

    category_data = (
        filtered.groupby("category", as_index=False)
        ["quantity"].sum()
    )

    fig2 = px.pie(
        category_data,
        names="category",
        values="quantity",
        title="Распределение проданных товаров",
        hole=0.35
    )

    st.plotly_chart(fig2, use_container_width=True)

    # График 3: Выручка по датам
    st.subheader("Динамика выручки")

    date_data = (
        filtered.groupby("date", as_index=False)
        ["revenue"].sum()
    )

    fig3 = px.line(
        date_data,
        x="date",
        y="revenue",
        markers=True,
        title="Изменение выручки по датам",
        labels={
            "date": "Дата",
            "revenue": "Выручка (₸)"
        }
    )

    st.plotly_chart(fig3, use_container_width=True)

    # Таблица
    st.subheader("Таблица продаж")

    st.dataframe(
        filtered,
        use_container_width=True
    )

    # Экспорт CSV
    csv_data = filtered.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "📥 Скачать отчет CSV",
        csv_data,
        file_name="sales_report.csv",
        mime="text/csv"
    )

else:
    st.warning("Нет данных для выбранных фильтров")

st.divider()

st.caption("Проект: Аналитика интернет-магазина | Python + Streamlit")
