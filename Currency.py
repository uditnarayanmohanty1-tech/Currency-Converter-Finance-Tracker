import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from datetime import datetime
import json

# ── Exchange Rates (Offline fallback) ────────────────────────
RATES_TO_USD = {
    "USD": 1.0, "INR": 83.5, "EUR": 0.92, "GBP": 0.79,
    "JPY": 149.5, "CAD": 1.36, "AUD": 1.53, "CHF": 0.89,
    "CNY": 7.24, "SGD": 1.34, "AED": 3.67, "SAR": 3.75,
    "MYR": 4.72, "THB": 35.1, "KRW": 1325.0, "BRL": 4.97,
    "MXN": 17.2, "ZAR": 18.6, "TRY": 30.5, "SEK": 10.4,
    "NOK": 10.6, "DKK": 6.88, "NZD": 1.63, "HKD": 7.82,
    "IDR": 15600, "PHP": 56.5, "PKR": 278.0, "BDT": 110.0,
    "NPR": 133.5, "LKR": 325.0
}

CURRENCY_NAMES = {
    "USD": "🇺🇸 US Dollar", "INR": "🇮🇳 Indian Rupee",
    "EUR": "🇪🇺 Euro", "GBP": "🇬🇧 British Pound",
    "JPY": "🇯🇵 Japanese Yen", "CAD": "🇨🇦 Canadian Dollar",
    "AUD": "🇦🇺 Australian Dollar", "CHF": "🇨🇭 Swiss Franc",
    "CNY": "🇨🇳 Chinese Yuan", "SGD": "🇸🇬 Singapore Dollar",
    "AED": "🇦🇪 UAE Dirham", "SAR": "🇸🇦 Saudi Riyal",
    "MYR": "🇲🇾 Malaysian Ringgit", "THB": "🇹🇭 Thai Baht",
    "KRW": "🇰🇷 South Korean Won", "BRL": "🇧🇷 Brazilian Real",
    "MXN": "🇲🇽 Mexican Peso", "ZAR": "🇿🇦 South African Rand",
    "TRY": "🇹🇷 Turkish Lira", "SEK": "🇸🇪 Swedish Krona",
    "NOK": "🇳🇴 Norwegian Krone", "DKK": "🇩🇰 Danish Krone",
    "NZD": "🇳🇿 New Zealand Dollar", "HKD": "🇭🇰 Hong Kong Dollar",
    "IDR": "🇮🇩 Indonesian Rupiah", "PHP": "🇵🇭 Philippine Peso",
    "PKR": "🇵🇰 Pakistani Rupee", "BDT": "🇧🇩 Bangladeshi Taka",
    "NPR": "🇳🇵 Nepalese Rupee", "LKR": "🇱🇰 Sri Lankan Rupee"
}

def convert(amount, from_cur, to_cur):
    amount_usd = amount / RATES_TO_USD[from_cur]
    return amount_usd * RATES_TO_USD[to_cur]

# ── App ───────────────────────────────────────────────────────
st.set_page_config(page_title="Currency Converter", page_icon="💱", layout="wide")
st.title("💱 Currency Converter & Finance Tracker")
st.caption("Day 11 of 30-Day AI/ML Challenge by Udit Narayan Mohanty")
st.divider()

# Session state for expense tracking
if 'expenses' not in st.session_state:
    st.session_state.expenses = []

tab1, tab2, tab3, tab4 = st.tabs([
    "💱 Converter", "📊 Compare Currencies", "💸 Expense Tracker", "🧮 Budget Calculator"
])

