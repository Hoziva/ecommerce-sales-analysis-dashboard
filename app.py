import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="E-commerce Analytics", page_icon="🛒", layout="wide")

# ---------- THEME ----------
st.markdown("""
<style>
.stApp {
    background: #0B1020;
    color: #F4F7FB;
}
[data-testid="stHeader"] {
    background: rgba(11, 16, 32, 0.92);
}
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263247;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B8C2D1;
}
.block-container {
    max-width: 1440px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
.dashboard-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.25rem;
}
.dashboard-title {
    color: #F8FAFC;
    font-size: 30px;
    font-weight: 750;
    letter-spacing: -0.02em;
}
.dashboard-subtitle {
    color: #98A6BA;
    font-size: 14px;
    margin-top: 4px;
}
.status-pill {
    background: #12392B;
    color: #74D6A5;
    border: 1px solid #266C50;
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 12px;
    font-weight: 700;
}
.kpi {
    background: #111827;
    border: 1px solid #263247;
    border-radius: 14px;
    padding: 18px 20px;
    min-height: 112px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
}
.kpi-label {
    color: #98A6BA;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.06em;
    margin-bottom: 8px;
}
.kpi-value {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 750;
}
.section {
    color: #E7EDF6;
    font-size: 17px;
    font-weight: 700;
    margin: 18px 0 10px;
}
[data-testid="stDataFrame"] {
    border: 1px solid #E4E9F0;
    border-radius: 12px;
    overflow: hidden;
}
[data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #263247;
}
button[data-baseweb="tab"] {
    color: #98A6BA;
    font-weight: 700;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #C4B5FD;
}
[data-baseweb="tab-highlight"] {
    background: #8B5CF6;
}
div[data-testid="stDownloadButton"] button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

MONTHS = ["January","February","March","April","May","June",
          "July","August","September","October","November","December"]

@st.cache_data
def load_data():
    df = pd.read_csv("ecommerce_sales_analysis.csv")
    month_cols = [f"sales_month_{i}" for i in range(1, 13)]
    long_df = df.melt(
        id_vars=["product_id","product_name","category","price","review_score","review_count"],
        value_vars=month_cols, var_name="month", value_name="units_sold"
    )
    long_df["month_number"] = long_df["month"].str.extract(r"(\d+)").astype(int)
    long_df["month_name"] = long_df["month_number"].map(dict(enumerate(MONTHS, 1)))
    long_df["revenue"] = long_df["units_sold"] * long_df["price"]
    return df, long_df

try:
    products, sales = load_data()
except FileNotFoundError:
    st.error("Dataset file not found. Keep ecommerce_sales_analysis.csv in the same folder as app.py.")
    st.stop()

st.markdown("""
<div class="dashboard-header">
  <div>
    <div class="dashboard-title">E-commerce Analytics</div>
    <div class="dashboard-subtitle">Sales performance, product insights and customer reviews</div>
  </div>
  <div class="status-pill">● Data updated</div>
</div>
""", unsafe_allow_html=True)

# ---------- SIDEBAR FILTERS ----------
st.sidebar.title("Dashboard Filters")
categories = sorted(products["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Product category", categories, default=categories)
selected_months = st.sidebar.multiselect("Months", MONTHS, default=MONTHS)
search = st.sidebar.text_input("Search product", placeholder="Enter product name")

filtered = sales[
    sales["category"].isin(selected_categories) &
    sales["month_name"].isin(selected_months)
].copy()
if search.strip():
    filtered = filtered[filtered["product_name"].str.contains(search.strip(), case=False, na=False)]

if filtered.empty:
    st.warning("No records match the selected filters. Please change your filters.")
    st.stop()

# ---------- KPI METRICS ----------
total_revenue = filtered["revenue"].sum()
total_units = filtered["units_sold"].sum()
product_count = filtered["product_id"].nunique()
avg_rating = filtered.drop_duplicates("product_id")["review_score"].mean()

def kpi(label, value):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)

c1,c2,c3,c4 = st.columns(4)
with c1: kpi("TOTAL REVENUE", f"₹{total_revenue:,.0f}")
with c2: kpi("UNITS SOLD", f"{total_units:,.0f}")
with c3: kpi("PRODUCTS", f"{product_count:,}")
with c4: kpi("AVERAGE RATING", f"{avg_rating:.2f} / 5")

st.markdown("---")

tab_overview, tab_sales, tab_products, tab_reviews, tab_details = st.tabs(
    ["Overview", "Sales", "Products", "Reviews", "Data"]
)

monthly = filtered.groupby(["month_number","month_name"], as_index=False).agg(
    revenue=("revenue","sum"), units_sold=("units_sold","sum")
).sort_values("month_number")
category_data = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
top = filtered.groupby(["product_name","category"], as_index=False).agg(
    revenue=("revenue","sum"), units_sold=("units_sold","sum")
).nlargest(10, "revenue").sort_values("revenue")
unique_products = filtered.drop_duplicates("product_id")
category_counts = unique_products.groupby("category", as_index=False).size()
category_counts = category_counts.rename(columns={"size":"product_count"}).sort_values("product_count", ascending=False)
product_points = filtered.groupby(
    ["product_id","product_name","category","price","review_score","review_count"],
    as_index=False
).agg(revenue=("revenue","sum"), units_sold=("units_sold","sum"))
rating_data = filtered.groupby("category", as_index=False)["review_score"].mean()

chart_layout = dict(
    title=None,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#CDD6E4"),
    margin=dict(l=20,r=20,t=20,b=20)
)

with tab_overview:
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section">Monthly Sales Performance</div>', unsafe_allow_html=True)
        fig_month = px.line(monthly, x="month_name", y="revenue", markers=True,
                            custom_data=["units_sold"], template="plotly_dark",
                            labels={"month_name":"Month","revenue":"Revenue (₹)"})
        fig_month.update_traces(hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.2f}<br>Units: %{customdata[0]:,.0f}<extra></extra>",
                                line=dict(color="#8B5CF6", width=3), marker=dict(size=7))
        fig_month.update_layout(**chart_layout,
                                hoverlabel=dict(bgcolor="#1E293B", font_size=12))
        st.plotly_chart(fig_month, width="stretch")
    with right:
        st.markdown('<div class="section">Revenue by Category</div>', unsafe_allow_html=True)
        fig_cat = px.bar(category_data, x="category", y="revenue", color="category",
                         template="plotly_dark",
                         labels={"category":"Category","revenue":"Revenue (₹)"})
        fig_cat.update_layout(showlegend=False, **chart_layout)
        st.plotly_chart(fig_cat, width="stretch")

with tab_sales:
    st.markdown('<div class="section">Revenue Trends and Category Performance</div>', unsafe_allow_html=True)
    fig_month = px.area(monthly, x="month_name", y="revenue", markers=True,
                        custom_data=["units_sold"], template="plotly_dark",
                        labels={"month_name":"Month","revenue":"Revenue (₹)"})
    fig_month.update_traces(line=dict(color="#8B5CF6", width=3), marker=dict(size=8),
                            fillcolor="rgba(139,92,246,0.18)",
                            hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.2f}<br>Units: %{customdata[0]:,.0f}<extra></extra>")
    fig_month.update_layout(**chart_layout)
    st.plotly_chart(fig_month, width="stretch")

with tab_products:
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section">Top 10 Products</div>', unsafe_allow_html=True)
        fig_top = px.bar(top, x="revenue", y="product_name", color="category",
                         orientation="h", template="plotly_dark",
                         labels={"revenue":"Revenue (₹)","product_name":"Product"})
        fig_top.update_layout(**chart_layout, legend=dict(orientation="h", y=-0.22))
        st.plotly_chart(fig_top, width="stretch")
    with right:
        st.markdown('<div class="section">Product Count by Category</div>', unsafe_allow_html=True)
        fig_count = px.bar(category_counts, x="category", y="product_count", color="category",
                           template="plotly_dark", text="product_count",
                           labels={"category":"Category","product_count":"Product count"})
        fig_count.update_traces(textposition="outside")
        fig_count.update_layout(showlegend=False, **chart_layout)
        st.plotly_chart(fig_count, width="stretch")

    st.markdown('<div class="section">Revenue vs. Review Rating</div>', unsafe_allow_html=True)
    fig_scatter = px.scatter(product_points, x="review_score", y="revenue", size="units_sold",
                             color="category", hover_name="product_name", template="plotly_dark",
                             labels={"review_score":"Review rating","revenue":"Revenue (₹)",
                                     "units_sold":"Units sold","category":"Category"})
    fig_scatter.update_layout(**chart_layout, legend=dict(orientation="h", y=-0.18))
    st.plotly_chart(fig_scatter, width="stretch")

with tab_reviews:
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section">Review Score Distribution</div>', unsafe_allow_html=True)
        fig_rating = px.histogram(unique_products, x="review_score", nbins=10,
                                  template="plotly_dark",
                                  labels={"review_score":"Review score"})
        fig_rating.update_traces(marker=dict(color="#8B5CF6"))
        fig_rating.update_layout(**chart_layout)
        st.plotly_chart(fig_rating, width="stretch")
    with right:
        st.markdown('<div class="section">Average Rating by Category</div>', unsafe_allow_html=True)
        fig_avg = px.bar(rating_data, x="category", y="review_score", color="category",
                         template="plotly_dark",
                         labels={"review_score":"Average rating","category":"Category"})
        fig_avg.update_layout(showlegend=False, **chart_layout)
        st.plotly_chart(fig_avg, width="stretch")

with tab_details:
    st.markdown('<div class="section">Product Sales Details</div>', unsafe_allow_html=True)
    table = filtered[["product_id","product_name","category","month_name","units_sold","price","revenue","review_score","review_count"]].copy()
    table = table.rename(columns={"month_name":"month","units_sold":"units sold","price":"unit price",
                                  "revenue":"revenue","review_score":"rating","review_count":"review count"})
    st.dataframe(table, width="stretch", hide_index=True, height=420)
    csv = table.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data (CSV)", data=csv,
                       file_name="filtered_ecommerce_sales.csv", mime="text/csv")
