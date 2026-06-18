import pymssql
import pandas as pd
import streamlit as st

CONN_DICT = {
    "server": "localhost",
    "port": 1433,
    "user": "sa",
    "password": "YourStrongPassw0rd!",
    "database": "SmartCanteenDB",
}


@st.cache_resource
def get_connection():
    return pymssql.connect(**CONN_DICT, autocommit=True, charset="utf8")


def run_query(sql, params=None):
    try:
        conn = get_connection()
        cursor = conn.cursor(as_dict=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)
    except pymssql.OperationalError:
        get_connection.clear()
        st.error("数据库连接已断开，请刷新页面重试。")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"查询出错: {e}")
        return pd.DataFrame()


def run_scalar(sql, params=None):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return row[0] if row else None
    except Exception as e:
        st.error(f"查询出错: {e}")
        return None
