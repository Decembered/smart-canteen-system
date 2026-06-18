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

    # 每个窗口基础备餐量（与实际订单量匹配，每窗口/餐段约 2-8 份）
    window_base = {}
    for win in windows:
        wid = win["window_id"]
        # 早餐窗口(10)稍高，其他窗口随机
        if wid == 10:
            window_base[wid] = 6  # 早餐窗口
        else:
            window_base[wid] = random.randint(3, 5)

    plans = []
    for w in weather_records:
        dt = w["weather_date"]
        weekday = dt.isoweekday()
        wf = weather_factor_map.get(str(dt), 1.0)
        is_weekend = weekday >= 6

        for win in windows:
            wid = win["window_id"]
            cid = win["canteen_id"]
            base = window_base[wid]

            for meal in ["早餐", "午餐", "晚餐"]:
                if meal == "早餐":
                    base_m = max(2, int(base * 0.6))
                elif meal == "午餐":
                    base_m = base
                else:
                    base_m = max(2, int(base * 0.75))

                # 周末减少
                if is_weekend:
                    base_m = max(1, int(base_m * 0.5))

                # 天气修正
                predicted = max(1, int(base_m * wf))
                # 备餐量 = 预测 + 5-15% 缓冲
                suggested = max(1, int(predicted * random.uniform(1.05, 1.15)))

                plans.append({
                    "canteen_id": cid,
                    "window_id": wid,
                    "plan_date": dt,
                    "meal_period": meal,
                    "predicted_traffic": predicted,
                    "suggested_servings": suggested,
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
