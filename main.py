"""
╔══════════════════════════════════════════════╗
║   GLOBAL ELECTRONICS RETAILER — DASHBOARD   ║
║   Jalankan: streamlit run dashboard.py       ║
╚══════════════════════════════════════════════╝
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")

# ─── PAGE CONFIG ────────────────────────────────────────
st.set_page_config(
    page_title="Global Electronics Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* ── Background ── */
.stApp {
    background: #0a0e1a;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% 0%, rgba(99,102,241,0.15) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(236,72,153,0.10) 0%, transparent 60%);
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0f1320 !important;
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * { color: #c8cde0 !important; }
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label,
section[data-testid="stSidebar"] .stSlider label { color: #7b82a0 !important; font-size: 11px; text-transform: uppercase; letter-spacing: 1px; }

/* ── Metric cards ── */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, rgba(255,255,255,0.04) 0%, rgba(255,255,255,0.01) 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 20px !important;
    backdrop-filter: blur(10px);
    transition: transform .2s, border-color .2s;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-2px);
    border-color: rgba(99,102,241,0.4);
}
[data-testid="metric-container"] label {
    color: #7b82a0 !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-family: 'DM Mono', monospace !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #f0f2ff !important;
    font-family: 'DM Serif Display', serif !important;
    font-size: 2rem !important;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 12px !important;
}

/* ── Section headers ── */
.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.4rem;
    color: #f0f2ff;
    margin: 32px 0 4px 0;
    letter-spacing: -0.3px;
}
.section-sub {
    font-size: 12px;
    color: #555e80;
    margin-bottom: 18px;
    font-family: 'DM Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    padding: 4px;
    border: 1px solid rgba(255,255,255,0.06);
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    color: #7b82a0 !important;
    font-family: 'DM Sans', sans-serif;
    font-size: 13px;
    font-weight: 500;
    border-radius: 8px;
    padding: 8px 20px;
}
.stTabs [aria-selected="true"] {
    background: rgba(99,102,241,0.25) !important;
    color: #a5b4fc !important;
}

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* ── Sidebar logo area ── */
.logo-block {
    padding: 8px 0 24px 0;
}
.logo-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.35rem;
    color: #f0f2ff;
    line-height: 1.2;
}
.logo-sub {
    font-size: 10px;
    color: #555e80;
    font-family: 'DM Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 2px;
}

/* ── Hide streamlit branding ── */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── PLOTLY THEME ────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#c8cde0", size=12),
    margin=dict(l=16, r=16, t=36, b=16),
    colorway=["#6366f1","#ec4899","#f59e0b","#10b981","#3b82f6","#8b5cf6","#ef4444","#06b6d4"],
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
)
GRID = dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.08)")
ACCENT = "#6366f1"

def apply_theme(fig, height=380):
    fig.update_layout(**PLOTLY_LAYOUT, height=height)
    fig.update_xaxes(**GRID)
    fig.update_yaxes(**GRID)
    return fig

# ─── LOAD & CACHE DATA ───────────────────────────────────
@st.cache_data(show_spinner="⚡ Loading dataset...")
def load_data():
    import os
    # Try local first, then uploads folder
    paths = [
        "dataset_merged_final.csv",
        "/mnt/user-data/outputs/dataset_merged_final.csv",
        "dataset_merged_final.csv",
    ]
    # Also check raw files
    raw_paths = {
        "sales":    ["Sales.csv"],
        "products": ["Products.csv"],
        "customers":["Customers.csv"],
        "stores":   ["Stores.csv"],
        "fx":       ["Exchange_Rates.csv"],
    }

    df = None
    for p in paths:
        if os.path.exists(p):
            df = pd.read_csv(p, encoding="latin1", low_memory=False)
            break

    if df is None:
        # Build from raw
        sales     = pd.read_csv(raw_paths["sales"][0],     encoding="latin1")
        products  = pd.read_csv(raw_paths["products"][0],  encoding="latin1")
        customers = pd.read_csv(raw_paths["customers"][0], encoding="latin1")
        stores    = pd.read_csv(raw_paths["stores"][0],    encoding="latin1")
        fx        = pd.read_csv(raw_paths["fx"][0],        encoding="latin1")

        sales["Order Date"]    = pd.to_datetime(sales["Order Date"],    format="%m/%d/%Y")
        sales["Delivery Date"] = pd.to_datetime(sales["Delivery Date"], format="%m/%d/%Y", errors="coerce")
        fx["Date"]             = pd.to_datetime(fx["Date"],             format="%m/%d/%Y")

        for col in ["Unit Cost USD","Unit Price USD"]:
            products[col] = products[col].astype(str).str.replace("[$,]","",regex=True).astype(float)

        df = sales.merge(products,  on="ProductKey",  how="left")
        df = df.merge(customers,    on="CustomerKey", how="left")
        df = df.merge(stores,       on="StoreKey",    how="left")

        fx_pivot = fx.pivot(index="Date", columns="Currency", values="Exchange").reset_index().rename(columns={"Date":"Order Date"})
        df = df.merge(fx_pivot, on="Order Date", how="left")

        def get_rate(row):
            curr = row.get("Currency Code","USD")
            return row.get(curr, 1.0) if pd.notna(curr) else 1.0

        df["FX_Rate"]     = df.apply(get_rate, axis=1)
        df["Revenue_USD"] = df["Unit Price USD"] * df["Quantity"] / df["FX_Rate"]
        df["Cost_USD"]    = df["Unit Cost USD"]  * df["Quantity"] / df["FX_Rate"]
        df["Profit_USD"]  = df["Revenue_USD"] - df["Cost_USD"]
        df["Channel"]     = df["StoreKey"].apply(lambda x: "Online" if x == 0 else "In-Store")
        df["Delivery_Days"] = (df["Delivery Date"] - df["Order Date"]).dt.days

        df = df.rename(columns={"Country_x":"Customer_Country","State_x":"Customer_State",
                                  "Country_y":"Store_Country","State_y":"Store_State"})

    # Ensure date cols
    if "Order Date" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["Order Date"]):
        df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    if "Delivery Date" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["Delivery Date"]):
        df["Delivery Date"] = pd.to_datetime(df["Delivery Date"], errors="coerce")

    df["Year"]      = df["Order Date"].dt.year
    df["Month"]     = df["Order Date"].dt.month
    df["Month_Name"]= df["Order Date"].dt.strftime("%b")
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Quarter"]   = df["Order Date"].dt.to_period("Q").astype(str)

    return df

df = load_data()

# ─── SIDEBAR ────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="logo-block">
        <div class="logo-title">⚡ ElectroGlobal</div>
        <div class="logo-sub">Analytics Dashboard · 2016–2021</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("##### 🎛️ Filters")

    years = sorted(df["Year"].dropna().unique().astype(int))
    sel_years = st.multiselect("Year", years, default=years, key="yr")

    cats = sorted(df["Category"].dropna().unique())
    sel_cats = st.multiselect("Category", cats, default=cats, key="cat")

    channels = ["Online", "In-Store"]
    sel_ch = st.multiselect("Channel", channels, default=channels, key="ch")

    countries_list = sorted(df["Customer_Country"].dropna().unique())
    sel_countries = st.multiselect("Customer Country", countries_list,
                                    default=countries_list[:8], key="cntry",
                                    help="Leave empty to select all")

    st.markdown("---")
    st.markdown("""
    <div style='font-size:10px;color:#444c6b;font-family:DM Mono,monospace;line-height:1.8'>
    DATASET<br>
    62,884 transactions<br>
    26,326 unique orders<br>
    11,887 customers<br>
    8 product categories<br>
    67 stores · 8 countries
    </div>
    """, unsafe_allow_html=True)

# ─── FILTER DATA ─────────────────────────────────────────
mask = (
    df["Year"].isin(sel_years) &
    df["Category"].isin(sel_cats) &
    df["Channel"].isin(sel_ch)
)
if sel_countries:
    mask &= df["Customer_Country"].isin(sel_countries)
dff = df[mask].copy()

# ─── HEADER ─────────────────────────────────────────────
st.markdown("""
<h1 style='font-family:DM Serif Display,serif;font-size:2.4rem;color:#f0f2ff;margin:0 0 4px 0;letter-spacing:-1px;'>
    Global Electronics Retailer
