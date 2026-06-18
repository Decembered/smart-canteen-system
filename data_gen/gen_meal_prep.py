# -*- coding: utf-8 -*-
"""生成备餐计划数据"""
import random
from datetime import datetime

random.seed(42)


def generate_meal_prep(conn, weather_records):
    """基于天气和课程数据生成备餐计划，并回填实际销量"""
    cursor = conn.cursor(as_dict=True)

    # 获取窗口信息
    cursor.execute("SELECT window_id, canteen_id FROM window_info WHERE is_open = 1")
    windows = cursor.fetchall()

    # 获取课程数据（按星期汇总人数）
    cursor.execute("SELECT weekday, SUM(student_count) AS total FROM course_schedule GROUP BY weekday")
    course_by_weekday = {}
    for row in cursor:
        course_by_weekday[row["weekday"]] = row["total"]

    # 获取天气系数
    weather_factor_map = {}
    for w in weather_records:
        wt = w["weather_type"]
        if wt in ("大雨", "雪"):
            wf = 1.20
        elif wt == "小雨":
            wf = 1.12
        elif wt == "阴":
            wf = 1.05
        else:
            wf = 1.0
        weather_factor_map[str(w["weather_date"])] = wf

    plans = []
    for w in weather_records:
        dt = w["weather_date"]
        weekday = dt.isoweekday()  # 1=Mon, 7=Sun
        wf = weather_factor_map.get(str(dt), 1.0)
        course_people = course_by_weekday.get(weekday, 80)  # 周末默认 80

        for win in windows:
            wid = win["window_id"]
            cid = win["canteen_id"]
            # 每个窗口有不同基础值
            base = 30 + (wid * 3)
            predicted = int((course_people / 12.0 + base) * wf)
            suggested = int(predicted * 1.12)

            for meal in ["早餐", "午餐", "晚餐"]:
                if meal == "早餐":
                    predicted_m = max(10, int(predicted * 0.35))
                    suggested_m = max(12, int(suggested * 0.35))
                elif meal == "午餐":
                    predicted_m = predicted
                    suggested_m = suggested
                else:
                    predicted_m = max(10, int(predicted * 0.55))
                    suggested_m = max(12, int(suggested * 0.55))

                plans.append({
                    "canteen_id": cid,
                    "window_id": wid,
                    "plan_date": dt,
                    "meal_period": meal,
                    "predicted_traffic": predicted_m,
                    "suggested_servings": suggested_m,
                })
    return plans


def insert_meal_prep(conn, plans):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM meal_prep_plan")
    cursor.execute("DBCC CHECKIDENT ('meal_prep_plan', RESEED, 0)")
    conn.commit()

    batch_size = 500
    for i in range(0, len(plans), batch_size):
        batch = plans[i:i + batch_size]
        for p in batch:
            cursor.execute(
                "INSERT INTO meal_prep_plan (canteen_id, window_id, plan_date, meal_period, predicted_traffic, suggested_servings, actual_sales) VALUES (%s,%s,%s,%s,%s,%s,0)",
                (p["canteen_id"], p["window_id"], str(p["plan_date"]), p["meal_period"],
                 p["predicted_traffic"], p["suggested_servings"])
            )
        conn.commit()

    # 回填实际销量
    cursor.execute("""
        UPDATE p
        SET actual_sales = s.sales_count
        FROM meal_prep_plan p
        INNER JOIN (
            SELECT w.window_id, CAST(o.order_time AS DATE) AS order_date,
                CASE
                    WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
                    WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
                    ELSE N'晚餐'
                END AS meal_period,
                SUM(o.quantity) AS sales_count
            FROM orders o
            JOIN dish_info d ON o.dish_id = d.dish_id
            JOIN window_info w ON d.window_id = w.window_id
            GROUP BY w.window_id, CAST(o.order_time AS DATE),
                CASE
                    WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
                    WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
                    ELSE N'晚餐'
                END
        ) s ON p.window_id = s.window_id AND p.plan_date = s.order_date AND p.meal_period = s.meal_period
    """)
    conn.commit()
    print(f"  备餐计划: 插入 {len(plans)} 条，已回填实际销量")
