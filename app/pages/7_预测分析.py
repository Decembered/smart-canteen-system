import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
import plotly.graph_objects as go
from app.queries import get_window_daily_sales, get_window_list, get_daily_order_count, get_daily_traffic
from app.analytics.forecasting import holt_winters_forecast, linear_trend_forecast, what_if_demand
from app.analytics.timeseries import trend_decomposition, detect_trend_direction
from app.analytics.anomaly import detect_order_anomalies, detect_traffic_anomalies
from app.components.charts import create_trend_line, create_bar
from app.components.filters import date_range_filter, window_selector

st.set_page_config(page_title="预测分析", page_icon="🔮", layout="wide")
st.title("🔮 预测分析")
st.markdown("---")

date_range = date_range_filter("forecast_date", default_days=90)
start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)

tab1, tab2, tab3, tab4 = st.tabs(["需求预测", "What-if 场景", "趋势分解", "异常检测"])

with tab1:
    st.subheader("窗口销量预测（7 天）")
    window_id = window_selector("forecast_window")
    if window_id:
        ws_df = get_window_daily_sales(window_id, start, end)
        if not ws_df.empty and len(ws_df) >= 7:
            ts = ws_df.set_index("date")["sales_count"]
            ts.index = pd.to_datetime(ts.index)

            method = st.radio("预测方法", ["Holt-Winters (推荐)", "线性趋势"], horizontal=True)

            if "Holt" in method:
                forecast = holt_winters_forecast(ts, forecast_periods=7)
            else:
                forecast = linear_trend_forecast(ts, forecast_periods=7)

            if forecast is not None and not forecast.empty:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=ts.index, y=ts.values, mode="lines+markers",
                                         name="历史数据", line=dict(color="blue")))
                fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["predicted"],
                                         mode="lines+markers", name="预测", line=dict(color="red", dash="dash")))
                fig.add_trace(go.Scatter(
                    x=pd.concat([forecast["date"], forecast["date"][::-1]]),
                    y=pd.concat([forecast["upper_bound"], forecast["lower_bound"][::-1]]),
                    fill="toself", fillcolor="rgba(255,0,0,0.1)", line=dict(width=0),
                    name="95% 置信区间",
                ))
                fig.update_layout(
                    font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
                    template="plotly_white", height=450,
                    xaxis_title="日期", yaxis_title="销量",
                )
                st.plotly_chart(fig, use_container_width=True)

                st.dataframe(forecast.rename(columns={
                    "date": "日期", "predicted": "预测销量",
                    "lower_bound": "下界", "upper_bound": "上界"
                }), use_container_width=True)

                trend = detect_trend_direction(ts)
                st.info(f"当前趋势方向: **{trend}**")
        else:
            st.info("数据不足（需要至少 7 天数据）")

with tab2:
    st.subheader("What-if 需求模拟")
    col1, col2, col3 = st.columns(3)
    with col1:
        base_demand = st.slider("基础需求量", 20, 100, 50)
        temperature = st.slider("温度 (°C)", 5, 38, 25)
    with col2:
        is_workday = st.toggle("工作日", value=True)
        is_exam = st.toggle("考试周", value=False)
    with col3:
        predicted = what_if_demand(base_demand, temperature, is_workday, is_exam)
        delta = predicted - base_demand
        st.metric("预测需求量", f"{predicted:.0f}", f"{delta:+.0f}")

    st.markdown("---")
    st.markdown("**不同温度下的需求变化**")
    temps = list(range(5, 39, 2))
    demands_workday = [what_if_demand(base_demand, t, True, is_exam) for t in temps]
    demands_weekend = [what_if_demand(base_demand, t, False, is_exam) for t in temps]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=temps, y=demands_workday, mode="lines+markers", name="工作日"))
    fig.add_trace(go.Scatter(x=temps, y=demands_weekend, mode="lines+markers", name="休息日"))
    fig.update_layout(
        font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
        template="plotly_white", height=400,
        xaxis_title="温度(°C)", yaxis_title="预测需求量",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("时间序列趋势分解")
    metric = st.selectbox("选择指标", ["每日订单数", "每日客流"])
    if metric == "每日订单数":
        ts_df = get_daily_order_count(start, end)
        if not ts_df.empty:
            ts = ts_df.set_index("date")["order_count"]
            ts.index = pd.to_datetime(ts.index)
    else:
        ts_df = get_daily_traffic(start, end)
        if not ts_df.empty:
            ts = ts_df.set_index("date")["total_enter"]
            ts.index = pd.to_datetime(ts.index)

    if not ts_df.empty and len(ts) >= 14:
        decomp = trend_decomposition(ts)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=ts.index, y=ts.values, mode="lines", name="原始", line=dict(color="blue")))
        fig.add_trace(go.Scatter(x=ts.index, y=decomp["trend"].values, mode="lines", name="趋势", line=dict(color="red", width=2)))
        fig.update_layout(
            font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
            template="plotly_white", height=300, margin=dict(t=30),
            xaxis_title="日期", yaxis_title="值",
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=ts.index, y=decomp["seasonal"].values, mode="lines", name="季节性"))
            fig2.update_layout(
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
                template="plotly_white", height=250, margin=dict(t=30),
                title="季节性分量(周)", xaxis_title="日期", yaxis_title="值",
            )
            st.plotly_chart(fig2, use_container_width=True)
        with col2:
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=ts.index, y=decomp["residual"].values, mode="lines", name="残差"))
            fig3.update_layout(
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
                template="plotly_white", height=250, margin=dict(t=30),
                title="残差分量", xaxis_title="日期", yaxis_title="值",
            )
            st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("数据不足（需要至少 14 天数据）")

with tab4:
    st.subheader("异常检测")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**订单异常**")
        order_df = get_daily_order_count(start, end)
        if not order_df.empty:
            order_anomalies = detect_order_anomalies(order_df)
            if not order_anomalies.empty:
                st.warning(f"检测到 {len(order_anomalies)} 个订单异常")
                st.dataframe(order_anomalies, use_container_width=True)
            else:
                st.success("未检测到订单异常")

    with col2:
        st.markdown("**客流异常**")
        traffic_df = get_daily_traffic(start, end)
        if not traffic_df.empty:
            traffic_anomalies = detect_traffic_anomalies(traffic_df)
            if not traffic_anomalies.empty:
                st.warning(f"检测到 {len(traffic_anomalies)} 个客流异常")
                st.dataframe(traffic_anomalies, use_container_width=True)
            else:
                st.success("未检测到客流异常")
