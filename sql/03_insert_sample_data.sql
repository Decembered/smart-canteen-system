-- ============================================================
-- 步骤 3：插入示例数据
-- 说明：向各表插入模拟数据，用于演示智慧食堂系统的功能和分析
--   包括食堂、窗口、菜品、学生、课程、天气、客流监控、订单、备餐计划等
-- ============================================================
USE SmartCanteenDB;
GO

-- 3.1 插入食堂基本信息（厦门大学翔安校区3个代表性餐厅）
-- 坐标为基于公开校区地图/建筑相对位置整理的近似点，用于课程模拟中的空间关系分析。
INSERT INTO dbo.canteen_info (canteen_name, area, max_capacity, nearest_teaching_building, latitude, longitude)
VALUES
(N'思源餐厅', N'翔安校区中北部生活区', 620, N'体育馆', 24.620900, 118.317700),
(N'丰庭餐厅', N'翔安校区二期学生公寓区', 540, N'医学院大楼', 24.617300, 118.319600),
(N'竞丰餐厅', N'翔安校区一期学生公寓区', 580, N'学武楼', 24.615800, 118.315900);
GO

-- 3.2 插入窗口信息（每个食堂4个窗口）
INSERT INTO dbo.window_info (canteen_id, window_name, cuisine_type, floor_no, is_open)
VALUES
(1, N'思源闽南风味窗口', N'闽南风味', 1, 1),
(1, N'思源砂锅粉面窗口', N'砂锅粉面', 1, 1),
(1, N'思源轻食简餐窗口', N'轻食简餐', 2, 1),
(1, N'思源家常盖饭窗口', N'家常盖饭', 2, 1),
(2, N'丰庭家常菜窗口', N'家常菜', 1, 1),
(2, N'丰庭面食水饺窗口', N'面食水饺', 1, 1),
(2, N'丰庭卤味烧腊窗口', N'卤味烧腊', 2, 1),
(2, N'丰庭特色套餐窗口', N'特色套餐', 2, 1),
(3, N'竞丰快餐窗口', N'快餐', 1, 1),
(3, N'竞丰早餐窗口', N'早餐', 1, 1),
(3, N'竞丰砂锅窗口', N'砂锅', 2, 1),
(3, N'竞丰素食轻食窗口', N'素食轻食', 2, 1);
GO

-- 3.3 插入菜品信息（各窗口对应菜品）
INSERT INTO dbo.dish_info (dish_name, window_id, price, calories_kcal, protein_g, is_available)
VALUES
(N'厦门沙茶面', 1, 14.00, 620, 24.00, 1),
(N'海蛎煎套餐', 1, 16.00, 680, 26.00, 1),
(N'闽南卤肉饭', 1, 15.00, 720, 28.00, 1),
(N'花生汤配油条', 2, 9.00, 520, 13.00, 1),
(N'沙茶牛肉粉', 2, 16.00, 690, 30.00, 1),
(N'海鲜面线糊', 2, 13.00, 560, 20.00, 1),
(N'鸡胸肉轻食碗', 3, 18.00, 430, 35.00, 1),
(N'牛油果蔬菜沙拉', 3, 19.00, 460, 12.00, 1),
(N'酸奶水果杯', 3, 10.00, 260, 8.50, 1),
(N'姜母鸭饭', 4, 19.00, 810, 34.00, 1),
(N'同安封肉饭', 4, 18.00, 790, 32.00, 1),
(N'番茄炒蛋饭', 4, 12.00, 610, 18.20, 1),
(N'土笋冻配拌面', 5, 15.00, 580, 22.00, 1),
(N'香菇滑鸡饭', 5, 15.00, 690, 30.00, 1),
(N'酱爆鱿鱼饭', 5, 18.00, 740, 33.00, 1),
(N'韭菜猪肉水饺', 6, 12.00, 590, 21.00, 1),
(N'拌面扁食套餐', 6, 13.00, 640, 22.00, 1),
(N'牛肉汤面', 6, 15.00, 660, 28.00, 1),
(N'卤鸭腿饭', 7, 17.00, 760, 33.00, 1),
(N'烧肉拼卤蛋饭', 7, 18.00, 800, 35.00, 1),
(N'卤豆干素拼饭', 7, 12.00, 520, 18.00, 1),
(N'黑椒鸡排饭', 8, 16.00, 730, 30.00, 1),
(N'咖喱鱼丸饭', 8, 15.00, 700, 25.00, 1),
(N'南洋叻沙面', 8, 17.00, 720, 27.00, 1),
(N'红烧鸡腿饭', 9, 16.00, 760, 34.50, 1),
(N'宫保鸡丁饭', 9, 15.00, 700, 28.00, 1),
(N'冬瓜排骨汤饭', 9, 16.00, 620, 25.00, 1),
(N'豆浆油条套餐', 10, 8.00, 520, 14.00, 1),
(N'小笼包套餐', 10, 10.00, 600, 20.00, 1),
(N'煎蛋海蛎粥', 10, 11.00, 540, 22.00, 1),
(N'番茄牛腩砂锅', 11, 19.00, 760, 34.00, 1),
(N'菌菇鸡汤砂锅', 11, 17.00, 670, 29.00, 1),
(N'海带豆腐砂锅', 11, 13.00, 520, 18.00, 1),
(N'素三鲜饭', 12, 12.00, 540, 16.00, 1),
(N'香菇青菜饭', 12, 11.00, 500, 14.00, 1),
(N'豆腐蔬菜套餐', 12, 13.00, 560, 22.00, 1);
GO

