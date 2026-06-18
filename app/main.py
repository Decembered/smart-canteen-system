import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.db import run_scalar
from app.queries import get_table_counts

st.set_page_config(
    page_title="智慧食堂管理系统",
    page_icon="🍽️",
    layout="wide",
)

st.title("🍽️ 多源数据融合的智慧食堂备餐与膳食管理系统")
st.markdown("---")

st.markdown("""
> 本系统面向高校食堂备餐、拥挤预警、剩餐控制和膳食营养管理场景，
> 使用课程表、天气、客流、订单和菜品营养等多源数据构建。
> 通过左侧导航栏访问各功能模块。
""")

st.subheader("系统概况")

counts = get_table_counts()
if counts:
    labels = {
        "canteen_info": "食堂", "window_info": "窗口", "dish_info": "菜品",
        "student_info": "学生", "course_schedule": "课程", "weather_log": "天气记录",
        "traffic_monitoring": "客流监测", "orders": "订单", "meal_prep_plan": "备餐计划",
    }
    cols = st.columns(3)
    for i, (table, label) in enumerate(labels.items()):
        with cols[i % 3]:
            st.metric(f"{label}", f"{counts.get(table, 0):,} 条")

st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    st.subheader("功能模块")
    st.markdown("""
    | 页面 | 功能 |
    |------|------|
    | 📊 总览仪表盘 | 关键指标、订单趋势、拥挤度概览 |
    | 🍜 食堂拥挤度 | 实时拥挤度仪表盘、客流趋势、时段热力图 |
    | 📈 订单与销量分析 | 销售趋势、菜品排行、餐段分布 |
    | 🌧️ 天气影响分析 | 天气与客流/订单相关性分析 |
    | 🥗 学生营养分析 | 个人营养摄入、卡路里分布、专业对比 |
    | 📋 备餐计划与预测 | 预测精度、浪费分析、存储过程调用 |
    | 🔮 预测分析 | 需求预测、What-if 场景、异常检测 |
    """)

with col2:
    st.subheader("技术架构")
    st.markdown("""
    - **数据库**: SQL Server 2022 (Docker)
    - **前端**: Streamlit 多页面应用
    - **图表**: Plotly 交互式可视化
    - **分析**: pandas + scipy + scikit-learn + statsmodels
    - **数据源**: 课程表、天气、客流、订单、菜品营养
    """)

st.markdown("---")
st.caption("数据库系统课程大作业 | 厦门大学翔安校区 | 2026")