# ── Tab 1: Converter ──────────────────────────────────────────
with tab1:
    st.subheader("💱 Currency Converter")

    col1, col2, col3 = st.columns(3)
    with col1:
        amount = st.number_input("💰 Amount", min_value=0.01, value=1000.0, step=100.0)
    with col2:
        from_cur = st.selectbox("From", list(CURRENCY_NAMES.keys()),
                                format_func=lambda x: CURRENCY_NAMES[x],
                                index=list(CURRENCY_NAMES.keys()).index("INR"))
    with col3:
        to_cur = st.selectbox("To", list(CURRENCY_NAMES.keys()),
                              format_func=lambda x: CURRENCY_NAMES[x],
                              index=list(CURRENCY_NAMES.keys()).index("USD"))

    if st.button("🔄 Convert", use_container_width=True):
        result = convert(amount, from_cur, to_cur)
        rate = convert(1, from_cur, to_cur)

        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(f"💰 {from_cur}", f"{amount:,.2f}")
        with col2:
            st.success(f"### = {result:,.4f} {to_cur}")
        with col3:
            st.metric("📊 Exchange Rate", f"1 {from_cur} = {rate:.4f} {to_cur}")

        # Multi-currency conversion
        st.divider()
        st.subheader(f"🌍 {amount} {from_cur} in Other Currencies")
        popular = ["USD", "EUR", "GBP", "JPY", "INR", "AED", "SGD", "AUD", "CAD", "CNY"]
        multi_data = []
        for cur in popular:
            if cur != from_cur:
                val = convert(amount, from_cur, cur)
                multi_data.append({
                    "Currency": CURRENCY_NAMES[cur],
                    "Code": cur,
                    "Value": round(val, 2)
                })

        multi_df = pd.DataFrame(multi_data)
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(multi_df, use_container_width=True)
        with col2:
            fig = px.bar(multi_df, x='Code', y='Value',
                        color='Value',
                        color_continuous_scale='Viridis',
                        template='plotly_dark')
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: Compare ────────────────────────────────────────────
with tab2:
    st.subheader("📊 Compare Currency Strengths vs USD")

    selected_currencies = st.multiselect(
        "Select currencies to compare:",
        list(CURRENCY_NAMES.keys()),
        default=["INR", "EUR", "GBP", "JPY", "AED", "CNY", "AUD", "CAD"],
        format_func=lambda x: CURRENCY_NAMES[x]
    )

    if selected_currencies:
        compare_data = []
        for cur in selected_currencies:
            rate = RATES_TO_USD[cur]
            compare_data.append({
                "Currency": CURRENCY_NAMES[cur],
                "Code": cur,
                "Units per USD": rate,
                "USD per Unit": round(1/rate, 6)
            })

        compare_df = pd.DataFrame(compare_data)

        col1, col2 = st.columns(2)
        with col1:
            st.write("**Units per 1 USD**")
            fig1 = px.bar(compare_df, x='Code', y='Units per USD',
                         color='Units per USD',
                         color_continuous_scale='Blues',
                         template='plotly_dark')
            fig1.update_layout(height=350)
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.write("**USD value of 1 unit**")
            fig2 = px.pie(compare_df, values='USD per Unit', names='Code',
                         template='plotly_dark', hole=0.4)
            fig2.update_layout(height=350)
            st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(compare_df, use_container_width=True)

