import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.queries import get_daily_sales, get_top_dishes, get_sales_by_period, get_sales_heatmap
from app.components.charts import create_trend_line, create_bar, create_pie, create_heatmap
from app.components.filters import date_range_filter, canteen_filter, meal_period_filter

st.set_page_config(page_title="订单与销量分析", page_icon="📈", layout="wide")
st.title("📈 订单与销量分析")
st.markdown("---")

# Sidebar
date_range = date_range_filter("sales_date", default_days=30)
canteen_ids = canteen_filter("sales_canteen")
meal_period = meal_period_filter("sales_period")

start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)

# Sales trend
st.subheader("销售趋势")
sales_df = get_daily_sales(start, end, canteen_ids, meal_period)
if not sales_df.empty:
    col1, col2 = st.columns(2)
    with col1:
        fig = create_trend_line(sales_df, "date", "total_amount",
                                labels={"date": "日期", "total_amount": "销售额(元)"})
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = create_trend_line(sales_df, "date", "order_count",
                                labels={"date": "日期", "order_count": "订单数"})
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("暂无销售数据")

st.markdown("---")

# Top dishes
st.subheader("热销菜品排行")
col1, col2 = st.columns([2, 1])
with col1:
    top_df = get_top_dishes(10, start, end, canteen_ids)
    if not top_df.empty:
        fig = create_bar(top_df, "sales_count", "dish_name", orientation="h",
                         color="canteen_name",
                         labels={"dish_name": "菜品", "sales_count": "销量", "canteen_name": "食堂"})
        st.plotly_chart(fig, use_container_width=True)
with col2:
    if not top_df.empty:
        st.dataframe(
            top_df[["canteen_name", "window_name", "dish_name", "sales_count", "sales_amount"]].reset_index(drop=True),
            use_container_width=True, height=400,
        )

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("餐段收入分布")
    period_df = get_sales_by_period(start, end)
    if not period_df.empty:
        fig = create_pie(period_df, "meal_period", "total_amount")
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("订单时段热力图")
    heatmap_df = get_sales_heatmap(start, end)
    if not heatmap_df.empty:
        weekday_names = {1: "周一", 2: "周二", 3: "周三", 4: "周四", 5: "周五", 6: "周六", 7: "周日"}
        heatmap_df["weekday_name"] = heatmap_df["weekday"].map(weekday_names)
        pivot = heatmap_df.pivot_table(index="weekday_name", columns="hour", values="order_count", aggfunc="sum", fill_value=0)
        ordered_days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        pivot = pivot.reindex([d for d in ordered_days if d in pivot.index])
        if not pivot.empty:
            fig = create_heatmap(
                pivot.values.tolist(),
                [f"{int(c)}:00" for c in pivot.columns],
                pivot.index.tolist(),
                title="星期×小时 订单热力图",
            )
            st.plotly_chart(fig, use_container_width=True)
