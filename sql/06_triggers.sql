-- ============================================================
-- 步骤 6：创建触发器
-- 说明：定义订单插入触发器，自动更新备餐计划的实际销量
--   当有新订单插入时，根据订单时间判断所属餐段，累加到对应备餐计划
-- ============================================================
USE SmartCanteenDB;
GO

CREATE OR ALTER TRIGGER dbo.trg_orders_update_meal_prep_actual_sales
ON dbo.orders
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    -- 汇总新插入订单按窗口、日期、餐段的销量增量
    ;WITH inserted_sales AS (
        SELECT
            w.window_id,                                -- 窗口编号
            CAST(i.order_time AS DATE) AS plan_date,    -- 订单日期
            CASE
                WHEN CAST(i.order_time AS TIME) < '10:30' THEN N'早餐'
                WHEN CAST(i.order_time AS TIME) < '14:00' THEN N'午餐'
                ELSE N'晚餐'
            END AS meal_period,                         -- 所属餐段
            SUM(i.quantity) AS added_quantity           -- 新增销量
        FROM inserted AS i
        INNER JOIN dbo.dish_info AS d ON i.dish_id = d.dish_id
        INNER JOIN dbo.window_info AS w ON d.window_id = w.window_id
        GROUP BY
            w.window_id,
            CAST(i.order_time AS DATE),
            CASE
                WHEN CAST(i.order_time AS TIME) < '10:30' THEN N'早餐'
                WHEN CAST(i.order_time AS TIME) < '14:00' THEN N'午餐'
                ELSE N'晚餐'
            END
    )
    -- 将新增销量累加到对应备餐计划的 actual_sales 字段
    UPDATE p
    SET actual_sales = p.actual_sales + s.added_quantity
    FROM dbo.meal_prep_plan AS p
    INNER JOIN inserted_sales AS s
        ON p.window_id = s.window_id
       AND p.plan_date = s.plan_date
       AND p.meal_period = s.meal_period;
END;
GO
