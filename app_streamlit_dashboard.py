# ============================================================
# Streamlit Dashboard - Global Electronics Retailer
# Jalankan dengan perintah:
# streamlit run app_streamlit_dashboard.py
# ============================================================

from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title='Global Electronics Retail Dashboard',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='expanded'
)

# --- UI/UX UPGRADE: Modern Clean Tech Theme ---
CUSTOM_CSS = """
<style>
    /* Background utama yang sangat bersih */
    .main {
        background-color: #f8fafc;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    
    /* Hero Card bergaya modern dengan aksen border kiri */
    .hero-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 6px solid #3b82f6;
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 0.2rem;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        color: #64748b;
        font-size: 1.05rem;
        font-weight: 400;
    }
    
    /* KPI Card dengan hover effect */
    .metric-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        border: 1px solid #e2e8f0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #0f172a;
    }
    
    /* Section Title bergaya profesional */
    .section-title {
        font-size: 1.35rem;
        font-weight: 700;
        color: #1e293b;
        margin-top: 1rem;
        margin-bottom: 1.2rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e2e8f0;
    }
    
    /* Sidebar bersih */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        padding-top: 10px;
        padding-bottom: 10px;
        font-weight: 600;
        color: #64748b;
    }
    .stTabs [aria-selected="true"] {
        color: #3b82f6 !important;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

REQUIRED_FILES = {
    'Sales.csv': 'sales',
    'Customers.csv': 'customers',
    'Products.csv': 'products',
    'Stores.csv': 'stores',
    'Exchange_Rates.csv': 'exchange_rates',
    'Data_Dictionary.csv': 'dictionary'
}

# Palet warna modern (Tailwind inspired: Blue, Emerald, Amber, Rose, Violet, Cyan)
PALETTE = ['#3b82f6', '#10b981', '#f59e0b', '#f43f5e', '#8b5cf6', '#06b6d4']

def clean_currency(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
              .str.replace('$', '', regex=False)
              .str.replace(',', '', regex=False)
              .str.strip()
              .replace('', np.nan)
              .astype(float)
    )

def load_data_from_folder(folder: Path):
    missing = [f for f in REQUIRED_FILES if not (folder / f).exists()]
    if missing:
        raise FileNotFoundError(f'File belum lengkap di folder {folder}: {missing}')

    sales = pd.read_csv(folder / 'Sales.csv', parse_dates=['Order Date', 'Delivery Date'], encoding='latin1')
    customers = pd.read_csv(folder / 'Customers.csv', parse_dates=['Birthday'], encoding='latin1')
    products = pd.read_csv(folder / 'Products.csv', encoding='latin1')
    stores = pd.read_csv(folder / 'Stores.csv', parse_dates=['Open Date'], encoding='latin1')
    exchange_rates = pd.read_csv(folder / 'Exchange_Rates.csv', parse_dates=['Date'], encoding='latin1')
    dictionary = pd.read_csv(folder / 'Data_Dictionary.csv', encoding='latin1')
    return sales, customers, products, stores, exchange_rates, dictionary

def load_data_from_uploads(uploaded_files):
    file_map = {f.name: f for f in uploaded_files}
    missing = [f for f in REQUIRED_FILES if f not in file_map]
    if missing:
        raise ValueError(f'File upload belum lengkap: {missing}')

    sales = pd.read_csv(file_map['Sales.csv'], parse_dates=['Order Date', 'Delivery Date'], encoding='latin1')
    customers = pd.read_csv(file_map['Customers.csv'], parse_dates=['Birthday'], encoding='latin1')
    products = pd.read_csv(file_map['Products.csv'], encoding='latin1')
    stores = pd.read_csv(file_map['Stores.csv'], parse_dates=['Open Date'], encoding='latin1')
    exchange_rates = pd.read_csv(file_map['Exchange_Rates.csv'], parse_dates=['Date'], encoding='latin1')
    dictionary = pd.read_csv(file_map['Data_Dictionary.csv'], encoding='latin1')
    return sales, customers, products, stores, exchange_rates, dictionary

def prepare_data(sales, customers, products, stores, exchange_rates, dictionary):
    products = products.copy()
    stores = stores.copy()
    customers = customers.copy()

    products['Unit Cost USD'] = clean_currency(products['Unit Cost USD'])
    products['Unit Price USD'] = clean_currency(products['Unit Price USD'])

    stores = stores.rename(columns={
        'Country': 'Store Country',
        'State': 'Store State',
        'Open Date': 'Store Open Date'
    })

    customers = customers.rename(columns={
        'Country': 'Customer Country',
        'State': 'Customer State',
        'City': 'Customer City',
        'Continent': 'Customer Continent'
    })

    fact = (
        sales
        .merge(products[['ProductKey', 'Product Name', 'Brand', 'Color', 'Subcategory', 'Category', 'Unit Cost USD', 'Unit Price USD']],
               on='ProductKey', how='left')
        .merge(customers[['CustomerKey', 'Gender', 'Name', 'Customer City', 'State Code', 'Customer State', 'Zip Code', 'Customer Country', 'Customer Continent', 'Birthday']],
               on='CustomerKey', how='left')
        .merge(stores[['StoreKey', 'Store Country', 'Store State', 'Square Meters', 'Store Open Date']],
               on='StoreKey', how='left')
    )

    fact['Sales Channel'] = np.where(
        (fact['StoreKey'] == 0) | (fact['Store Country'].astype(str).str.lower() == 'online'),
        'Online',
        'In-Store'
    )
    fact['Revenue USD'] = fact['Quantity'] * fact['Unit Price USD']
    fact['COGS USD'] = fact['Quantity'] * fact['Unit Cost USD']
    fact['Gross Profit USD'] = fact['Revenue USD'] - fact['COGS USD']
    fact['Delivery Days'] = (fact['Delivery Date'] - fact['Order Date']).dt.days
    fact['Year'] = fact['Order Date'].dt.year
    fact['Month'] = fact['Order Date'].dt.month
    fact['Month Name'] = fact['Order Date'].dt.strftime('%b')
    fact['YearMonth'] = fact['Order Date'].dt.to_period('M').astype(str)

    order_summary = (
        fact.groupby('Order Number', as_index=False)
            .agg(
                Order_Date=('Order Date', 'min'),
                Sales_Channel=('Sales Channel', 'first'),
                CustomerKey=('CustomerKey', 'first'),
                Revenue_USD=('Revenue USD', 'sum'),
                COGS_USD=('COGS USD', 'sum'),
                Gross_Profit_USD=('Gross Profit USD', 'sum'),
                Total_Quantity=('Quantity', 'sum'),
                Distinct_Products=('ProductKey', 'nunique'),
                Delivery_Days=('Delivery Days', 'mean')
            )
    )
    order_summary['YearMonth'] = order_summary['Order_Date'].dt.to_period('M').astype(str)
    order_summary['Year'] = order_summary['Order_Date'].dt.year
    order_summary['Month'] = order_summary['Order_Date'].dt.month

    return fact, order_summary, customers, products, stores, exchange_rates, dictionary

def metric_card(label, value):
    st.markdown(
        f"""
        <div class='metric-card'>
            <div class='metric-label'>{label}</div>
            <div class='metric-value'>{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def format_currency(x):
    return f"USD {x:,.2f}"

def format_int(x):
    return f"{int(x):,}"


# ------------------------------------------------------------
# Sidebar - data source & Filters
# ------------------------------------------------------------
st.sidebar.title('⚙️ Data & Filter')
source_mode = st.sidebar.radio(
    'Sumber data',
    ['Gunakan folder lokal /Users/dimaswahyusaputra/Documents/00. 🎓 KULIAH/SEM 6/Analitika Bisnis/Dashboard', 'Upload 6 file CSV'],
    index=0
)

try:
    if source_mode == 'Gunakan folder lokal /Users/dimaswahyusaputra/Documents/00. 🎓 KULIAH/SEM 6/Analitika Bisnis/Dashboard':
        default_folder = Path('/Users/dimaswahyusaputra/Documents/00. 🎓 KULIAH/SEM 6/Analitika Bisnis/Dashboard')
        sales, customers, products, stores, exchange_rates, dictionary = load_data_from_folder(default_folder)
        st.sidebar.success('Data berhasil dimuat dari folder lokal.')
    else:
        uploaded_files = st.sidebar.file_uploader(
            'Upload keenam file CSV',
            type=['csv'],
            accept_multiple_files=True,
            help='Upload: Sales, Customers, Products, Stores, Exchange_Rates, dan Data_Dictionary'
        )
        if not uploaded_files:
            st.info('Silakan upload keenam file CSV untuk menampilkan dashboard.')
            st.stop()
        sales, customers, products, stores, exchange_rates, dictionary = load_data_from_uploads(uploaded_files)
        st.sidebar.success('Data upload berhasil dimuat.')
except Exception as e:
    st.error(f'Gagal memuat data: {e}')
    st.stop()

fact, order_summary, customers, products, stores, exchange_rates, dictionary = prepare_data(
    sales, customers, products, stores, exchange_rates, dictionary
)

min_date = fact['Order Date'].min().date()
max_date = fact['Order Date'].max().date()
st.sidebar.markdown('---')
date_range = st.sidebar.date_input('Rentang tanggal order', value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

channel_options = sorted(fact['Sales Channel'].dropna().unique().tolist())
selected_channels = st.sidebar.multiselect('Sales channel', channel_options, default=channel_options)

category_options = sorted(fact['Category'].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect('Category', category_options, default=category_options)

country_options = sorted(fact['Customer Country'].dropna().unique().tolist())
selected_countries = st.sidebar.multiselect('Customer country', country_options, default=country_options)

filtered_fact = fact[
    (fact['Order Date'].dt.date >= start_date) &
    (fact['Order Date'].dt.date <= end_date) &
    (fact['Sales Channel'].isin(selected_channels)) &
    (fact['Category'].isin(selected_categories)) &
    (fact['Customer Country'].isin(selected_countries))
].copy()

filtered_orders = order_summary[
    (order_summary['Order_Date'].dt.date >= start_date) &
    (order_summary['Order_Date'].dt.date <= end_date) &
    (order_summary['Sales_Channel'].isin(selected_channels))
].copy()

valid_order_numbers = set(filtered_fact['Order Number'].unique())
filtered_orders = filtered_orders[filtered_orders['Order Number'].isin(valid_order_numbers)].copy()

# ------------------------------------------------------------
# Header
# ------------------------------------------------------------
st.markdown(
    """
    <div class='hero-card'>
        <div class='hero-title'>Global Electronics Retail</div>
        <div class='hero-subtitle'>Dashboard analitik interaktif untuk performa produk, segmentasi pelanggan, dan efisiensi logistik.</div>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_fact.empty or filtered_orders.empty:
    st.warning('Tidak ada data yang sesuai dengan filter saat ini. Silakan ubah filter di sidebar.')
    st.stop()

# ------------------------------------------------------------
# KPI Cards
# ------------------------------------------------------------
total_revenue = filtered_fact['Revenue USD'].sum()
total_orders = filtered_orders['Order Number'].nunique()
total_customers = filtered_fact['CustomerKey'].nunique()
aov = filtered_orders['Revenue_USD'].mean()
avg_delivery = filtered_fact['Delivery Days'].dropna().mean()
gross_profit = filtered_fact['Gross Profit USD'].sum()

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    metric_card('Total Revenue', format_currency(total_revenue))
with c2:
    metric_card('Total Orders', format_int(total_orders))
with c3:
    metric_card('Customers', format_int(total_customers))
with c4:
    metric_card('Avg. Order Val', format_currency(aov))
with c5:
    metric_card('Avg Delivery', f"{avg_delivery:.1f} hari" if pd.notna(avg_delivery) else 'N/A')
with c6:
    metric_card('Gross Profit', format_currency(gross_profit))

st.markdown('<br>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    '📈 Overview', '🛍️ Produk & Pelanggan', '📅 Seasonality', '🚚 Delivery', '💻 AOV Channel', '💾 Raw Data'
])

# Menyamakan style layout Plotly
layout_config = dict(
    template='plotly_white',
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)'
)

with tab1:
    st.markdown("<div class='section-title'>Ringkasan Tren Bisnis</div>", unsafe_allow_html=True)
    monthly = (
        filtered_orders.groupby('YearMonth', as_index=False)
                       .agg(Order_Volume=('Order Number', 'nunique'), Revenue_USD=('Revenue_USD', 'sum'))
    )
    monthly['YearMonth'] = pd.to_datetime(monthly['YearMonth'])
    monthly = monthly.sort_values('YearMonth')

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=monthly['YearMonth'], y=monthly['Order_Volume'], name='Order Volume', marker_color='#bae6fd'), # Light blue
        secondary_y=False
    )
    fig.add_trace(
        go.Scatter(x=monthly['YearMonth'], y=monthly['Revenue_USD'], name='Revenue USD', mode='lines+markers', line=dict(color='#0ea5e9', width=3)), # Darker cyan/blue
        secondary_y=True
    )
    fig.update_layout(**layout_config, height=450, legend_orientation='h', legend=dict(y=1.1, x=0.5, xanchor='center'))
    fig.update_yaxes(title_text='Order Volume', secondary_y=False, showgrid=False)
    fig.update_yaxes(title_text='Revenue USD', secondary_y=True, showgrid=True, gridcolor='#f1f5f9')
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns([1.2, 0.8])
    with col_a:
        category_rev = filtered_fact.groupby('Category', as_index=False)['Revenue USD'].sum().sort_values('Revenue USD', ascending=True)
        fig_cat = px.bar(
            category_rev,
            x='Revenue USD', y='Category', orientation='h',
            title='Revenue per Category', color='Category', color_discrete_sequence=PALETTE
        )
        fig_cat.update_layout(**layout_config, height=380, showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)
    with col_b:
        channel_share = filtered_orders.groupby('Sales_Channel', as_index=False)['Revenue_USD'].sum()
        fig_donut = px.pie(
            channel_share, values='Revenue_USD', names='Sales_Channel', hole=0.6,
            title='Revenue Share by Channel', color_discrete_sequence=['#3b82f6', '#f59e0b']
        )
        fig_donut.update_traces(textposition='inside', textinfo='percent+label')
        fig_donut.update_layout(**layout_config, height=380, showlegend=False)
        st.plotly_chart(fig_donut, use_container_width=True)

with tab2:
    st.markdown("<div class='section-title'>Struktur Produk & Persebaran Wilayah</div>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        subcat = (
            filtered_fact.groupby(['Category', 'Subcategory'], as_index=False)['Revenue USD']
                         .sum()
                         .sort_values('Revenue USD', ascending=False)
        )
        fig_sun = px.sunburst(
            subcat,
            path=['Category', 'Subcategory'],
            values='Revenue USD',
            title='Hierarki Revenue (Category > Subcategory)',
            color='Revenue USD',
            color_continuous_scale='Blues'
        )
        fig_sun.update_layout(**layout_config, height=450)
        st.plotly_chart(fig_sun, use_container_width=True)
    with col_b:
        customer_country = (
            filtered_fact.groupby('Customer Country', as_index=False)['CustomerKey']
                         .nunique()
                         .rename(columns={'CustomerKey': 'Customers'})
                         .sort_values('Customers', ascending=True)
                         .tail(15) # Top 15
        )
        fig_country = px.bar(
            customer_country,
            x='Customers', y='Customer Country', orientation='h',
            title='Top 15 Negara Berdasarkan Jumlah Customer',
            color='Customers', color_continuous_scale='Teal'
        )
        fig_country.update_layout(**layout_config, height=450)
        st.plotly_chart(fig_country, use_container_width=True)

    continent = (
        filtered_fact.groupby('Customer Continent', as_index=False)['CustomerKey']
                     .nunique()
                     .rename(columns={'CustomerKey': 'Customers'})
                     .sort_values('Customers', ascending=False)
    )
    fig_cont = px.treemap(
        continent,
        path=['Customer Continent'],
        values='Customers',
        title='Komposisi Customer per Benua',
        color='Customers',
        color_continuous_scale='Blues'
    )
    fig_cont.update_layout(**layout_config, height=350)
    st.plotly_chart(fig_cont, use_container_width=True)

with tab3:
    st.markdown("<div class='section-title'>Analisis Seasonality & Waktu</div>", unsafe_allow_html=True)
    monthly = (
        filtered_orders.groupby('YearMonth', as_index=False)
                       .agg(Order_Volume=('Order Number', 'nunique'), Revenue_USD=('Revenue_USD', 'sum'))
    )
    monthly['YearMonth'] = pd.to_datetime(monthly['YearMonth'])
    monthly['Year'] = monthly['YearMonth'].dt.year
    monthly['Month'] = monthly['YearMonth'].dt.month
    monthly['Month_Name'] = monthly['YearMonth'].dt.strftime('%b')
    monthly = monthly.sort_values('YearMonth')

    seasonality = monthly.groupby('Month', as_index=False).agg(
        Avg_Order_Volume=('Order_Volume', 'mean'),
        Avg_Revenue_USD=('Revenue_USD', 'mean')
    )
    seasonality['Month_Name'] = pd.to_datetime(seasonality['Month'], format='%m').dt.strftime('%b')

    c1, c2 = st.columns(2)
    with c1:
        fig_season1 = px.bar(
            seasonality, x='Month_Name', y='Avg_Order_Volume',
            title='Rata-rata Volume Order Bulanan', color='Avg_Order_Volume', color_continuous_scale='Blues'
        )
        fig_season1.update_layout(**layout_config, height=380)
        st.plotly_chart(fig_season1, use_container_width=True)
    with c2:
        fig_season2 = px.bar(
            seasonality, x='Month_Name', y='Avg_Revenue_USD',
            title='Rata-rata Revenue Bulanan', color='Avg_Revenue_USD', color_continuous_scale='Teal'
        )
        fig_season2.update_layout(**layout_config, height=380)
        st.plotly_chart(fig_season2, use_container_width=True)

    heat = monthly.pivot(index='Year', columns='Month_Name', values='Revenue_USD')
    month_order = [m for m in ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'] if m in heat.columns]
    heat = heat.reindex(columns=month_order)
    fig_heat = px.imshow(
        heat,
        text_auto='.2s',
        color_continuous_scale='Blues',
        aspect='auto',
        title='Heatmap Performa Revenue (Tahun vs Bulan)'
    )
    fig_heat.update_layout(**layout_config, height=400)
    st.plotly_chart(fig_heat, use_container_width=True)

with tab4:
    st.markdown("<div class='section-title'>Kinerja Pengiriman (Delivery)</div>", unsafe_allow_html=True)
    delivery = filtered_fact.dropna(subset=['Delivery Days']).copy()
    if delivery.empty:
        st.info('Tidak ada data delivery yang tersedia pada filter saat ini.')
    else:
        monthly_delivery = delivery.groupby('YearMonth', as_index=False).agg(Avg_Delivery_Days=('Delivery Days', 'mean'))
        monthly_delivery['YearMonth'] = pd.to_datetime(monthly_delivery['YearMonth'])
        monthly_delivery = monthly_delivery.sort_values('YearMonth')

        c1, c2 = st.columns(2)
        with c1:
            fig_hist = px.histogram(
                delivery,
                x='Delivery Days', nbins=25,
                title='Distribusi Waktu Pengiriman (Hari)',
                color_discrete_sequence=['#8b5cf6'] # Violet
            )
            fig_hist.update_layout(**layout_config, height=380, bargap=0.1)
            st.plotly_chart(fig_hist, use_container_width=True)
        with c2:
            fig_deliv = px.line(
                monthly_delivery,
                x='YearMonth', y='Avg_Delivery_Days', markers=True,
                title='Tren Rata-rata Waktu Pengiriman',
                color_discrete_sequence=['#f43f5e'] # Rose
            )
            fig_deliv.update_layout(**layout_config, height=380)
            fig_deliv.update_traces(line=dict(width=3), marker=dict(size=8))
            fig_deliv.update_yaxes(showgrid=True, gridcolor='#f1f5f9')
            st.plotly_chart(fig_deliv, use_container_width=True)

with tab5:
    st.markdown("<div class='section-title'>Perbandingan: Online vs In-Store</div>", unsafe_allow_html=True)
    aov_df = (
        filtered_orders.groupby('Sales_Channel', as_index=False)
                       .agg(
                           Orders=('Order Number', 'nunique'),
                           Avg_Order_Value_USD=('Revenue_USD', 'mean'),
                           Median_Order_Value_USD=('Revenue_USD', 'median'),
                           Total_Revenue_USD=('Revenue_USD', 'sum')
                       )
    )

    c1, c2 = st.columns([0.8, 1.2])
    with c1:
        fig_aov = px.bar(
            aov_df,
            x='Sales_Channel', y='Avg_Order_Value_USD',
            title='AOV Berdasarkan Channel',
            color='Sales_Channel', color_discrete_sequence=['#3b82f6', '#f59e0b']
        )
        fig_aov.update_layout(**layout_config, height=380, showlegend=False)
        st.plotly_chart(fig_aov, use_container_width=True)
    with c2:
        fig_box = px.box(
            filtered_orders,
            x='Sales_Channel', y='Revenue_USD',
            color='Sales_Channel',
            title='Sebaran Order Value per Channel (Boxplot)',
            color_discrete_sequence=['#3b82f6', '#f59e0b']
        )
        fig_box.update_layout(**layout_config, height=380, showlegend=False)
        # Batasi sumbu Y agar outlier ekstrem tidak merusak visual
        fig_box.update_yaxes(range=[0, filtered_orders['Revenue_USD'].quantile(0.95)])
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown('**Tabel Ringkasan Metrik Channel**')
    st.dataframe(
        aov_df.style.format({
            'Avg_Order_Value_USD': 'USD {:,.2f}',
            'Median_Order_Value_USD': 'USD {:,.2f}',
            'Total_Revenue_USD': 'USD {:,.2f}',
            'Orders': '{:,.0f}'
        }),
        use_container_width=True
    )

with tab6:
    st.markdown("<div class='section-title'>Pratinjau Raw Data</div>", unsafe_allow_html=True)
    st.write('Menampilkan 500 baris pertama dari data yang sudah difilter:')
    st.dataframe(filtered_fact.head(500), use_container_width=True)

    csv_bytes = filtered_fact.to_csv(index=False).encode('utf-8')
    st.download_button(
        label='⬇️ Download Data Tersaring (CSV)',
        data=csv_bytes,
        file_name='filtered_retail_data.csv',
        mime='text/csv'
    )

st.markdown('---')
st.caption('Dibuat untuk kebutuhan Analisis Bisnis — Menggunakan tema Modern Tech dengan fokus pada legibilitas data.')