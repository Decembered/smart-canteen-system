import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.queries import get_canteen_crowding, get_traffic_trend, get_traffic_heatmap
from app.components.charts import create_gauge, create_trend_line, create_heatmap
from app.components.filters import date_range_filter, canteen_filter
from app.utils import CANTEEN_NAMES

st.set_page_config(page_title="食堂拥挤度", page_icon="🍜", layout="wide")
st.title("🍜 食堂拥挤度监控")
st.markdown("---")

# Sidebar filters
date_range = date_range_filter("crowding_date", default_days=30)
canteen_ids = canteen_filter("crowding_canteen")

# Real-time crowding gauges
st.subheader("实时拥挤度")
crowding = get_canteen_crowding()
if not crowding.empty:
    cols = st.columns(3)
    for i, (_, row) in enumerate(crowding.iterrows()):
        with cols[i]:
            fig = create_gauge(row["stay_count"], row["max_capacity"], row["canteen_name"])
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"排队时长: {row['avg_queue_seconds']}s | 进入: {row['enter_count']} | 离开: {row['leave_count']}")
else:
    st.warning("暂无拥挤度数据")

st.markdown("---")

# Traffic trend
st.subheader("客流趋势")
start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)
traffic_df = get_traffic_trend(canteen_ids, start, end)
if not traffic_df.empty:
    tab1, tab2, tab3 = st.tabs(["进入人数", "滞留人数", "排队时长"])
    with tab1:
        fig = create_trend_line(traffic_df, "date", "enter_count", color="canteen_name",
                                labels={"date": "日期", "enter_count": "进入人数", "canteen_name": "食堂"})
        st.plotly_chart(fig, use_container_width=True)
    with tab2:
        fig = create_trend_line(traffic_df, "date", "stay_count", color="canteen_name",
                                labels={"date": "日期", "stay_count": "滞留人数", "canteen_name": "食堂"})
        st.plotly_chart(fig, use_container_width=True)
    with tab3:
        fig = create_trend_line(traffic_df, "date", "avg_queue_seconds", color="canteen_name",
                                labels={"date": "日期", "avg_queue_seconds": "平均排队秒数", "canteen_name": "食堂"})
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("暂无客流数据")

st.markdown("---")

# Traffic heatmap by time slot
st.subheader("时段客流热力图")
heatmap_df = get_traffic_heatmap()
if not heatmap_df.empty:
    heatmap_df["time_slot"] = heatmap_df["time_slot"].astype(str).str[:5]
    pivot = heatmap_df.pivot_table(index="canteen_name", columns="time_slot", values="stay_count", aggfunc="mean")
    if not pivot.empty:
        fig = create_heatmap(
            pivot.values.tolist(),
            [str(c) for c in pivot.columns],
            pivot.index.tolist(),
            title="各食堂各时段平均滞留人数",
        )
        st.plotly_chart(fig, use_container_width=True)
