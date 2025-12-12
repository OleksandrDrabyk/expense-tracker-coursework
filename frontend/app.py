import streamlit as st
import requests
import pandas as pd
from datetime import date
import os

# Налаштування API
API_URL = os.getenv("API_URL", "http://localhost:8000/expenses/")

# Налаштування сторінки
st.set_page_config(page_title="Трекер Витрат", page_icon="💰", layout="wide")


CURRENCY = "₴"


CATEGORIES = [
    "Оберіть категорію", 
    "Їжа", 
    "Транспорт", 
    "Розваги", 
    "Покупки", 
    "Комунальні послуги", 
    "Здоров'я",
    "Освіта", 
    "Інше"
]

PAYMENT_METHODS = [
    "Оберіть метод оплати", 
    "Готівка", 
    "Кредитна картка", 
    "Дебетова картка", 
    "Переказ", 
    "Інтернет-банкінг"
]

MONTHS_UA = {
    "January": "Січень",
    "February": "Лютий",
    "March": "Березень",
    "April": "Квітень",
    "May": "Травень",
    "June": "Червень",
    "July": "Липень",
    "August": "Серпень",
    "September": "Вересень",
    "October": "Жовтень",
    "November": "Листопад",
    "December": "Грудень"
}

# Вкладки
tab1, tab2, tab3 = st.tabs([
    "📝 Додати витрату",
    "📊 Перегляд витрат",
    "📈 Аналітика"
])

active_tab = st.session_state.get("active_tab", "Додати витрату")

# ✅ Вкладка 1: Додавання/Редагування
with tab1:
    st.title("📝 Додати або редагувати витрату")

    selected_date = st.date_input("📅 Оберіть дату", max_value=date.today())

    try:
        response = requests.get(API_URL)
        edit_data = []
        if response.status_code == 200:
            all_expenses = response.json()
            edit_data = [exp for exp in all_expenses if exp["date"] == str(selected_date)]
        else:
            st.error("🚫 Не вдалося отримати дані про витрати.")
    except requests.exceptions.RequestException:
        st.error("🔌 Помилка підключення до API.")
        edit_data = []

    # Відображення існуючих записів
    if edit_data:
        st.subheader(f"📌 Витрати за {selected_date.strftime('%d.%m.%Y')}")
        for i, exp in enumerate(edit_data, 1):
            col1, col2 = st.columns([0.85, 0.15])
            with col1:
                st.markdown(f"**{i}. {exp['category']}** | {exp['amount']} {CURRENCY} | {exp['payment_method']}  \n*{exp['description']}*")
            with col2:
                if st.button("✏️ Редаг.", key=f"edit_{exp['id']}"):
                    st.session_state.editing = True
                    st.session_state.edit_id = exp["id"]
                    if exp["category"] in CATEGORIES:
                        st.session_state.category = exp["category"]
                    if exp["payment_method"] in PAYMENT_METHODS:
                        st.session_state.payment_method = exp["payment_method"]
                    
                    st.session_state.amount = exp["amount"]
                    st.session_state.description = exp["description"]
                    st.rerun()
    else:
        st.info("На цю дату записів ще немає.")

    st.subheader("➕ Введіть дані про витрату")

    # Стан редагування
    editing = st.session_state.get("editing", False)
    edit_id = st.session_state.get("edit_id", None)

    # Форма
    current_cat = st.session_state.get("category", "Оберіть категорію")
    cat_index = CATEGORIES.index(current_cat) if current_cat in CATEGORIES else 0
    
    category = st.selectbox("Категорія", options=CATEGORIES, index=cat_index, key="category")
    
    default_amount = st.session_state.get("amount", 0.01)
    amount = st.number_input(f"Сума ({CURRENCY})", min_value=0.01, format="%.2f", value=default_amount, key="amount")
    
    current_pm = st.session_state.get("payment_method", "Оберіть метод оплати")
    pm_index = PAYMENT_METHODS.index(current_pm) if current_pm in PAYMENT_METHODS else 0
    
    payment_method = st.selectbox("Метод оплати", options=PAYMENT_METHODS, index=pm_index, key="payment_method")
    description = st.text_area("Опис / Коментар", value=st.session_state.get("description", ""), key="description")

    if editing:
        if st.button("✅ Оновити запис"):
            updated_data = {
                "date": str(selected_date),
                "category": category,
                "amount": amount,
                "payment_method": payment_method,
                "description": description
            }
            try:
                response = requests.put(API_URL + str(edit_id), json=updated_data)
                if response.status_code == 200:
                    st.success("✅ Запис успішно оновлено!")
                    for k in ["editing", "edit_id", "category", "amount", "payment_method", "description"]:
                        st.session_state.pop(k, None)
                    st.rerun()
                else:
                    st.error("🚫 Помилка оновлення.")
            except requests.exceptions.RequestException:
                 st.error("🔌 Помилка з'єднання з сервером.")
    else:
        if st.button("➕ Додати витрату"):
            if category == "Оберіть категорію" or payment_method == "Оберіть метод оплати":
                st.error("Будь ласка, оберіть коректну категорію та метод оплати.")
            else:
                expense_data = {
                    "date": str(selected_date),
                    "category": category,
                    "amount": amount,
                    "payment_method": payment_method,
                    "description": description
                }
                try:
                    response = requests.post(API_URL, json=expense_data)
                    if response.status_code == 200:
                        st.success("✅ Витрату додано успішно!")
                        st.rerun()
                    else:
                        st.error("🚫 Не вдалося додати витрату.")
                except requests.exceptions.RequestException:
                    st.error("🔌 Помилка з'єднання з сервером.")

