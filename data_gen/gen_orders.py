# -*- coding: utf-8 -*-
"""生成 5400+ 订单数据"""
import random
from datetime import datetime, timedelta

random.seed(42)


def generate_orders(weather_records, students, dishes):
    """生成订单数据，考虑工作日/周末、天气、季节、菜品热度"""
    orders = []

    # 菜品热度权重（基于价格和类型）
    dish_popularity = {}
    for d in dishes:
        did = d["dish_id"]
        price = float(d["price"])
        # 价格适中的菜品更受欢迎
        price_factor = 1.2 if 12 <= price <= 17 else (0.8 if price > 18 else 1.0)
        dish_popularity[did] = price_factor

    # 学生活跃度（Zipf-like 分布）
    student_ids = [s["student_id"] for s in students]
    student_weights = [1.0 / (i + 1) ** 0.5 for i in range(len(student_ids))]
    total_w = sum(student_weights)
    student_probs = [w / total_w for w in student_weights]

    # 窗口与餐段映射
    # 早餐窗口: 10 (竞丰早餐)
    # 午餐: 所有窗口
    # 晚餐: 所有窗口
    breakfast_dishes = [d for d in dishes if d["window_id"] == 10]
    lunch_dishes = dishes
    dinner_dishes = [d for d in dishes if d["window_id"] != 10]

    for w in weather_records:
        dt = w["weather_date"]
        is_workday = w["is_workday"]
        weather_type = w["weather_type"]

        # 基础订单数
        base_orders = random.randint(28, 35) if is_workday else random.randint(14, 22)

        # 天气修正
        if weather_type in ("小雨", "大雨"):
            base_orders = int(base_orders * 1.12)

        # 月份修正（冬天热食需求更高）
        month = dt.month
        if month in (12, 1, 2):
            base_orders = int(base_orders * 1.05)

        # 餐段分配: 早餐20%, 午餐55%, 晚餐25%
        breakfast_count = max(1, int(base_orders * 0.20))
        lunch_count = max(1, int(base_orders * 0.55))
        dinner_count = max(1, base_orders - breakfast_count - lunch_count)

        # 季节性菜品偏好
        cold_month = month in (12, 1, 2)

        for period, count, dish_pool in [
            ("breakfast", breakfast_count, breakfast_dishes),
            ("lunch", lunch_count, lunch_dishes),
            ("dinner", dinner_count, dinner_dishes),
        ]:
            for _ in range(count):
                # 选学生
                student_id = random.choices(student_ids, weights=student_probs, k=1)[0]

                # 选菜品（带热度权重）
                weights = []
                for d in dish_pool:
                    w_val = dish_popularity[d["dish_id"]]
                    # 冬季偏好热食
                    if cold_month and any(k in d["dish_name"] for k in ["砂锅", "汤", "面", "粥"]):
                        w_val *= 1.3
                    # 夏季偏好轻食
                    if not cold_month and any(k in d["dish_name"] for k in ["轻食", "沙拉", "水果"]):
                        w_val *= 1.2
                    weights.append(w_val)
                dish = random.choices(dish_pool, weights=weights, k=1)[0]

                # 时间
                if period == "breakfast":
                    hour = random.randint(7, 9)
                elif period == "lunch":
                    hour = random.randint(11, 13)
                else:
                    hour = random.randint(17, 19)
                minute = random.randint(0, 59)
                order_time = datetime(dt.year, dt.month, dt.day, hour, minute, 0)

                # 学生每餐通常点 2-3 份（主菜+配菜/饮料），早餐 1-2 份
                if period == "breakfast":
                    qty = random.choices([1, 2], weights=[0.4, 0.6])[0]
                else:
                    qty = random.choices([2, 3], weights=[0.5, 0.5])[0]

                orders.append({
                    "student_id": student_id,
                    "dish_id": dish["dish_id"],
                    "weather_date": dt,
                    "order_time": order_time,
                    "quantity": qty,
                    "paid_amount": float(dish["price"]) * qty,
                })
    return orders


def insert_orders(conn, orders):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders")
    cursor.execute("DBCC CHECKIDENT ('orders', RESEED, 0)")
    conn.commit()

    # 先获取 weather_id 映射
    cursor.execute("SELECT weather_id, weather_date FROM weather_log")
    weather_map = {}
    for row in cursor:
        weather_map[str(row[1])] = row[0]

    batch_size = 500
    for i in range(0, len(orders), batch_size):
        batch = orders[i:i + batch_size]
        for o in batch:
            weather_id = weather_map.get(str(o["weather_date"]))
            cursor.execute(
                "INSERT INTO orders (student_id, dish_id, weather_id, order_time, quantity, paid_amount) VALUES (%s,%s,%s,%s,%s,%s)",
                (o["student_id"], o["dish_id"], weather_id, o["order_time"], o["quantity"], o["paid_amount"])
            )
        conn.commit()
    print(f"  订单数据: 插入 {len(orders)} 条")