-- 3.4 批量生成学生数据（80名学生）
DECLARE @i INT = 1;
WHILE @i <= 80
BEGIN
    INSERT INTO dbo.student_info (student_no, student_name, gender, major, grade_year)
    VALUES (
        CONCAT('2024', RIGHT(CONCAT('000', @i), 3)),
        CONCAT(N'学生', RIGHT(CONCAT('00', @i), 2)),
        CASE WHEN @i % 2 = 0 THEN 'F' ELSE 'M' END,
        CASE @i % 5
            WHEN 0 THEN N'计算机科学与技术'
            WHEN 1 THEN N'软件工程'
            WHEN 2 THEN N'数据科学与大数据技术'
            WHEN 3 THEN N'人工智能'
            ELSE N'信息管理与信息系统'
        END,
        2021 + (@i % 4)
    );
    SET @i += 1;
END;
GO

-- 3.5 插入课程安排数据
INSERT INTO dbo.course_schedule (course_name, classroom, teaching_building, start_time, end_time, student_count, weekday)
VALUES
(N'数据库系统', N'学武楼A101', N'学武楼', '08:00', '09:40', 95, 1),
(N'操作系统', N'学武楼A203', N'学武楼', '10:10', '11:50', 110, 1),
(N'高等数学', N'航空航天学院大楼C201', N'航空航天学院大楼', '10:10', '11:50', 130, 1),
(N'大学英语', N'生命科学学院E102', N'生命科学学院大楼', '14:00', '15:40', 88, 1),
(N'数据结构', N'学武楼A305', N'学武楼', '08:00', '09:40', 100, 2),
(N'医学统计学', N'医学院大楼C305', N'医学院大楼', '10:10', '11:50', 92, 2),
(N'生物信息学导论', N'生命科学学院E205', N'生命科学学院大楼', '10:10', '11:50', 120, 2),
(N'软件工程', N'学武楼A402', N'学武楼', '16:10', '17:50', 76, 2),
(N'线性代数', N'航空航天学院大楼C101', N'航空航天学院大楼', '08:00', '09:40', 105, 3),
(N'编译原理', N'学武楼A206', N'学武楼', '10:10', '11:50', 85, 3),
(N'分子生物学', N'生命科学学院E301', N'生命科学学院大楼', '10:10', '11:50', 115, 3),
(N'体育', N'体育馆主馆', N'体育馆', '16:10', '17:50', 140, 3),
(N'概率论', N'航空航天学院大楼C204', N'航空航天学院大楼', '08:00', '09:40', 118, 4),
(N'Web开发技术', N'学武楼A501', N'学武楼', '10:10', '11:50', 90, 4),
(N'医学影像基础', N'医学院大楼E404', N'医学院大楼', '14:00', '15:40', 72, 4),
(N'信息系统分析', N'航空航天学院大楼C408', N'航空航天学院大楼', '16:10', '17:50', 83, 4),
(N'云计算基础', N'学武楼A301', N'学武楼', '08:00', '09:40', 96, 5),
(N'航空工程导论', N'航空航天学院大楼C502', N'航空航天学院大楼', '10:10', '11:50', 101, 5),
(N'生命科学实验', N'生命科学学院E103', N'生命科学学院大楼', '10:10', '11:50', 126, 5),
(N'项目实践', N'学武楼A601', N'学武楼', '14:00', '17:50', 60, 5);
GO

