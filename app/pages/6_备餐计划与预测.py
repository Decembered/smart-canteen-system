import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
import plotly.graph_objects as go
from app.db import run_query
from app.queries import get_meal_prep_accuracy
from app.components.charts import create_scatter, create_bar, create_trend_line
from app.components.filters import date_range_filter

st.set_page_config(page_title="备餐计划与预测", page_icon="📋", layout="wide")
st.title("📋 备餐计划与预测分析")
st.markdown("---")

date_range = date_range_filter("prep_date", default_days=30)
start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)

# Accuracy overview
st.subheader("预测精度概览")
prep_df = get_meal_prep_accuracy(start, end)
if not prep_df.empty:
    # KPIs
    avg_error = prep_df["absolute_error"].mean()
    match_count = (prep_df["surplus_or_shortage"].between(-10, 20)).sum()
    total_count = len(prep_df)
    match_rate = match_count / total_count * 100 if total_count > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("平均预测误差", f"{avg_error:.1f} 人")
    col2.metric("供需匹配率", f"{match_rate:.1f}%")
    col3.metric("计划总数", f"{total_count}")

    st.markdown("---")

    # Scatter: predicted vs actual
    st.subheader("预测客流 vs 实际销量")
    col1, col2 = st.columns(2)
    with col1:
        fig = create_scatter(prep_df, "predicted_traffic", "actual_sales",
                             color="meal_period",
                             labels={"predicted_traffic": "预测客流", "actual_sales": "实际销量", "meal_period": "餐段"})
        max_val = max(prep_df["predicted_traffic"].max(), prep_df["actual_sales"].max()) * 1.1
        fig.add_trace(go.Scatter(x=[0, max_val], y=[0, max_val], mode="lines",
                                 line=dict(dash="dash", color="gray"), name="理想线"))
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig2 = create_scatter(prep_df, "predicted_traffic", "absolute_error",
                              color="meal_period",
                              labels={"predicted_traffic": "预测客流", "absolute_error": "绝对误差", "meal_period": "餐段"})
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # Waste analysis
    st.subheader("各窗口供需差距分析")
    window_avg = prep_df.groupby(["canteen_name", "window_name"]).agg(
        avg_surplus=("surplus_or_shortage", "mean"),
        avg_error=("absolute_error", "mean"),
    ).reset_index()
    window_avg["label"] = window_avg["canteen_name"] + " - " + window_avg["window_name"]
    window_avg = window_avg.sort_values("avg_surplus")

    colors = ["green" if -10 <= v <= 20 else ("red" if v > 20 else "blue") for v in window_avg["avg_surplus"]]
    fig = create_bar(window_avg, "avg_surplus", "label", orientation="h",
                     labels={"label": "窗口", "avg_surplus": "平均差距(正=剩餐, 负=不足)"})
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Error trend over time
    st.subheader("预测误差趋势")
    daily_error = prep_df.groupby("plan_date").agg(
        avg_error=("absolute_error", "mean"),
    ).reset_index()
    fig = create_trend_line(daily_error, "plan_date", "avg_error",
                            labels={"plan_date": "日期", "avg_error": "平均误差"})
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("暂无备餐计划数据")

st.markdown("---")

# Stored procedure caller
st.subheader("生成备餐计划（调用存储过程）")
col1, col2, col3 = st.columns(3)
with col1:
    plan_date = st.date_input("计划日期")
with col2:
    canteen_options = run_query("SELECT canteen_id, canteen_name FROM canteen_info ORDER BY canteen_id")
    if not canteen_options.empty:
        canteen_name = st.selectbox("选择食堂", canteen_options["canteen_name"].tolist())
        canteen_id = int(canteen_options[canteen_options["canteen_name"] == canteen_name].iloc[0]["canteen_id"])
    else:
        canteen_id = 1
with col3:
    meal_period = st.selectbox("餐段", ["早餐", "午餐", "晚餐"])

if st.button("生成备餐计划", type="primary"):
    try:
        result = run_query(
            "EXEC sp_generate_meal_prep_plan @plan_date=%s, @canteen_id=%s, @meal_period=%s",
            (str(plan_date), canteen_id, meal_period)
        )
        if not result.empty:
            st.success(f"成功生成 {len(result)} 条备餐计划")
            st.dataframe(result, use_container_width=True)
        else:
            st.warning("未生成计划，请检查参数")
    except Exception as e:
        st.error(f"执行失败: {e}")