</h1>
<p style='color:#555e80;font-family:DM Mono,monospace;font-size:11px;text-transform:uppercase;letter-spacing:1.5px;margin-bottom:28px'>
    Sales Intelligence Dashboard · Fictitious Dataset
</p>
""", unsafe_allow_html=True)

# ─── KPI ROW ─────────────────────────────────────────────
total_rev    = dff["Revenue_USD"].sum()
total_profit = dff["Profit_USD"].sum()
total_orders = dff["Order Number"].nunique()
avg_del      = dff["Delivery_Days"].mean()
aov          = dff.groupby("Order Number")["Revenue_USD"].sum().mean()
margin_pct   = (total_profit / total_rev * 100) if total_rev > 0 else 0

k1,k2,k3,k4,k5,k6 = st.columns(6)
k1.metric("💰 Total Revenue",    f"${total_rev/1e6:.2f}M")
k2.metric("📈 Gross Profit",     f"${total_profit/1e6:.2f}M")
k3.metric("🛒 Total Orders",     f"{total_orders:,}")
k4.metric("📦 Avg Order Value",  f"${aov:,.0f}")
k5.metric("🚚 Avg Delivery",     f"{avg_del:.1f} days" if not np.isnan(avg_del) else "N/A")
k6.metric("💹 Profit Margin",    f"{margin_pct:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ─── TABS ────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📦  Products & Customers",
    "📅  Trends & Seasonality",
    "🚚  Delivery Analysis",
    "🏪  Online vs In-Store",
])

# ════════════════════════════════════════════════════════
# TAB 1 — Products & Customers
# ════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">Products & Customers</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">What does the company sell? Where are customers?</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.1, 0.9])

    # Category revenue donut
    with c1:
        cat_df = dff.groupby("Category").agg(
            Revenue=("Revenue_USD","sum"), Qty=("Quantity","sum")
        ).reset_index().sort_values("Revenue", ascending=False)

        fig = go.Figure(go.Pie(
            labels=cat_df["Category"],
            values=cat_df["Revenue"],
            hole=0.55,
            textinfo="label+percent",
            textfont=dict(size=11),
            marker=dict(line=dict(color="#0a0e1a", width=2)),
            hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<br>Share: %{percent}<extra></extra>"
        ))
        fig.add_annotation(text=f"<b>8</b><br>Categories", x=0.5, y=0.5,
                           font=dict(size=14, color="#f0f2ff", family="DM Serif Display"),
                           showarrow=False, align="center")
        fig.update_layout(**PLOTLY_LAYOUT, title="Revenue by Product Category", height=360)
        st.plotly_chart(fig, use_container_width=True)

    # Subcategory horizontal bar
    with c2:
        sub_df = dff.groupby("Subcategory")["Revenue_USD"].sum().reset_index()
        sub_df = sub_df.sort_values("Revenue_USD", ascending=True).tail(10)
        fig = go.Figure(go.Bar(
            x=sub_df["Revenue_USD"]/1e3, y=sub_df["Subcategory"],
            orientation="h",
            marker=dict(
                color=sub_df["Revenue_USD"],
                colorscale=[[0,"#1e2142"],[0.5,"#6366f1"],[1,"#a5b4fc"]],
                line=dict(width=0)
            ),
            hovertemplate="<b>%{y}</b><br>$%{x:,.1f}K<extra></extra>"
        ))
        apply_theme(fig, 360)
        fig.update_layout(title="Top 10 Subcategories (Revenue $K)",
                          xaxis_title="Revenue (USD thousands)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    # Country map + bar
    c3, c4 = st.columns([1.3, 0.7])
    with c3:
        country_df = dff.groupby("Customer_Country").agg(
            Revenue=("Revenue_USD","sum"),
            Customers=("CustomerKey","nunique"),
            Orders=("Order Number","nunique")
        ).reset_index()

        fig = px.choropleth(
            country_df, locations="Customer_Country", locationmode="country names",
            color="Revenue", hover_name="Customer_Country",
            color_continuous_scale=[[0,"#1a1d35"],[0.3,"#4338ca"],[0.7,"#6366f1"],[1,"#a5b4fc"]],
            hover_data={"Customers":True, "Orders":True, "Revenue":":$,.0f"},
        )
        fig.update_geos(
            bgcolor="rgba(0,0,0,0)",
            showland=True, landcolor="#1a1d35",
            showocean=True, oceancolor="#0a0e1a",
            showlakes=False, showcoastlines=True, coastlinecolor="rgba(255,255,255,0.1)",
            showframe=False,
        )
        fig.update_layout(**PLOTLY_LAYOUT, title="Revenue by Customer Country",
                          height=340, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        top_c = country_df.sort_values("Revenue", ascending=True).tail(8)
        fig = go.Figure(go.Bar(
            x=top_c["Revenue"]/1e6, y=top_c["Customer_Country"],
            orientation="h",
            marker=dict(color=ACCENT, opacity=0.85, line=dict(width=0)),
            hovertemplate="<b>%{y}</b><br>$%{x:.2f}M<extra></extra>"
        ))
        apply_theme(fig, 340)
        fig.update_layout(title="Top 8 Countries by Revenue",
                          xaxis_title="Revenue (USD M)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

# ════════════════════════════════════════════════════════
# TAB 2 — Trends & Seasonality
# ════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">Trends & Seasonality</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Order volume and revenue patterns over time</div>', unsafe_allow_html=True)

    # Monthly time series
    monthly = dff.groupby("YearMonth").agg(
        Revenue=("Revenue_USD","sum"),
        Orders=("Order Number","nunique"),
        Profit=("Profit_USD","sum")
    ).reset_index()
    monthly["YearMonth_dt"] = pd.to_datetime(monthly["YearMonth"])
    monthly = monthly.sort_values("YearMonth_dt")

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(
        x=monthly["YearMonth_dt"], y=monthly["Revenue"]/1e3,
        name="Revenue ($K)", fill="tozeroy",
        fillcolor="rgba(99,102,241,0.12)", line=dict(color="#6366f1", width=2),
        hovertemplate="%{x|%b %Y}<br>Revenue: $%{y:,.0f}K<extra></extra>"
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=monthly["YearMonth_dt"], y=monthly["Profit"]/1e3,
        name="Profit ($K)", line=dict(color="#10b981", width=1.5, dash="dot"),
        hovertemplate="%{x|%b %Y}<br>Profit: $%{y:,.0f}K<extra></extra>"
    ), secondary_y=False)
    fig.add_trace(go.Bar(
        x=monthly["YearMonth_dt"], y=monthly["Orders"],
        name="Orders", marker=dict(color="rgba(236,72,153,0.25)", line=dict(width=0)),
        hovertemplate="%{x|%b %Y}<br>Orders: %{y:,}<extra></extra>"
    ), secondary_y=True)

    layout_args = PLOTLY_LAYOUT.copy()
    layout_args.update(dict(
        title="Monthly Revenue, Profit & Order Volume",
        height=380,
        legend=dict(orientation="h", y=1.08, x=0) # This overrides the global legend setting
        ))

    fig.update_layout(**layout_args)
    fig.update_xaxes(**GRID)
    fig.update_yaxes(title_text="USD (thousands)", secondary_y=False, **GRID)
    fig.update_yaxes(title_text="Order Count", secondary_y=True, **GRID)
    st.plotly_chart(fig, use_container_width=True)

    # Seasonality + Yearly
    c1, c2 = st.columns(2)
    with c1:
        month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        seas = dff.groupby("Month_Name")["Revenue_USD"].sum().reset_index()
        seas["Month_Name"] = pd.Categorical(seas["Month_Name"], categories=month_order, ordered=True)
        seas = seas.sort_values("Month_Name")
        max_m = seas["Revenue_USD"].idxmax()
        colors_s = ["#ec4899" if i == max_m else "#3730a3" for i in seas.index]

        fig = go.Figure(go.Bar(
            x=seas["Month_Name"], y=seas["Revenue_USD"]/1e6,
            marker=dict(color=colors_s, line=dict(width=0)),
            hovertemplate="<b>%{x}</b><br>$%{y:.2f}M<extra></extra>"
        ))
        avg_m = seas["Revenue_USD"].mean()/1e6
        fig.add_hline(y=avg_m, line_dash="dash", line_color="rgba(255,255,255,0.3)",
                      annotation_text=f" avg ${avg_m:.1f}M",
                      annotation_font=dict(color="#888", size=10))
        apply_theme(fig)
        fig.update_layout(title="Seasonality — Revenue by Month",
                          xaxis_title="", yaxis_title="Revenue (USD M)")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        yr_df = dff.groupby(["Year","Category"])["Revenue_USD"].sum().reset_index()
        fig = px.bar(yr_df, x="Year", y="Revenue_USD", color="Category",
                     barmode="stack",
                     color_discrete_sequence=["#6366f1","#ec4899","#f59e0b","#10b981",
                                              "#3b82f6","#8b5cf6","#ef4444","#06b6d4"],
                     labels={"Revenue_USD":"Revenue (USD)","Year":""},
                     hover_data={"Revenue_USD":":.2f"})
        apply_theme(fig)
        fig.update_layout(title="Yearly Revenue by Category (Stacked)",
                          xaxis=dict(type="category"), legend=dict(font=dict(size=10)))
        fig.update_traces(hovertemplate="<b>%{x}</b> · %{data.name}<br>$%{y:,.0f}<extra></extra>")
        st.plotly_chart(fig, use_container_width=True)

    # YoY Growth
    yoy = dff.groupby("Year")["Revenue_USD"].sum().reset_index()
    yoy["Growth"] = yoy["Revenue_USD"].pct_change() * 100
    c3, c4 = st.columns(2)
    with c3:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=yoy["Year"].astype(str), y=yoy["Revenue_USD"]/1e6,
            mode="lines+markers+text",
            text=[f"${v:.1f}M" for v in yoy["Revenue_USD"]/1e6],
            textposition="top center", textfont=dict(size=10),
            line=dict(color="#6366f1", width=3),
            marker=dict(size=10, color="#a5b4fc", line=dict(color="#6366f1",width=2))
        ))
        apply_theme(fig)
        fig.update_layout(title="Annual Revenue Trend", xaxis_title="", yaxis_title="Revenue (USD M)")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        yoy_g = yoy.dropna(subset=["Growth"])
        fig = go.Figure(go.Bar(
            x=yoy_g["Year"].astype(str), y=yoy_g["Growth"],
            marker=dict(color=["#10b981" if v > 0 else "#ef4444" for v in yoy_g["Growth"]],
                        line=dict(width=0)),
            text=[f"{v:.1f}%" for v in yoy_g["Growth"]],
            textposition="outside", textfont=dict(size=11)
        ))
        fig.add_hline(y=0, line_color="rgba(255,255,255,0.2)")
        apply_theme(fig)
        fig.update_layout(title="YoY Revenue Growth (%)", xaxis_title="", yaxis_title="%")
        st.plotly_chart(fig, use_container_width=True)

# ════════════════════════════════════════════════════════
# TAB 3 — Delivery Analysis
# ════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Delivery Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">How long does delivery take? Has it improved?</div>', unsafe_allow_html=True)

    df_del = dff.dropna(subset=["Delivery_Days"])
    df_del = df_del[df_del["Delivery_Days"] >= 0]

    kd1, kd2, kd3, kd4 = st.columns(4)
    kd1.metric("Avg Delivery", f"{df_del['Delivery_Days'].mean():.1f} days")
    kd2.metric("Median", f"{df_del['Delivery_Days'].median():.0f} days")
    kd3.metric("Fastest", f"{df_del['Delivery_Days'].min():.0f} day")
    kd4.metric("Slowest", f"{df_del['Delivery_Days'].max():.0f} days")

    c1, c2 = st.columns(2)
    with c1:
        # Distribution histogram
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=df_del["Delivery_Days"], nbinsx=17,
            marker=dict(color="#6366f1", opacity=0.8, line=dict(color="#0a0e1a",width=1)),
            hovertemplate="<b>%{x} days</b><br>Count: %{y:,}<extra></extra>"
        ))
        avg_d = df_del["Delivery_Days"].mean()
        fig.add_vline(x=avg_d, line_dash="dash", line_color="#ec4899",
                      annotation_text=f" avg {avg_d:.1f}d",
                      annotation_font=dict(color="#ec4899", size=11))
        apply_theme(fig)
        fig.update_layout(title="Delivery Days Distribution",
                          xaxis_title="Days", yaxis_title="Frequency")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        # Trend monthly
        del_mon = df_del.groupby("YearMonth")["Delivery_Days"].mean().reset_index()
        del_mon["YearMonth_dt"] = pd.to_datetime(del_mon["YearMonth"])
        del_mon = del_mon.sort_values("YearMonth_dt")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=del_mon["YearMonth_dt"], y=del_mon["Delivery_Days"],
            mode="lines", name="Avg Delivery",
            fill="tozeroy", fillcolor="rgba(99,102,241,0.1)",
            line=dict(color="#6366f1", width=2),
            hovertemplate="%{x|%b %Y}<br>%{y:.1f} days<extra></extra>"
        ))
        # Rolling average
        del_mon["rolling"] = del_mon["Delivery_Days"].rolling(6, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=del_mon["YearMonth_dt"], y=del_mon["rolling"],
            mode="lines", name="6-mo Rolling Avg",
            line=dict(color="#ec4899", width=2, dash="dot")
        ))
        apply_theme(fig)
        fig.update_layout(title="Monthly Avg Delivery Time Trend",
                          xaxis_title="", yaxis_title="Days",
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        # Delivery per year
        del_yr = df_del.groupby("Year")["Delivery_Days"].agg(["mean","median","std"]).reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(x=del_yr["Year"].astype(str), y=del_yr["mean"],
                             marker=dict(color=["#6366f1","#7c3aed","#8b5cf6","#a78bfa","#c4b5fd","#ddd6fe"],
                                        line=dict(width=0)),
                             text=[f"{v:.1f}d" for v in del_yr["mean"]],
                             textposition="outside",
                             name="Avg",
                             hovertemplate="<b>%{x}</b><br>Avg: %{y:.1f} days<extra></extra>"))
        apply_theme(fig)
        fig.update_layout(title="Avg Delivery by Year (Improving!)",
                          xaxis_title="", yaxis_title="Days", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        # Delivery by category
        del_cat = df_del.groupby("Category")["Delivery_Days"].mean().reset_index()
        del_cat = del_cat.sort_values("Delivery_Days", ascending=True)
        fig = go.Figure(go.Bar(
            x=del_cat["Delivery_Days"], y=del_cat["Category"],
            orientation="h",
            marker=dict(
                color=del_cat["Delivery_Days"],
                colorscale=[[0,"#10b981"],[0.5,"#6366f1"],[1,"#ef4444"]],
                line=dict(width=0)
            ),
            text=[f"{v:.1f}d" for v in del_cat["Delivery_Days"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>%{x:.1f} days<extra></extra>"
        ))
        apply_theme(fig)
        fig.update_layout(title="Avg Delivery by Product Category",
                          xaxis_title="Days", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

# ════════════════════════════════════════════════════════
# TAB 4 — Online vs In-Store
# ════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">Online vs In-Store</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Average Order Value and channel performance comparison</div>', unsafe_allow_html=True)

    order_val = (dff.groupby(["Order Number","Channel","Year"])["Revenue_USD"]
                 .sum().reset_index().rename(columns={"Revenue_USD":"OrderValue"}))

    aov_ch = order_val.groupby("Channel")["OrderValue"].agg(
        Mean="mean", Median="median", Count="count", Std="std"
    ).round(2)

    ca, cb = st.columns(2)
    online_aov   = aov_ch.loc["Online","Mean"]   if "Online"   in aov_ch.index else 0
    instore_aov  = aov_ch.loc["In-Store","Mean"] if "In-Store" in aov_ch.index else 0
    diff_pct     = ((instore_aov - online_aov) / online_aov * 100) if online_aov > 0 else 0
    ca.metric("🌐 Online AOV",    f"${online_aov:,.0f}",  f"n={int(aov_ch.loc['Online','Count']):,} orders"   if "Online"   in aov_ch.index else "")
    cb.metric("🏪 In-Store AOV",  f"${instore_aov:,.0f}", f"+{diff_pct:.1f}% vs Online" if diff_pct >= 0 else f"{diff_pct:.1f}% vs Online")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        # Violin / box
        fig = go.Figure()
        
        # PERBAIKAN INDENTASI DI SINI
        for ch, color in [("Online", "99, 102, 241"), ("In-Store", "236, 72, 153")]:
            vals = order_val[order_val["Channel"] == ch]["OrderValue"].clip(upper=8000)
            fig.add_trace(go.Violin(
                y=vals, 
                name=ch,
                box_visible=True, 
                meanline_visible=True,
                fillcolor=f"rgba({color}, 0.3)",
                line_color=f"rgb({color})",
                opacity=0.8,
                points=False,
                hoverinfo="y+name"
            ))
        apply_theme(fig)
        fig.update_layout(title="Order Value Distribution (clipped @$8K)",
                          yaxis_title="Order Value (USD)", violinmode="overlay")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        # AOV by year
        aov_yr = order_val.groupby(["Year","Channel"])["OrderValue"].mean().reset_index()
        fig = px.line(aov_yr, x="Year", y="OrderValue", color="Channel",
                      markers=True,
                      color_discrete_map={"Online":"#6366f1","In-Store":"#ec4899"},
                      labels={"OrderValue":"AOV (USD)","Year":""})
        apply_theme(fig)
        fig.update_traces(line_width=2, marker_size=8)
        fig.update_layout(title="AOV Trend by Year & Channel",
                          xaxis=dict(type="category"),
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        # Revenue share by channel
        rev_ch = dff.groupby("Channel")["Revenue_USD"].sum().reset_index()
        fig = go.Figure(go.Pie(
            labels=rev_ch["Channel"], values=rev_ch["Revenue_USD"],
            hole=0.6, textinfo="label+percent",
            marker=dict(colors=["#6366f1","#ec4899"],
                        line=dict(color="#0a0e1a", width=3))
        ))
        total_r = rev_ch["Revenue_USD"].sum()
        fig.add_annotation(text=f"<b>${total_r/1e6:.1f}M</b><br>total",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(size=14, color="#f0f2ff", family="DM Serif Display"))
        apply_theme(fig)
        fig.update_layout(title="Revenue Share by Channel", height=360)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        # AOV by category & channel
        # PERBAIKAN INDENTASI DI SINI
        # 1. Calculate Revenue by Group
        rev_by_group = dff.groupby(["Category", "Channel"])["Revenue_USD"].sum()

        # 2. Calculate Unique Orders by Group
        orders_by_group = dff.groupby(["Category", "Channel"])["Order Number"].nunique()

        # 3. Divide and reset index to turn it into a clean DataFrame
        aov_cat = (rev_by_group / orders_by_group).reset_index(name="AOV")

        # Now your px.bar call will work because "AOV" is an actual column name
        fig = px.bar(aov_cat, x="Category", y="AOV", color="Channel", barmode="group",
                     color_discrete_map={"Online":"#6366f1","In-Store":"#ec4899"},
                     labels={"AOV":"AOV (USD)","Category":""},
                     hover_data={"AOV":":.2f"})
        apply_theme(fig)
        fig.update_layout(title="AOV by Category & Channel",
                          xaxis_tickangle=-35, legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    # Detailed table
    st.markdown("---")
    st.markdown('<div class="section-title" style="font-size:1.1rem">Channel KPI Summary</div>', unsafe_allow_html=True)
    summary_df = dff.groupby("Channel").agg(
        Total_Revenue=("Revenue_USD","sum"),
        Total_Profit=("Profit_USD","sum"),
        Unique_Orders=("Order Number","nunique"),
        Unique_Customers=("CustomerKey","nunique"),
        Avg_Quantity=("Quantity","mean"),
    ).round(2)
    summary_df["AOV"]           = (summary_df["Total_Revenue"] / summary_df["Unique_Orders"]).round(2)
    summary_df["Profit_Margin"] = (summary_df["Total_Profit"]  / summary_df["Total_Revenue"] * 100).round(1)
    summary_df["Total_Revenue"] = summary_df["Total_Revenue"].apply(lambda x: f"${x/1e6:.2f}M")
    summary_df["Total_Profit"]  = summary_df["Total_Profit"].apply( lambda x: f"${x/1e6:.2f}M")
    summary_df["AOV"]           = summary_df["AOV"].apply(          lambda x: f"${x:,.0f}")
    summary_df["Profit_Margin"] = summary_df["Profit_Margin"].apply(lambda x: f"{x}%")
    st.dataframe(summary_df, use_container_width=True)

# ─── FOOTER ─────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center;color:#333a52;font-size:11px;font-family:DM Mono,monospace;padding:12px 0'>
    ⚡ ElectroGlobal Analytics · Fictitious Dataset · Built with Streamlit + Plotly
</div>
""", unsafe_allow_html=True)