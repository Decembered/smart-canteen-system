from datetime import date, timedelta

PLOTLY_FONT = dict(family="PingFang SC, Microsoft YaHei, sans-serif")
PLOTLY_TEMPLATE = "plotly_white"


def default_date_range(days=30):
    end = date(2026, 3, 31)  # 数据最新日期
    start = end - timedelta(days=days)
    return start, end


CANTEEN_NAMES = ["思源餐厅", "丰庭餐厅", "竞丰餐厅"]
MEAL_PERIODS = ["早餐", "午餐", "晚餐"]