# ── Tab 3: Expense Tracker ────────────────────────────────────
with tab3:
    st.subheader("💸 Expense Tracker")

    col1, col2 = st.columns(2)
    with col1:
        expense_name = st.text_input("📝 Expense Name", placeholder="e.g. Hotel booking")
        expense_amount = st.number_input("💰 Amount", min_value=0.01, value=100.0)
    with col2:
        expense_currency = st.selectbox("Currency", list(CURRENCY_NAMES.keys()),
                                        format_func=lambda x: CURRENCY_NAMES[x])
        expense_category = st.selectbox("📂 Category",
                                        ["🍔 Food", "✈️ Travel", "🏨 Hotel",
                                         "🛍️ Shopping", "🎮 Entertainment", "💊 Medical", "📚 Education", "🔧 Other"])

    if st.button("➕ Add Expense", use_container_width=True):
        if expense_name.strip():
            amount_inr = convert(expense_amount, expense_currency, "INR")
            amount_usd = convert(expense_amount, expense_currency, "USD")
            st.session_state.expenses.append({
                "Name": expense_name,
                "Amount": expense_amount,
                "Currency": expense_currency,
                "Category": expense_category,
                "In INR": round(amount_inr, 2),
                "In USD": round(amount_usd, 2),
                "Date": datetime.now().strftime("%d %b %Y")
            })
            st.success(f"✅ Added: {expense_name} — {expense_amount} {expense_currency}")

    if st.session_state.expenses:
        st.divider()
        expenses_df = pd.DataFrame(st.session_state.expenses)

        total_inr = expenses_df['In INR'].sum()
        total_usd = expenses_df['In USD'].sum()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💰 Total (INR)", f"₹{total_inr:,.2f}")
        with col2:
            st.metric("💵 Total (USD)", f"${total_usd:,.2f}")
        with col3:
            st.metric("📊 Total Expenses", len(st.session_state.expenses))

        col1, col2 = st.columns(2)
        with col1:
            cat_data = expenses_df.groupby('Category')['In INR'].sum().reset_index()
            fig = px.pie(cat_data, values='In INR', names='Category',
                        template='plotly_dark', hole=0.4,
                        title="Spending by Category")
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.dataframe(expenses_df[['Name', 'Amount', 'Currency', 'In INR', 'Category', 'Date']],
                        use_container_width=True)

        if st.button("🗑️ Clear All Expenses"):
            st.session_state.expenses = []
            st.rerun()

# ── Tab 4: Budget Calculator ──────────────────────────────────
with tab4:
    st.subheader("🧮 Trip Budget Calculator")
    st.write("Planning a trip? Calculate your total budget!")

    destination_currency = st.selectbox(
        "🌍 Destination Currency",
        list(CURRENCY_NAMES.keys()),
        format_func=lambda x: CURRENCY_NAMES[x],
        index=list(CURRENCY_NAMES.keys()).index("USD")
    )

    home_currency = st.selectbox(
        "🏠 Your Home Currency",
        list(CURRENCY_NAMES.keys()),
        format_func=lambda x: CURRENCY_NAMES[x],
        index=list(CURRENCY_NAMES.keys()).index("INR")
    )

    st.divider()
    st.write("**Enter your daily budget estimates:**")

    col1, col2 = st.columns(2)
    with col1:
        hotel = st.number_input(f"🏨 Hotel per night ({destination_currency})", value=100.0)
        food = st.number_input(f"🍔 Food per day ({destination_currency})", value=50.0)
        transport = st.number_input(f"🚌 Transport per day ({destination_currency})", value=30.0)
    with col2:
        activities = st.number_input(f"🎮 Activities per day ({destination_currency})", value=40.0)
        shopping = st.number_input(f"🛍️ Shopping total ({destination_currency})", value=200.0)
        days = st.number_input("📅 Number of Days", value=7, min_value=1)

    if st.button("🧮 Calculate Budget", use_container_width=True):
        daily = hotel + food + transport + activities
        total_dest = (daily * days) + shopping
        total_home = convert(total_dest, destination_currency, home_currency)

        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📅 Daily Budget", f"{daily:,.2f} {destination_currency}")
        with col2:
            st.metric(f"💰 Total ({destination_currency})", f"{total_dest:,.2f}")
        with col3:
            st.success(f"### 🏠 Total ({home_currency})\n# {total_home:,.2f}")

        breakdown = pd.DataFrame({
            'Category': ['🏨 Hotel', '🍔 Food', '🚌 Transport', '🎮 Activities', '🛍️ Shopping'],
            'Amount': [hotel*days, food*days, transport*days, activities*days, shopping]
        })

        fig = px.pie(breakdown, values='Amount', names='Category',
                    template='plotly_dark', hole=0.4,
                    title="Budget Breakdown")
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption("Built with Python + Streamlit + Plotly | Udit Narayan Mohanty")