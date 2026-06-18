import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
from app.queries import get_student_nutrition, get_nutrition_by_major
from app.components.charts import create_bar, create_box, create_histogram, create_trend_line
from app.components.filters import date_range_filter, student_selector

st.set_page_config(page_title="学生营养分析", page_icon="🥗", layout="wide")
st.title("🥗 学生营养分析")
st.markdown("---")

# Sidebar
date_range = date_range_filter("nutrition_date", default_days=30)
start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (None, None)

tab1, tab2, tab3 = st.tabs(["个人营养追踪", "全体营养分布", "专业营养对比"])

with tab1:
    st.subheader("个人每日营养摄入")
    student_id, student_name = student_selector("nutrition_student")
    if student_id:
        nut_df = get_student_nutrition(student_id, start, end)
        if not nut_df.empty:
            st.markdown(f"**{student_name}** 的营养数据（共 {len(nut_df)} 天有用餐记录）")

            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("平均每日热量", f"{nut_df['total_calories_kcal'].mean():.0f} kcal")
            col2.metric("平均每日蛋白质", f"{nut_df['total_protein_g'].mean():.1f} g")
            col3.metric("平均每日脂肪", f"{nut_df['total_fat_g'].mean():.1f} g")
            col4.metric("平均每日碳水", f"{nut_df['total_carbs_g'].mean():.1f} g")
            col5.metric("平均每日消费", f"¥{nut_df['total_paid_amount'].mean():.1f}")

            fig = create_trend_line(nut_df, "order_date", "total_calories_kcal",
                                    labels={"order_date": "日期", "total_calories_kcal": "热量(kcal)"})
            st.plotly_chart(fig, use_container_width=True)

            # 三大营养素趋势
            import plotly.graph_objects as go
            fig_macro = go.Figure()
            fig_macro.add_trace(go.Scatter(x=nut_df["order_date"], y=nut_df["total_protein_g"],
                                           mode="lines+markers", name="蛋白质(g)", line=dict(color="#e53935")))
            fig_macro.add_trace(go.Scatter(x=nut_df["order_date"], y=nut_df["total_fat_g"],
                                           mode="lines+markers", name="脂肪(g)", line=dict(color="#fb8c00")))
            fig_macro.add_trace(go.Scatter(x=nut_df["order_date"], y=nut_df["total_carbs_g"],
                                           mode="lines+markers", name="碳水(g)", line=dict(color="#43a047")))
            fig_macro.update_layout(
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif"),
                template="plotly_white", height=400,
                xaxis_title="日期", yaxis_title="摄入量(g)",
                legend=dict(x=0.01, y=0.99),
            )
            st.plotly_chart(fig_macro, use_container_width=True)

            with st.expander("查看详细数据"):
                st.dataframe(nut_df, use_container_width=True)
        else:
            st.info("该学生在选定日期范围内无用餐记录")

with tab2:
    st.subheader("全体学生每日热量分布")
    all_nut = get_student_nutrition(start=start, end=end)
    if not all_nut.empty:
        avg_cal = all_nut.groupby("student_no").agg(
            avg_calories=("total_calories_kcal", "mean"),
            avg_protein=("total_protein_g", "mean"),
            avg_fat=("total_fat_g", "mean"),
            avg_carbs=("total_carbs_g", "mean"),
        ).reset_index()

        col1, col2 = st.columns(2)
        with col1:
            fig = create_histogram(avg_cal, "avg_calories",
                                   title="学生平均每日热量分布",
                                   nbins=20,
                                   labels={"avg_calories": "平均每日热量(kcal)"})
            fig.add_vrect(x0=1800, x1=2500, fillcolor="green", opacity=0.1,
                          annotation_text="推荐范围", line_width=0)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig2 = create_histogram(avg_cal, "avg_protein",
                                    title="学生平均每日蛋白质分布",
                                    nbins=20,
                                    labels={"avg_protein": "平均每日蛋白质(g)"})
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            fig3 = create_histogram(avg_cal, "avg_fat",
                                    title="学生平均每日脂肪分布",
                                    nbins=20,
                                    labels={"avg_fat": "平均每日脂肪(g)"})
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            fig4 = create_histogram(avg_cal, "avg_carbs",
                                    title="学生平均每日碳水分布",
                                    nbins=20,
                                    labels={"avg_carbs": "平均每日碳水(g)"})
            st.plotly_chart(fig4, use_container_width=True)

        with st.expander("查看统计摘要"):
            st.dataframe(avg_cal.describe().round(1), use_container_width=True)
    else:
        st.info("暂无营养数据")

with tab3:
    st.subheader("不同专业营养对比")
    major_df = get_nutrition_by_major()
    if not major_df.empty:
        col1, col2 = st.columns(2)
        with col1:
            fig = create_bar(major_df, "major", "avg_calories",
                             labels={"major": "专业", "avg_calories": "平均热量(kcal)"})
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig2 = create_bar(major_df, "major", "avg_protein",
                              labels={"major": "专业", "avg_protein": "平均蛋白质(g)"})
            st.plotly_chart(fig2, use_container_width=True)

        with st.expander("查看详细数据"):
            st.dataframe(major_df, use_container_width=True)
