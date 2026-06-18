# -*- coding: utf-8 -*-
"""生成 180 天客流监控数据"""
import random
from datetime import datetime, timedelta

random.seed(42)


def generate_traffic(weather_records):
    """根据天气记录生成客流数据"""
    records = []
    # 食堂基础参数: (canteen_id, base_enter, base_stay, base_queue, popularity)
    canteens = [
        (1, 55, 40, 70, 1.15),   # 思源 - 最受欢迎
        (2, 50, 35, 65, 1.0),    # 丰庭
        (3, 52, 38, 68, 1.08),   # 竞丰
    ]
    time_slots = [
        (8, 0, "breakfast"),     # 早餐 08:00
        (11, 30, "pre_lunch"),   # 午餐前 11:30
        (12, 0, "lunch"),        # 午餐高峰 12:00
        (17, 30, "dinner"),      # 晚餐 17:30
    ]

    # 考试周（大约在1月中旬和3月中旬）
    exam_periods = []
    for d in weather_records:
        dt = d["weather_date"]
        if (dt.month == 1 and 8 <= dt.day <= 18) or (dt.month == 3 and 10 <= dt.day <= 18):
            exam_periods.append(dt)

    for w in weather_records:
        dt = w["weather_date"]
        is_workday = w["is_workday"]
        weather_type = w["weather_type"]

        # 天气系数
        if weather_type == "大雨":
            wf = 1.25
        elif weather_type == "小雨":
            wf = 1.15
        elif weather_type == "阴":
            wf = 1.05
        else:
            wf = 1.0

        # 周末系数
        weekend_factor = 0.6 if not is_workday else 1.0

        # 考试周系数
        is_exam = dt in exam_periods

        for canteen_id, base_enter, base_stay, base_queue, pop in canteens:
            for hour, minute, slot in time_slots:
                # 时段基础调整
                if slot == "breakfast":
                    slot_factor = 0.4
                    exam_factor = 0.7 if is_exam else 1.0
                elif slot == "pre_lunch":
                    slot_factor = 0.8
                    exam_factor = 0.8 if is_exam else 1.0
                elif slot == "lunch":
                    slot_factor = 1.0
                    exam_factor = 0.8 if is_exam else 1.0
                else:  # dinner
                    slot_factor = 0.7
                    exam_factor = 1.1 if is_exam else 1.0

                factor = wf * weekend_factor * pop * slot_factor * exam_factor
                noise = random.gauss(1.0, 0.08)

                enter = max(5, int(base_enter * factor * noise))
                leave = max(0, int(enter * random.uniform(0.3, 0.5)))
                stay = max(0, enter - leave + int(random.gauss(0, 3)))
                queue = max(10, int(base_queue * factor * noise))

                monitor_time = datetime(dt.year, dt.month, dt.day, hour, minute, 0)
                records.append({
                    "canteen_id": canteen_id,
                    "monitor_time": monitor_time,
                    "enter_count": enter,
                    "leave_count": leave,
                    "stay_count": stay,
                    "avg_queue_seconds": queue,
                })
    return records


def insert_traffic(conn, records):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM traffic_monitoring")
    cursor.execute("DBCC CHECKIDENT ('traffic_monitoring', RESEED, 0)")
    conn.commit()

    for r in records:
        cursor.execute(
            "INSERT INTO traffic_monitoring (canteen_id, monitor_time, enter_count, leave_count, stay_count, avg_queue_seconds) VALUES (%s,%s,%s,%s,%s,%s)",
            (r["canteen_id"], r["monitor_time"], r["enter_count"], r["leave_count"], r["stay_count"], r["avg_queue_seconds"])
        )
    conn.commit()
    print(f"  客流数据: 插入 {len(records)} 条")
