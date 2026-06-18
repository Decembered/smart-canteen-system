-- ============================================================
-- 步骤 7：创建性能优化索引
-- 说明：为高频查询场景创建索引，提升分析查询和视图性能
-- ============================================================
USE SmartCanteenDB;
GO

-- 7.1 订单表：按下单时间索引（用于按日期范围筛选订单）
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_orders_order_time' AND object_id = OBJECT_ID(N'dbo.orders'))
    CREATE INDEX IX_orders_order_time ON dbo.orders(order_time);
GO

-- 7.2 订单表：按菜品+时间复合索引（用于菜品销量统计，覆盖数量和金额）
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_orders_dish_time' AND object_id = OBJECT_ID(N'dbo.orders'))
    CREATE INDEX IX_orders_dish_time ON dbo.orders(dish_id, order_time) INCLUDE (quantity, paid_amount);
GO

-- 7.3 订单表：按学生+时间复合索引（用于学生消费和营养分析）
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_orders_student_time' AND object_id = OBJECT_ID(N'dbo.orders'))
    CREATE INDEX IX_orders_student_time ON dbo.orders(student_id, order_time) INCLUDE (quantity, paid_amount);
GO

-- 7.4 客流量监控表：按食堂+监控时间倒序索引（用于查询最新监控记录）
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_traffic_monitor_time' AND object_id = OBJECT_ID(N'dbo.traffic_monitoring'))
    CREATE INDEX IX_traffic_monitor_time ON dbo.traffic_monitoring(canteen_id, monitor_time DESC);
GO

-- 7.5 备餐计划表：按日期+餐段+食堂索引（用于备餐计划查询和更新）
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_plan_date_period' AND object_id = OBJECT_ID(N'dbo.meal_prep_plan'))
    CREATE INDEX IX_plan_date_period ON dbo.meal_prep_plan(plan_date, meal_period, canteen_id);
GO
