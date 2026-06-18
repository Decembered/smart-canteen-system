-- ============================================================
-- 步骤 8：数据分析查询示例
-- 说明：提供 7 个典型业务分析查询 + 存储过程/触发器演示
--   涵盖拥挤度监控、销量统计、天气影响、营养分析、预测误差等场景
-- ============================================================
USE SmartCanteenDB;
GO

-- 查询一：当前食堂拥挤度
-- 基于 v_current_canteen_crowding 视图，按容量使用率降序查看
SELECT *
FROM dbo.v_current_canteen_crowding
ORDER BY capacity_usage_rate DESC;
GO

-- 查询二：某天午餐高峰订单量
-- 统计指定日期 10:30~13:30 各食堂窗口的订单数和销售额
SELECT
    c.canteen_name,                                 -- 食堂名称
    w.window_name,                                  -- 窗口名称
    COUNT(*) AS order_count,                        -- 订单数量
    SUM(o.quantity) AS dish_sales,                  -- 菜品销售份数
    SUM(o.paid_amount) AS sales_amount              -- 销售总额（元）
FROM dbo.orders AS o
INNER JOIN dbo.dish_info AS d ON o.dish_id = d.dish_id
INNER JOIN dbo.window_info AS w ON d.window_id = w.window_id
INNER JOIN dbo.canteen_info AS c ON w.canteen_id = c.canteen_id
WHERE o.order_time >= '2026-06-01T10:30:00'
  AND o.order_time < '2026-06-01T13:30:00'
GROUP BY c.canteen_name, w.window_name
ORDER BY dish_sales DESC;
GO

-- 查询三：不同天气下的食堂客流变化
-- 按天气类型和食堂分组，统计平均进入人数、滞留人数和排队时长
SELECT
    wl.weather_type,                                -- 天气类型
    c.canteen_name,                                 -- 食堂名称
    AVG(CAST(tm.enter_count AS DECIMAL(10,2))) AS avg_enter_count,      -- 平均进入人数
    AVG(CAST(tm.stay_count AS DECIMAL(10,2))) AS avg_stay_count,        -- 平均滞留人数
    AVG(CAST(tm.avg_queue_seconds AS DECIMAL(10,2))) AS avg_queue_seconds -- 平均排队时长（秒）
FROM dbo.traffic_monitoring AS tm
INNER JOIN dbo.canteen_info AS c ON tm.canteen_id = c.canteen_id
INNER JOIN dbo.weather_log AS wl ON CAST(tm.monitor_time AS DATE) = wl.weather_date
GROUP BY wl.weather_type, c.canteen_name
ORDER BY wl.weather_type, avg_enter_count DESC;
GO

-- 查询四：每个窗口最受欢迎的菜品
-- 使用 RANK() 窗口函数，找出各窗口销量排名第一的菜品
WITH dish_rank AS (
    SELECT
        c.canteen_name,
        w.window_name,
        d.dish_name,
        SUM(o.quantity) AS sales_count,
        RANK() OVER (PARTITION BY w.window_id ORDER BY SUM(o.quantity) DESC) AS sales_rank
    FROM dbo.orders AS o
    INNER JOIN dbo.dish_info AS d ON o.dish_id = d.dish_id
    INNER JOIN dbo.window_info AS w ON d.window_id = w.window_id
    INNER JOIN dbo.canteen_info AS c ON w.canteen_id = c.canteen_id
    GROUP BY c.canteen_name, w.window_id, w.window_name, d.dish_name
)
SELECT canteen_name, window_name, dish_name, sales_count
FROM dish_rank
WHERE sales_rank = 1
ORDER BY canteen_name, window_name;
GO

-- 查询五：某学生一天摄入的总热量和蛋白质
-- 基于 v_student_daily_nutrition 视图，查看指定日期的营养摄入前20名
SELECT TOP (20)
    student_no,                                     -- 学号
    student_name,                                   -- 学生姓名
    order_date,                                     -- 用餐日期
    dish_count,                                     -- 用餐份数
    total_calories_kcal,                            -- 总热量（千卡）
    total_protein_g,                                -- 总蛋白质（克）
    total_paid_amount                               -- 总消费金额（元）
