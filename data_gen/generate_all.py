# -*- coding: utf-8 -*-
"""
数据扩展总调度器
用法: cd ~/Desktop/sql大爷 && python data_gen/generate_all.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pymssql
from gen_students import generate_students, insert_students
from gen_weather import generate_weather, insert_weather
from gen_courses import generate_courses, insert_courses
from gen_traffic import generate_traffic, insert_traffic
from gen_orders import generate_orders, insert_orders
from gen_meal_prep import generate_meal_prep, insert_meal_prep


def main():
    print("=" * 50)
    print("智慧食堂数据扩展工具")
    print("=" * 50)

    conn = pymssql.connect(
        server="localhost", user="sa", password="YourStrongPassw0rd!",
        database="SmartCanteenDB", port=1433, autocommit=True
    )
    cursor = conn.cursor()

    # 禁用触发器
    print("\n[1/8] 禁用触发器...")
    cursor.execute("DISABLE TRIGGER ALL ON orders")
    conn.commit()

    # 按依赖顺序清空数据
    print("[2/8] 清空旧数据...")
    for table in ["orders", "meal_prep_plan", "traffic_monitoring",
                   "course_schedule", "weather_log", "student_info"]:
        cursor.execute(f"DELETE FROM {table}")
        cursor.execute(f"DBCC CHECKIDENT ('{table}', RESEED, 0)")
    conn.commit()

    # 生成学生
    print("[3/8] 生成学生数据...")
    students = generate_students(500)
    insert_students(conn, students)

    # 生成天气
    print("[4/8] 生成天气数据...")
    weather = generate_weather()
    insert_weather(conn, weather)

    # 生成课程
    print("[5/8] 生成课程数据...")
    courses = generate_courses()
    insert_courses(conn, courses)

    # 获取菜品数据
    cursor.execute("SELECT dish_id, window_id, price, dish_name FROM dish_info")
    dishes = []
    for row in cursor:
        dishes.append({
            "dish_id": row[0], "window_id": row[1],
            "price": row[2], "dish_name": row[3],
        })

    # 获取学生 ID
    cursor.execute("SELECT student_id FROM student_info")
    student_ids = [{"student_id": row[0]} for row in cursor]

    # 生成客流
    print("[6/8] 生成客流数据...")
    traffic = generate_traffic(weather)
    insert_traffic(conn, traffic)

    # 生成订单
    print("[7/8] 生成订单数据...")
    orders = generate_orders(weather, student_ids, dishes)
    insert_orders(conn, orders)

    # 生成备餐计划
    print("[8/8] 生成备餐计划...")
    plans = generate_meal_prep(conn, weather)
    insert_meal_prep(conn, plans)

    # 启用触发器
    print("\n启用触发器...")
    cursor.execute("ENABLE TRIGGER ALL ON orders")
    conn.commit()

    # 统计
    print("\n" + "=" * 50)
    print("数据统计:")
    for table in ["student_info", "weather_log", "course_schedule",
                   "traffic_monitoring", "orders", "meal_prep_plan"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table}: {count:,} 条")
    print("=" * 50)
    print("数据扩展完成！")

    conn.close()


if __name__ == "__main__":
    main()