-- 3.6 插入天气记录（基于 Open-Meteo 厦门翔安附近历史天气数据映射）
-- 天气类型映射：晴、多云、阴、小雨、大雨（WMO 天气代码转换）
INSERT INTO dbo.weather_log (weather_date, weather_type, temperature_c, is_workday)
VALUES
('2026-05-03', N'小雨', 24.50, 0),
('2026-05-04', N'小雨', 20.60, 1),
('2026-05-05', N'小雨', 20.40, 1),
('2026-05-06', N'阴', 21.80, 1),
('2026-05-07', N'阴', 23.10, 1),
('2026-05-08', N'小雨', 22.00, 1),
('2026-05-09', N'小雨', 19.50, 0),
('2026-05-10', N'阴', 21.20, 0),
('2026-05-11', N'阴', 22.70, 1),
('2026-05-12', N'大雨', 23.70, 1),
('2026-05-13', N'小雨', 23.40, 1),
('2026-05-14', N'大雨', 21.90, 1),
('2026-05-15', N'大雨', 23.00, 1),
('2026-05-16', N'小雨', 24.20, 0),
('2026-05-17', N'阴', 24.60, 0),
('2026-05-18', N'阴', 24.80, 1),
('2026-05-19', N'阴', 24.80, 1),
('2026-05-20', N'小雨', 26.10, 1),
('2026-05-21', N'大雨', 25.70, 1),
('2026-05-22', N'小雨', 26.30, 1),
('2026-05-23', N'小雨', 27.70, 0),
('2026-05-24', N'小雨', 27.90, 0),
('2026-05-25', N'小雨', 28.20, 1),
('2026-05-26', N'阴', 28.50, 1),
('2026-05-27', N'小雨', 29.80, 1),
('2026-05-28', N'小雨', 29.80, 1),
('2026-05-29', N'小雨', 27.50, 1),
('2026-05-30', N'小雨', 26.10, 0),
('2026-05-31', N'阴', 25.90, 0),
('2026-06-01', N'晴', 26.60, 1);
GO

-- 3.7 生成客流量监控数据（2026-05-03 至 2026-06-01，每天4个时段、3个食堂）
-- 根据天气类型调整客流系数：大雨 1.25、小雨 1.15、阴 1.05、其他 1.00
DECLARE @traffic_day DATE = '2026-05-03';
WHILE @traffic_day < '2026-06-02'
BEGIN
    DECLARE @traffic_factor DECIMAL(6,2) = (
        SELECT CASE
            WHEN weather_type = N'大雨' THEN 1.25
            WHEN weather_type = N'小雨' THEN 1.15
            WHEN weather_type = N'阴' THEN 1.05
            ELSE 1.00
        END
        FROM dbo.weather_log
        WHERE weather_date = @traffic_day
    );
    DECLARE @canteen_id INT = 1;
    WHILE @canteen_id <= 3
    BEGIN
        INSERT INTO dbo.traffic_monitoring (canteen_id, monitor_time, enter_count, leave_count, stay_count, avg_queue_seconds)
        VALUES
        -- 早餐时段 08:00
        (@canteen_id, DATEADD(HOUR, 8, CAST(@traffic_day AS DATETIME2(0))), CAST((45 + @canteen_id * 8) * @traffic_factor AS INT), 20, CAST((35 + @canteen_id * 5) * @traffic_factor AS INT), CAST(60 * @traffic_factor AS INT)),
        -- 午餐高峰前 11:30
        (@canteen_id, DATEADD(MINUTE, 30, DATEADD(HOUR, 11, CAST(@traffic_day AS DATETIME2(0)))), CAST((150 + @canteen_id * 24) * @traffic_factor AS INT), 55, CAST((120 + @canteen_id * 30) * @traffic_factor AS INT), CAST((180 + @canteen_id * 35) * @traffic_factor AS INT)),
        -- 午餐高峰 12:00
        (@canteen_id, DATEADD(HOUR, 12, CAST(@traffic_day AS DATETIME2(0))), CAST((210 + @canteen_id * 30) * @traffic_factor AS INT), 95, CAST((180 + @canteen_id * 35) * @traffic_factor AS INT), CAST((260 + @canteen_id * 40) * @traffic_factor AS INT)),
        -- 晚餐时段 17:30
        (@canteen_id, DATEADD(MINUTE, 30, DATEADD(HOUR, 17, CAST(@traffic_day AS DATETIME2(0)))), CAST((120 + @canteen_id * 20) * @traffic_factor AS INT), 70, CAST((105 + @canteen_id * 25) * @traffic_factor AS INT), CAST((150 + @canteen_id * 25) * @traffic_factor AS INT));
        SET @canteen_id += 1;
    END;
    SET @traffic_day = DATEADD(DAY, 1, @traffic_day);
