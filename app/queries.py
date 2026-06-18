from app.db import run_query, run_scalar


def get_table_counts():
    tables = [
        "canteen_info", "window_info", "dish_info", "student_info",
        "course_schedule", "weather_log", "traffic_monitoring",
        "orders", "meal_prep_plan",
    ]
    result = {}
    for t in tables:
        result[t] = run_scalar(f"SELECT COUNT(*) FROM {t}")
    return result


def get_canteen_crowding():
    return run_query("SELECT * FROM v_current_canteen_crowding ORDER BY capacity_usage_rate DESC")


def get_traffic_trend(canteen_ids=None, start=None, end=None):
    sql = """
        SELECT c.canteen_name, CAST(tm.monitor_time AS DATE) AS date,
               SUM(tm.enter_count) AS enter_count,
               SUM(tm.stay_count) AS stay_count,
               AVG(tm.avg_queue_seconds) AS avg_queue_seconds
        FROM traffic_monitoring tm
        JOIN canteen_info c ON tm.canteen_id = c.canteen_id
        WHERE 1=1
    """
    params = []
    if canteen_ids:
        placeholders = ",".join(["%s"] * len(canteen_ids))
        sql += f" AND tm.canteen_id IN ({placeholders})"
        params.extend(canteen_ids)
    if start:
        sql += " AND CAST(tm.monitor_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(tm.monitor_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY c.canteen_name, CAST(tm.monitor_time AS DATE) ORDER BY date"
    return run_query(sql, tuple(params) if params else None)


def get_traffic_heatmap(target_date=None):
    sql = """
        SELECT c.canteen_name,
               CAST(tm.monitor_time AS TIME) AS time_slot,
               tm.stay_count
        FROM traffic_monitoring tm
        JOIN canteen_info c ON tm.canteen_id = c.canteen_id
    """
    params = None
    if target_date:
        sql += " WHERE CAST(tm.monitor_time AS DATE) = %s"
        params = (str(target_date),)
    sql += " ORDER BY c.canteen_name, time_slot"
    return run_query(sql, params)


def get_daily_sales(start=None, end=None, canteen_ids=None, meal_period=None):
    sql = """
        SELECT CAST(o.order_time AS DATE) AS date,
               SUM(o.paid_amount) AS total_amount,
               SUM(o.quantity) AS total_quantity,
               COUNT(*) AS order_count
        FROM orders o
        JOIN dish_info d ON o.dish_id = d.dish_id
        JOIN window_info w ON d.window_id = w.window_id
        WHERE 1=1
    """
    params = []
    if canteen_ids:
        placeholders = ",".join(["%s"] * len(canteen_ids))
        sql += f" AND w.canteen_id IN ({placeholders})"
        params.extend(canteen_ids)
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    if meal_period and meal_period != "全部":
        if meal_period == "早餐":
            sql += " AND CAST(o.order_time AS TIME) < '10:30'"
        elif meal_period == "午餐":
            sql += " AND CAST(o.order_time AS TIME) >= '10:30' AND CAST(o.order_time AS TIME) < '14:00'"
        else:
            sql += " AND CAST(o.order_time AS TIME) >= '14:00'"
    sql += " GROUP BY CAST(o.order_time AS DATE) ORDER BY date"
    return run_query(sql, tuple(params) if params else None)


def get_top_dishes(n=10, start=None, end=None, canteen_ids=None):
    sql = """
        SELECT TOP (%s)
            c.canteen_name, w.window_name, d.dish_name,
            SUM(o.quantity) AS sales_count, SUM(o.paid_amount) AS sales_amount
        FROM orders o
        JOIN dish_info d ON o.dish_id = d.dish_id
        JOIN window_info w ON d.window_id = w.window_id
        JOIN canteen_info c ON w.canteen_id = c.canteen_id
        WHERE 1=1
    """
    params = [n]
    if canteen_ids:
        placeholders = ",".join(["%s"] * len(canteen_ids))
        sql += f" AND c.canteen_id IN ({placeholders})"
        params.extend(canteen_ids)
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY c.canteen_name, w.window_name, d.dish_name ORDER BY sales_count DESC"
    return run_query(sql, tuple(params))


def get_sales_by_period(start=None, end=None):
    sql = """
        SELECT
            CASE
                WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
                WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
                ELSE N'晚餐'
            END AS meal_period,
            SUM(o.paid_amount) AS total_amount,
            SUM(o.quantity) AS total_quantity,
            COUNT(*) AS order_count
        FROM orders o
        WHERE 1=1
    """
    params = []
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    sql += """
        GROUP BY CASE
            WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
            WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
            ELSE N'晚餐'
        END
    """
    return run_query(sql, tuple(params) if params else None)


def get_sales_heatmap(start=None, end=None):
    sql = """
        SELECT DATEPART(WEEKDAY, o.order_time) AS weekday,
               DATEPART(HOUR, o.order_time) AS hour,
               COUNT(*) AS order_count
        FROM orders o
        WHERE 1=1
    """
    params = []
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY DATEPART(WEEKDAY, o.order_time), DATEPART(HOUR, o.order_time) ORDER BY weekday, hour"
    return run_query(sql, tuple(params) if params else None)


