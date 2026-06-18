-- ============================================================
-- 步骤 4：创建常用视图
-- 说明：为方便业务查询和数据分析，定义以下视图：
--   1) v_current_canteen_crowding — 当前食堂拥挤度
--   2) v_student_daily_nutrition — 学生每日营养摄入统计
--   3) v_window_daily_sales — 窗口每日分餐段销量统计
-- ============================================================
USE SmartCanteenDB;
GO

-- 4.1 当前食堂拥挤度视图
-- 取每个食堂最新一条监控记录，计算容量使用率和拥挤等级
CREATE OR ALTER VIEW dbo.v_current_canteen_crowding
AS
WITH latest AS (
    SELECT
        tm.*,
        ROW_NUMBER() OVER (PARTITION BY tm.canteen_id ORDER BY tm.monitor_time DESC) AS rn
    FROM dbo.traffic_monitoring AS tm
)
SELECT
    c.canteen_id,                                   -- 食堂编号
    c.canteen_name,                                 -- 食堂名称
    c.area,                                         -- 所在区域
    c.max_capacity,                                 -- 最大容纳人数
    latest.monitor_time,                            -- 最新监控时间
    latest.enter_count,                             -- 进入人数
    latest.leave_count,                             -- 离开人数
    latest.stay_count,                              -- 当前滞留人数
    latest.avg_queue_seconds,                       -- 平均排队时长（秒）
    CAST(latest.stay_count * 1.0 / c.max_capacity AS DECIMAL(8,4)) AS capacity_usage_rate, -- 容量使用率
    CASE
        WHEN latest.stay_count >= c.max_capacity * 0.90 OR latest.avg_queue_seconds >= 420 THEN N'拥挤'
        WHEN latest.stay_count >= c.max_capacity * 0.65 OR latest.avg_queue_seconds >= 240 THEN N'较忙'
        ELSE N'正常'
    END AS crowding_level                           -- 拥挤等级（拥挤/较忙/正常）
FROM latest
INNER JOIN dbo.canteen_info AS c ON latest.canteen_id = c.canteen_id
WHERE latest.rn = 1;
GO

-- 4.2 学生每日营养摄入视图
-- 统计每位学生每天的用餐份数、总热量、总蛋白质、脂肪、碳水、总消费金额
CREATE OR ALTER VIEW dbo.v_student_daily_nutrition
AS
SELECT
    s.student_id,                                   -- 学生编号
    s.student_no,                                   -- 学号
    s.student_name,                                 -- 学生姓名
    CAST(o.order_time AS DATE) AS order_date,       -- 用餐日期
    SUM(o.quantity) AS dish_count,                  -- 用餐份数
    SUM(d.calories_kcal * o.quantity) AS total_calories_kcal,   -- 总热量（千卡）
    CAST(SUM(d.protein_g * o.quantity) AS DECIMAL(10,2)) AS total_protein_g, -- 总蛋白质（克）
    CAST(SUM(d.fat_g * o.quantity) AS DECIMAL(10,2)) AS total_fat_g,         -- 总脂肪（克）
    CAST(SUM(d.carbs_g * o.quantity) AS DECIMAL(10,2)) AS total_carbs_g,     -- 总碳水化合物（克）
    SUM(o.paid_amount) AS total_paid_amount         -- 总消费金额（元）
FROM dbo.orders AS o
INNER JOIN dbo.student_info AS s ON o.student_id = s.student_id
INNER JOIN dbo.dish_info AS d ON o.dish_id = d.dish_id
GROUP BY s.student_id, s.student_no, s.student_name, CAST(o.order_time AS DATE);
GO

-- 4.3 窗口每日分餐段销量视图
-- 按窗口、日期、餐段汇总销售份数和销售额
CREATE OR ALTER VIEW dbo.v_window_daily_sales
AS
SELECT
    w.window_id,                                    -- 窗口编号
    w.window_name,                                  -- 窗口名称
    c.canteen_id,                                   -- 食堂编号
    c.canteen_name,                                 -- 食堂名称
    CAST(o.order_time AS DATE) AS order_date,       -- 订单日期
    CASE
        WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
        WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
        ELSE N'晚餐'
    END AS meal_period,                             -- 餐段（早餐/午餐/晚餐）
    SUM(o.quantity) AS sales_count,                 -- 销售份数
    SUM(o.paid_amount) AS sales_amount              -- 销售金额（元）
FROM dbo.orders AS o
INNER JOIN dbo.dish_info AS d ON o.dish_id = d.dish_id
INNER JOIN dbo.window_info AS w ON d.window_id = w.window_id
INNER JOIN dbo.canteen_info AS c ON w.canteen_id = c.canteen_id
GROUP BY
    w.window_id,
    w.window_name,
    c.canteen_id,
    c.canteen_name,
    CAST(o.order_time AS DATE),
    CASE
        WHEN CAST(o.order_time AS TIME) < '10:30' THEN N'早餐'
        WHEN CAST(o.order_time AS TIME) < '14:00' THEN N'午餐'
        ELSE N'晚餐'
    END;
GO