END;
GO

-- 3.8 生成订单数据（720条订单，覆盖 2026-05-03 至 2026-06-01）
-- 订单按天分配，每天24单，分早餐(5单)、午餐(13单)、晚餐(6单)
DECLARE @order_no INT = 1;
WHILE @order_no <= 720
BEGIN
    DECLARE @day_index INT = (@order_no - 1) / 24;
    DECLARE @slot_index INT = (@order_no - 1) % 24;
    DECLARE @order_date DATE = DATEADD(DAY, @day_index, '2026-05-03');
    -- 根据 slot_index 确定订单时段（早餐/午餐/晚餐）
    DECLARE @hour INT =
        CASE
            WHEN @slot_index BETWEEN 0 AND 4 THEN 8
            WHEN @slot_index BETWEEN 5 AND 17 THEN 12
            ELSE 18
        END;
    DECLARE @minute INT = (@order_no * 7 + @slot_index * 3) % 50;
    -- 根据时段选择菜品
    DECLARE @dish_id INT =
        CASE
            WHEN @hour = 8 THEN 28 + ((@order_no + @slot_index) % 3)
            WHEN @hour = 12 AND @slot_index % 5 = 0 THEN 1
            WHEN @hour = 12 AND @slot_index % 5 = 1 THEN 10
            WHEN @hour = 12 AND @slot_index % 5 = 2 THEN 13
            WHEN @hour = 12 AND @slot_index % 5 = 3 THEN 25
            WHEN @hour = 12 THEN 31
            WHEN @slot_index % 4 = 0 THEN 4
            WHEN @slot_index % 4 = 1 THEN 16
            WHEN @slot_index % 4 = 2 THEN 22
            ELSE 34
        END;
    DECLARE @student_id INT = ((@order_no * 17) % 80) + 1;
    DECLARE @price DECIMAL(8,2) = (SELECT price FROM dbo.dish_info WHERE dish_id = @dish_id);
    DECLARE @weather_id INT = (SELECT weather_id FROM dbo.weather_log WHERE weather_date = @order_date);

    INSERT INTO dbo.orders (student_id, dish_id, weather_id, order_time, quantity, paid_amount)
    VALUES (
        @student_id,
        @dish_id,
        @weather_id,
        DATEADD(MINUTE, @minute, DATEADD(HOUR, @hour, CAST(@order_date AS DATETIME2(0)))),
        1,
        @price
    );

    SET @order_no += 1;
END;
GO

-- 3.9 初始化备餐计划（每个窗口每天午餐）
-- 预测客流量基于窗口ID和天气调整，雨雪天额外增加18人预测和22份备餐
INSERT INTO dbo.meal_prep_plan (canteen_id, window_id, plan_date, meal_period, predicted_traffic, suggested_servings, actual_sales)
SELECT
    w.canteen_id,
    w.window_id,
    wl.weather_date,
    N'午餐',
    80 + (w.window_id * 7) + CASE WHEN wl.weather_type IN (N'小雨', N'大雨', N'雪') THEN 18 ELSE 0 END,
    95 + (w.window_id * 8) + CASE WHEN wl.weather_type IN (N'小雨', N'大雨', N'雪') THEN 22 ELSE 0 END,
    0
FROM dbo.window_info AS w
CROSS JOIN dbo.weather_log AS wl
WHERE wl.weather_date BETWEEN '2026-05-03' AND '2026-06-01';
GO

-- 3.10 更新备餐计划的实际销量（根据午餐时段的真实订单汇总）
UPDATE p
SET actual_sales = s.sales_count
FROM dbo.meal_prep_plan AS p
INNER JOIN (
    SELECT
        w.window_id,
        CAST(o.order_time AS DATE) AS order_date,
        N'午餐' AS meal_period,
        SUM(o.quantity) AS sales_count
    FROM dbo.orders AS o
    INNER JOIN dbo.dish_info AS d ON o.dish_id = d.dish_id
    INNER JOIN dbo.window_info AS w ON d.window_id = w.window_id
    WHERE CAST(o.order_time AS TIME) BETWEEN '10:30' AND '13:30'
    GROUP BY w.window_id, CAST(o.order_time AS DATE)
) AS s
    ON p.window_id = s.window_id
   AND p.plan_date = s.order_date
   AND p.meal_period = s.meal_period;
GO
