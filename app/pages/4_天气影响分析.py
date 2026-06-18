import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
from app.queries import get_weather_traffic_correlation, get_weather_order_correlation
from app.analytics.correlation import pearson_correlation, correlation_matrix, weekday_weekend_comparison
from app.components.charts import create_scatter, create_bar, create_dual_axis, create_heatmap
from app.components.filters import date_range_filter

st.set_page_config(page_title="天气影响分析", page_icon="🌧️", layout="wide")
st.title("🌧️ 天气影响分析")
st.markdown("---")

date_range = date_range_filter("weather_date", default_days=180)
start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)

# Weather vs Traffic
st.subheader("天气与客流关系")
wt_df = get_weather_traffic_correlation(start, end)
if not wt_df.empty:
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**温度 vs 总进入人数**")
        corr = pearson_correlation(wt_df, "temperature_c", "total_enter")
        st.caption(f"相关性: {corr['interpretation']}")
        fig = create_scatter(wt_df, "temperature_c", "total_enter", color="weather_type",
                             trendline="ols",
                             labels={"temperature_c": "温度(°C)", "total_enter": "进入人数", "weather_type": "天气"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**各天气类型平均客流**")
        weather_avg = wt_df.groupby("weather_type").agg(
            avg_enter=("total_enter", "mean"),
            avg_stay=("total_stay", "mean"),
            avg_queue=("avg_queue", "mean"),
        ).reset_index()
        fig = create_bar(weather_avg, "weather_type", "avg_enter",
                         labels={"weather_type": "天气", "avg_enter": "平均进入人数"})
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Dual axis: temperature + traffic
    st.subheader("温度与客流叠加趋势")
    daily = wt_df.groupby("weather_date").agg(
        temperature=("temperature_c", "first"),
        total_enter=("total_enter", "sum"),
    ).reset_index().rename(columns={"weather_date": "date"})
    fig = create_dual_axis(daily, "date", "total_enter", "temperature",
                           y1_name="总进入人数", y2_name="温度(°C)")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Weather vs Orders
st.subheader("天气与订单关系")
wo_df = get_weather_order_correlation(start, end)
if not wo_df.empty:
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**温度 vs 订单数**")
        corr = pearson_correlation(wo_df, "temperature_c", "order_count")
        st.caption(f"相关性: {corr['interpretation']}")
        fig = create_scatter(wo_df, "temperature_c", "order_count", color="weather_type",
                             trendline="ols",
                             labels={"temperature_c": "温度(°C)", "order_count": "订单数", "weather_type": "天气"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**工作日 vs 休息日订单对比**")
        comp = weekday_weekend_comparison(wo_df, "order_count")
        if comp:
            c1, c2, c3 = st.columns(3)
            c1.metric("工作日均订单", f"{comp['weekday_mean']:.1f}")
            c2.metric("休息日均订单", f"{comp['weekend_mean']:.1f}")
            sig_text = "显著差异" if comp["significant"] else "无显著差异"
            c3.metric("T检验结果", sig_text, f"p={comp['p_value']:.4f}")

st.markdown("---")

# Correlation matrix
st.subheader("多变量相关性矩阵")
if not wt_df.empty and not wo_df.empty:
    merged = pd.merge(wt_df, wo_df[["weather_date", "order_count", "total_quantity"]],
                      left_on="weather_date", right_on="weather_date", how="inner")
    cols = ["temperature_c", "total_enter", "total_stay", "avg_queue", "order_count"]
    available = [c for c in cols if c in merged.columns]
    if len(available) >= 3:
        corr_mat = correlation_matrix(merged, available)
        fig = create_heatmap(
            corr_mat.values.tolist(),
            corr_mat.columns.tolist(),
            corr_mat.index.tolist(),
            title="变量相关性矩阵",
            color_scale="RdBu_r",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("各天气类型统计摘要")
    summary = wo_df.groupby("weather_type").agg(
        天数=("weather_date", "count"),
        平均订单数=("order_count", "mean"),
        订单标准差=("order_count", "std"),
        平均温度=("temperature_c", "mean"),
    ).round(2).reset_index()
    st.dataframe(summary, use_container_width=True)
