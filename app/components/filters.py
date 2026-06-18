import streamlit as st
from datetime import date, timedelta
from app.db import run_query


def date_range_filter(key="date_range", default_days=30):
    end = date(2026, 3, 31)  # 数据最新日期
    start = end - timedelta(days=default_days)
    return st.sidebar.date_input(
        "选择日期范围",
        value=(start, end),
        key=key,
    )


def canteen_filter(key="canteen"):
    df = run_query("SELECT canteen_id, canteen_name FROM canteen_info ORDER BY canteen_id")
    if df.empty:
        return []
    options = df["canteen_name"].tolist()
    selected = st.sidebar.multiselect("选择食堂", options, default=options, key=key)
    ids = df[df["canteen_name"].isin(selected)]["canteen_id"].tolist()
    return ids


def meal_period_filter(key="meal_period"):
    return st.sidebar.selectbox("餐段", ["全部", "早餐", "午餐", "晚餐"], key=key)


def student_selector(key="student"):
    df = run_query("SELECT student_id, student_no, student_name FROM student_info ORDER BY student_id")
    if df.empty:
        return None, None
    df["label"] = df["student_no"] + " - " + df["student_name"]
    selected = st.sidebar.selectbox("选择学生", df["label"].tolist(), key=key)
    row = df[df["label"] == selected].iloc[0]
    return int(row["student_id"]), row["student_name"]


def window_selector(key="window"):
    df = run_query("""
        SELECT w.window_id, w.window_name, c.canteen_name
        FROM window_info w JOIN canteen_info c ON w.canteen_id = c.canteen_id
        ORDER BY c.canteen_id, w.window_id
    """)
    if df.empty:
        return None
    df["label"] = df["canteen_name"] + " - " + df["window_name"]
    selected = st.sidebar.selectbox("选择窗口", df["label"].tolist(), key=key)
    row = df[df["label"] == selected].iloc[0]
    return int(row["window_id"])