# ✅ Вкладка 2: Перегляд списку 
with tab2:
    st.title("📊 Перегляд усіх витрат")

    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            expenses = response.json()

            if expenses:
                df = pd.DataFrame(expenses)
                df['date'] = pd.to_datetime(df['date'])
                
               
                df.drop(columns=[col for col in ['Unnamed: 0', 'id'] if col in df.columns], inplace=True)
                
                
                df_display = df.rename(columns={
                    'date': 'Дата',
                    'category': 'Категорія',
                    'amount': f'Сума ({CURRENCY})',
                    'payment_method': 'Метод оплати',
                    'description': 'Опис'
                })

                st.subheader("📆 Фільтр за датою")
                # Визначаємо межі для календаря
                min_date = df['date'].min().date()
                max_date = df['date'].max().date()

                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    start_date = st.date_input("Початкова дата", value=min_date, min_value=min_date, max_value=max_date)
                with col_d2:
                    end_date = st.date_input("Кінцева дата", value=max_date, min_value=min_date, max_value=max_date)

                if start_date > end_date:
                    st.error("❌ Початкова дата не може бути пізніше кінцевої.")
                else:
                    # Фільтруємо дані (використовуємо оригінальний df для коректного порівняння дат)
                    mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)
                    filtered_df = df_display[mask]

                    if not filtered_df.empty:
                        st.subheader(f"🗂️ Витрати з {start_date} по {end_date}")
                        
                        
                        
                        display_df = filtered_df.copy()
                        display_df['Дата'] = display_df['Дата'].dt.strftime('%Y-%m-%d')
                       
                        st.dataframe(
                            display_df.style.format({f'Сума ({CURRENCY})': '{:.2f}'}), 
                            use_container_width=True,
                            hide_index=True
                        )

                        @st.cache_data
                        def convert_df(df):
                            return df.to_csv(index=False).encode('utf-8-sig')

                        # Завантажуємо CSV теж із гарною датою
                        csv = convert_df(display_df)
                        st.download_button(
                            label="💾 Завантажити CSV",
                            data=csv,
                            file_name=f'expenses_{start_date}_to_{end_date}.csv',
                            mime='text/csv',
                        )
                    else:
                        st.warning("За обраний період витрат не знайдено.")
            else:
                st.warning("База даних порожня.")
        else:
            st.error("🚫 Не вдалося підключитися до бази даних.")
    except requests.exceptions.RequestException:
        st.error("🔌 Помилка з'єднання з сервером.")


with tab3:
    st.title("📈 Аналітика витрат")

  
    MONTHS_UA = {
        "January": "Січень", "February": "Лютий", "March": "Березень",
        "April": "Квітень", "May": "Травень", "June": "Червень",
        "July": "Липень", "August": "Серпень", "September": "Вересень",
        "October": "Жовтень", "November": "Листопад", "December": "Грудень"
    }

    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            expenses = response.json()

            if expenses:
                df = pd.DataFrame(expenses)
                df['date'] = pd.to_datetime(df['date'])

                # 1. Графік по місяцях (Стовпчастий інтерактивний)
                st.subheader("📅 Динаміка витрат по місяцях")
                
                # Створюємо формат "Рік-Місяць" для правильного сортування
                df['month_period'] = df['date'].dt.strftime('%Y-%m')
                monthly_expenses = df.groupby('month_period')['amount'].sum()
                
                st.bar_chart(monthly_expenses, color="#4CAF50", x_label="Місяць (Рік-Номер)", y_label=f"Сума ({CURRENCY})")

                # 2. Детальний аналіз
                st.subheader("🧭 Детальний аналіз")

                
                df['month_en'] = df['date'].dt.strftime('%B')
                df['year'] = df['date'].dt.strftime('%Y')
                
                
                df['month_str'] = df['month_en'].map(MONTHS_UA) + " " + df['year']

                
                unique_months = df.sort_values('date')['month_str'].unique()
                
                
                now = pd.Timestamp.now()
                current_month_en = now.strftime('%B')
                current_year = now.strftime('%Y')
                current_month_ua = f"{MONTHS_UA.get(current_month_en)} {current_year}"

                
                default_index = list(unique_months).index(current_month_ua) if current_month_ua in unique_months else 0

                selected_month = st.selectbox("📆 Оберіть місяць для аналізу", unique_months, index=default_index)
              

                filtered_df = df[df['month_str'] == selected_month]

                if filtered_df.empty:
                    st.warning(f"Немає даних для {selected_month}.")
                else:
                    total_amount = filtered_df['amount'].sum()
                    st.markdown(f"**💰 Всього витрачено за {selected_month}: {total_amount:.2f} {CURRENCY}**")

                    col1, col2 = st.columns(2)

                    # По категоріях
                    with col1:
                        st.markdown("#### 🏷️ По категоріях")
                        category_expenses = filtered_df.groupby('category')['amount'].sum().sort_values(ascending=True)
                        st.bar_chart(category_expenses, horizontal=True, color="#FF9800", x_label=f"Сума ({CURRENCY})")

                    # По методах оплати
                    with col2:
                        st.markdown("#### 💳 По методах оплати")
                        payment_expenses = filtered_df.groupby('payment_method')['amount'].sum().sort_values(ascending=True)
                        st.bar_chart(payment_expenses, horizontal=True, color="#2196F3", x_label=f"Сума ({CURRENCY})")

            else:
                st.warning("Немає даних для аналізу.")
        else:
            st.error("🚫 Не вдалося отримати дані.")
    except requests.exceptions.RequestException:
        st.error("🔌 Помилка з'єднання з сервером.")