FROM dbo.v_student_daily_nutrition
WHERE order_date = '2026-06-01'
ORDER BY total_calories_kcal DESC;
GO

-- 查询六：预测客流与实际销量误差
-- 对比备餐计划的预测客流量和实际销量，计算绝对误差和误差百分比
SELECT
    c.canteen_name,                                 -- 食堂名称
    w.window_name,                                  -- 窗口名称
    p.plan_date,                                    -- 计划日期
    p.meal_period,                                  -- 餐段
    p.predicted_traffic,                            -- 预测客流量
    p.actual_sales,                                 -- 实际销量
    ABS(p.predicted_traffic - p.actual_sales) AS absolute_error,        -- 绝对误差
    CAST(
        CASE
            WHEN p.actual_sales = 0 THEN NULL
            ELSE ABS(p.predicted_traffic - p.actual_sales) * 100.0 / p.actual_sales
        END AS DECIMAL(10,2)
    ) AS error_rate_percent                         -- 误差百分比（%）
FROM dbo.meal_prep_plan AS p
INNER JOIN dbo.canteen_info AS c ON p.canteen_id = c.canteen_id
INNER JOIN dbo.window_info AS w ON p.window_id = w.window_id
WHERE p.plan_date BETWEEN '2026-05-25' AND '2026-06-01'
ORDER BY absolute_error DESC;
GO

-- 查询七：建议备餐份数与实际销量差距
-- 评估备餐计划是否合理：剩餐偏多 / 供给不足 / 供需匹配
SELECT
    c.canteen_name,                                 -- 食堂名称
    w.window_name,                                  -- 窗口名称
    p.plan_date,                                    -- 计划日期
    p.meal_period,                                  -- 餐段
    p.suggested_servings,                           -- 建议备餐份数
    p.actual_sales,                                 -- 实际销量
    p.suggested_servings - p.actual_sales AS leftover_or_shortage,      -- 剩余或缺口
    CASE
        WHEN p.suggested_servings - p.actual_sales > 20 THEN N'可能剩餐偏多'
        WHEN p.suggested_servings - p.actual_sales < -10 THEN N'可能供给不足'
        ELSE N'供需较匹配'
    END AS plan_evaluation                          -- 计划评估结论
FROM dbo.meal_prep_plan AS p
INNER JOIN dbo.canteen_info AS c ON p.canteen_id = c.canteen_id
INNER JOIN dbo.window_info AS w ON p.window_id = w.window_id
WHERE p.plan_date = '2026-06-01'
ORDER BY ABS(p.suggested_servings - p.actual_sales) DESC;
GO

-- 存储过程演示：重新生成 2026-06-01 思源餐厅午餐备餐计划
EXEC dbo.sp_generate_meal_prep_plan
    @plan_date = '2026-06-01',
    @canteen_id = 1,
    @meal_period = N'午餐';
GO

-- 触发器演示：插入一条订单后，查看对应备餐计划实际销量变化
-- 插入前查看窗口1在 2026-06-01 午餐的实际销量
SELECT plan_id, window_id, plan_date, meal_period, actual_sales
FROM dbo.meal_prep_plan
WHERE window_id = 1 AND plan_date = '2026-06-01' AND meal_period = N'午餐';
GO

-- 插入一条新订单（学生1、菜品1、2026-06-01 12:20）
INSERT INTO dbo.orders (student_id, dish_id, weather_id, order_time, quantity, paid_amount)
SELECT TOP (1)
    1,
    1,
    weather_id,
    '2026-06-01T12:20:00',
    1,
    price
FROM dbo.weather_log
CROSS JOIN dbo.dish_info
WHERE weather_date = '2026-06-01'
  AND dish_id = 1;
GO

-- 插入后再次查看实际销量（触发器应自动 +1）
SELECT plan_id, window_id, plan_date, meal_period, actual_sales
FROM dbo.meal_prep_plan
WHERE window_id = 1 AND plan_date = '2026-06-01' AND meal_period = N'午餐';
GO