def get_weather_traffic_correlation(start=None, end=None):
    sql = """
        SELECT wl.weather_type, wl.temperature_c, wl.weather_date,
               SUM(tm.enter_count) AS total_enter,
               SUM(tm.stay_count) AS total_stay,
               AVG(tm.avg_queue_seconds) AS avg_queue
        FROM weather_log wl
        JOIN traffic_monitoring tm ON CAST(tm.monitor_time AS DATE) = wl.weather_date
        WHERE 1=1
    """
    params = []
    if start:
        sql += " AND wl.weather_date >= %s"
        params.append(str(start))
    if end:
        sql += " AND wl.weather_date <= %s"
        params.append(str(end))
    sql += " GROUP BY wl.weather_type, wl.temperature_c, wl.weather_date ORDER BY wl.weather_date"
    return run_query(sql, tuple(params) if params else None)


def get_weather_order_correlation(start=None, end=None):
    sql = """
        SELECT wl.weather_type, wl.temperature_c, wl.weather_date, wl.is_workday,
               COUNT(o.order_id) AS order_count,
               SUM(o.quantity) AS total_quantity,
               SUM(o.paid_amount) AS total_amount
        FROM weather_log wl
        LEFT JOIN orders o ON CAST(o.order_time AS DATE) = wl.weather_date
        WHERE 1=1
    """
    params = []
    if start:
        sql += " AND wl.weather_date >= %s"
        params.append(str(start))
    if end:
        sql += " AND wl.weather_date <= %s"
        params.append(str(end))
    sql += " GROUP BY wl.weather_type, wl.temperature_c, wl.weather_date, wl.is_workday ORDER BY wl.weather_date"
    return run_query(sql, tuple(params) if params else None)


def get_student_nutrition(student_id=None, start=None, end=None):
    sql = """
        SELECT student_no, student_name, order_date, dish_count,
               total_calories_kcal, total_protein_g, total_fat_g, total_carbs_g, total_paid_amount
        FROM v_student_daily_nutrition
        WHERE 1=1
    """
    params = []
    if student_id:
        sql += " AND student_id = %s"
        params.append(student_id)
    if start:
        sql += " AND order_date >= %s"
        params.append(str(start))
    if end:
        sql += " AND order_date <= %s"
        params.append(str(end))
    sql += " ORDER BY order_date"
    return run_query(sql, tuple(params) if params else None)


def get_nutrition_by_major(target_date=None):
    sql = """
        SELECT s.major,
               AVG(d.calories_kcal * o.quantity) AS avg_calories,
               AVG(d.protein_g * o.quantity) AS avg_protein,
               COUNT(DISTINCT s.student_id) AS student_count
        FROM orders o
        JOIN student_info s ON o.student_id = s.student_id
        JOIN dish_info d ON o.dish_id = d.dish_id
    """
    params = None
    if target_date:
        sql += " WHERE CAST(o.order_time AS DATE) = %s"
        params = (str(target_date),)
    sql += " GROUP BY s.major ORDER BY avg_calories DESC"
    return run_query(sql, params)


def get_meal_prep_accuracy(start=None, end=None):
    sql = """
        SELECT c.canteen_name, w.window_name, p.plan_date, p.meal_period,
               p.predicted_traffic, p.suggested_servings, p.actual_sales,
               ABS(p.predicted_traffic - p.actual_sales) AS absolute_error,
               p.suggested_servings - p.actual_sales AS surplus_or_shortage
        FROM meal_prep_plan p
        JOIN canteen_info c ON p.canteen_id = c.canteen_id
        JOIN window_info w ON p.window_id = w.window_id
        WHERE 1=1
    """
    params = []
    if start:
        sql += " AND p.plan_date >= %s"
        params.append(str(start))
    if end:
        sql += " AND p.plan_date <= %s"
        params.append(str(end))
    sql += " ORDER BY p.plan_date DESC, absolute_error DESC"
    return run_query(sql, tuple(params) if params else None)


def get_window_daily_sales(window_id, start=None, end=None):
    sql = """
        SELECT CAST(o.order_time AS DATE) AS date, SUM(o.quantity) AS sales_count
        FROM orders o
        JOIN dish_info d ON o.dish_id = d.dish_id
        WHERE d.window_id = %s
    """
    params = [window_id]
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY CAST(o.order_time AS DATE) ORDER BY date"
    return run_query(sql, tuple(params))


def get_window_list():
    return run_query("""
        SELECT w.window_id, w.window_name, c.canteen_name, c.canteen_id
        FROM window_info w
        JOIN canteen_info c ON w.canteen_id = c.canteen_id
        WHERE w.is_open = 1
        ORDER BY c.canteen_id, w.window_id
    """)


def get_daily_order_count(start=None, end=None):
    sql = """
        SELECT CAST(o.order_time AS DATE) AS date, COUNT(*) AS order_count
        FROM orders o WHERE 1=1
    """
    params = []
    if start:
        sql += " AND CAST(o.order_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(o.order_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY CAST(o.order_time AS DATE) ORDER BY date"
    return run_query(sql, tuple(params) if params else None)


def get_daily_traffic(start=None, end=None):
    sql = """
        SELECT CAST(tm.monitor_time AS DATE) AS date,
               SUM(tm.enter_count) AS total_enter,
               SUM(tm.stay_count) AS total_stay,
               AVG(tm.avg_queue_seconds) AS avg_queue
        FROM traffic_monitoring tm WHERE 1=1
    """
    params = []
    if start:
        sql += " AND CAST(tm.monitor_time AS DATE) >= %s"
        params.append(str(start))
    if end:
        sql += " AND CAST(tm.monitor_time AS DATE) <= %s"
        params.append(str(end))
    sql += " GROUP BY CAST(tm.monitor_time AS DATE) ORDER BY date"
    return run_query(sql, tuple(params) if params else None)
