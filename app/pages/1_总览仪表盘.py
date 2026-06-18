import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.db import run_scalar
from app.queries import (
    get_canteen_crowding, get_daily_sales, get_top_dishes,
    get_daily_order_count, get_sales_by_period,
)
from app.components.charts import create_gauge, create_trend_line, create_bar, create_pie
from app.components.metrics import kpi_row

st.set_page_config(page_title="总览仪表盘", page_icon="📊", layout="wide")
st.title("📊 总览仪表盘")
st.markdown("---")

# KPI Cards
latest_date = run_scalar("SELECT MAX(CAST(order_time AS DATE)) FROM orders")
if latest_date is None:
    latest_date = "2026-03-31"
latest_date = str(latest_date)

prev_date = run_scalar("SELECT MAX(CAST(order_time AS DATE)) FROM orders WHERE CAST(order_time AS DATE) < %s", (latest_date,))
if prev_date is None:
    prev_date = "2026-03-30"
prev_date = str(prev_date)

today_count = run_scalar("SELECT COUNT(*) FROM orders WHERE CAST(order_time AS DATE) = %s", (latest_date,)) or 0
yesterday_count = run_scalar("SELECT COUNT(*) FROM orders WHERE CAST(order_time AS DATE) = %s", (prev_date,)) or 0
today_revenue = run_scalar("SELECT ISNULL(SUM(paid_amount),0) FROM orders WHERE CAST(order_time AS DATE) = %s", (latest_date,)) or 0
yesterday_revenue = run_scalar("SELECT ISNULL(SUM(paid_amount),0) FROM orders WHERE CAST(order_time AS DATE) = %s", (prev_date,)) or 0
student_count = run_scalar("SELECT COUNT(*) FROM student_info") or 0

crowding = get_canteen_crowding()
if not crowding.empty:
    most_crowded = str(crowding.iloc[0]["canteen_name"])
    crowding_level = str(crowding.iloc[0]["crowding_level"])
else:
    most_crowded = "暂无数据"
    crowding_level = ""

delta_count = int(today_count) - int(yesterday_count)
delta_revenue = float(today_revenue) - float(yesterday_revenue)

kpi_row([
    {"label": f"最新日订单 ({latest_date})", "value": f"{int(today_count)}", "delta": f"{delta_count:+d}"},
    {"label": "当前最拥挤食堂", "value": most_crowded, "delta": crowding_level},
    {"label": "最新日营收", "value": f"¥{float(today_revenue):,.1f}", "delta": f"¥{delta_revenue:+,.1f}"},
    {"label": "学生总数", "value": f"{student_count}"},
])

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("近 30 天订单趋势")
    sales_df = get_daily_sales()
    if not sales_df.empty:
        fig = create_trend_line(sales_df, "date", "total_amount",
                               labels={"date": "日期", "total_amount": "销售额(元)"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无销售数据")

with col2:
    st.subheader("食堂拥挤度")
    if not crowding.empty:
        for _, row in crowding.iterrows():
            fig = create_gauge(row["stay_count"], row["max_capacity"], row["canteen_name"])
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无拥挤度数据")

with col3:
    st.subheader("热销菜品 Top 5")
    top_df = get_top_dishes(5)
    if not top_df.empty:
        fig = create_bar(top_df, "dish_name", "sales_count",
                         color="canteen_name",
                         labels={"dish_name": "菜品", "sales_count": "销量", "canteen_name": "食堂"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无菜品数据")

st.markdown("---")
st.subheader("餐段收入分布")
period_df = get_sales_by_period()
if not period_df.empty:
    fig = create_pie(period_df, "meal_period", "total_amount")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("暂无餐段数据")
