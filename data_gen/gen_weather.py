# -*- coding: utf-8 -*-
"""生成 180 天天气数据（2025-10-01 到 2026-03-31）"""
import random
from datetime import date, timedelta

random.seed(42)

# 厦门翔安季节性温度范围
SEASONAL_TEMP = {
    10: (20, 28), 11: (16, 24), 12: (10, 18),
    1: (8, 16), 2: (10, 18), 3: (14, 22),
}
WEATHER_WEIGHTS = {
    10: {"晴": 35, "多云": 30, "阴": 20, "小雨": 12, "大雨": 3},
    11: {"晴": 25, "多云": 25, "阴": 25, "小雨": 18, "大雨": 7},
    12: {"晴": 15, "多云": 20, "阴": 30, "小雨": 25, "大雨": 10},
    1: {"晴": 15, "多云": 20, "阴": 30, "小雨": 25, "大雨": 10},
    2: {"晴": 20, "多云": 25, "阴": 25, "小雨": 22, "大雨": 8},
    3: {"晴": 25, "多云": 25, "阴": 20, "小雨": 22, "大雨": 8},
}

# 2025-2026 中国公共假期
HOLIDAYS = {
    date(2025, 10, 1), date(2025, 10, 2), date(2025, 10, 3), date(2025, 10, 4),
    date(2025, 10, 5), date(2025, 10, 6), date(2025, 10, 7),
    date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3),
    date(2026, 1, 28), date(2026, 1, 29), date(2026, 1, 30), date(2026, 1, 31),
    date(2026, 2, 1), date(2026, 2, 2), date(2026, 2, 3), date(2026, 2, 4),
    date(2026, 3, 8),
}


def _pick_weather(month):
    weights = WEATHER_WEIGHTS[month]
    types = list(weights.keys())
    probs = [weights[t] / 100 for t in types]
    return random.choices(types, weights=probs, k=1)[0]


def generate_weather(start_date=None):
    if start_date is None:
        start_date = date(2025, 10, 1)
    end_date = date(2026, 3, 31)

    records = []
    current = start_date
    prev_temp = 24.0

    while current <= end_date:
        month = current.month
        temp_low, temp_high = SEASONAL_TEMP[month]
        # Random walk for temperature
        delta = random.gauss(0, 1.5)
        temp = max(temp_low, min(temp_high, prev_temp + delta))
        temp = round(temp, 1)
        prev_temp = temp

        weather_type = _pick_weather(month)
        is_weekend = current.weekday() >= 5
        is_holiday = current in HOLIDAYS
        is_workday = 0 if (is_weekend or is_holiday) else 1

        records.append({
            "weather_date": current,
            "weather_type": weather_type,
            "temperature_c": temp,
            "is_workday": is_workday,
        })
        current += timedelta(days=1)
    return records


def insert_weather(conn, records):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM weather_log")
    cursor.execute("DBCC CHECKIDENT ('weather_log', RESEED, 0)")
    conn.commit()

    for r in records:
        cursor.execute(
            "INSERT INTO weather_log (weather_date, weather_type, temperature_c, is_workday) VALUES (%s,%s,%s,%s)",
            (str(r["weather_date"]), r["weather_type"], r["temperature_c"], r["is_workday"])
        )
    conn.commit()
    print(f"  天气数据: 插入 {len(records)} 条")
    return records


if __name__ == "__main__":
    import pymssql
    conn = pymssql.connect(server="localhost", user="sa", password="YourStrongPassw0rd!",
                           database="SmartCanteenDB", port=1433, autocommit=True)
    records = generate_weather()
    insert_weather(conn, records)
    conn.close()
