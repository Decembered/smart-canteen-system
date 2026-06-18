-- ============================================================
-- 步骤 2：创建数据表结构
-- 说明：先清理已存在的旧表（按依赖顺序反向删除），再依次创建
--   食堂信息表、窗口信息表、菜品信息表、学生信息表、课程安排表、
--   天气记录表、客流量监控表、备餐计划表、订单表
-- ============================================================
USE SmartCanteenDB;
GO

-- 清理旧表（先删子表，再删父表，避免外键冲突）
IF OBJECT_ID(N'dbo.orders', N'U') IS NOT NULL DROP TABLE dbo.orders;
IF OBJECT_ID(N'dbo.meal_prep_plan', N'U') IS NOT NULL DROP TABLE dbo.meal_prep_plan;
IF OBJECT_ID(N'dbo.traffic_monitoring', N'U') IS NOT NULL DROP TABLE dbo.traffic_monitoring;
IF OBJECT_ID(N'dbo.weather_log', N'U') IS NOT NULL DROP TABLE dbo.weather_log;
IF OBJECT_ID(N'dbo.course_schedule', N'U') IS NOT NULL DROP TABLE dbo.course_schedule;
IF OBJECT_ID(N'dbo.dish_info', N'U') IS NOT NULL DROP TABLE dbo.dish_info;
IF OBJECT_ID(N'dbo.window_info', N'U') IS NOT NULL DROP TABLE dbo.window_info;
IF OBJECT_ID(N'dbo.student_info', N'U') IS NOT NULL DROP TABLE dbo.student_info;
IF OBJECT_ID(N'dbo.canteen_info', N'U') IS NOT NULL DROP TABLE dbo.canteen_info;
GO

-- 食堂基本信息表：存储各食堂的名称、区域、最大容纳人数等信息
CREATE TABLE dbo.canteen_info (
    canteen_id INT IDENTITY(1,1) NOT NULL,          -- 食堂唯一编号（自增主键）
    canteen_name NVARCHAR(50) NOT NULL,             -- 食堂名称
    area NVARCHAR(50) NOT NULL,                     -- 所在区域（厦门大学翔安校区生活区）
    max_capacity INT NOT NULL,                      -- 最大容纳人数
    nearest_teaching_building NVARCHAR(50) NOT NULL,-- 最近的教学楼
    latitude DECIMAL(10,6) NOT NULL,                -- 校区内近似纬度（用于空间关系模拟）
    longitude DECIMAL(10,6) NOT NULL,               -- 校区内近似经度（用于空间关系模拟）
    CONSTRAINT PK_canteen_info PRIMARY KEY (canteen_id),
    CONSTRAINT UQ_canteen_info_name UNIQUE (canteen_name),
    CONSTRAINT CK_canteen_capacity CHECK (max_capacity > 0),
    CONSTRAINT CK_canteen_latitude CHECK (latitude BETWEEN -90 AND 90),
    CONSTRAINT CK_canteen_longitude CHECK (longitude BETWEEN -180 AND 180)
);
GO

-- 窗口信息表：存储各食堂下窗口的基本信息
CREATE TABLE dbo.window_info (
    window_id INT IDENTITY(1,1) NOT NULL,           -- 窗口唯一编号（自增主键）
    canteen_id INT NOT NULL,                        -- 所属食堂编号（外键关联 canteen_info）
    window_name NVARCHAR(50) NOT NULL,              -- 窗口名称
    cuisine_type NVARCHAR(30) NOT NULL,             -- 菜系类型（如快餐、面食、川湘菜等）
    floor_no INT NOT NULL DEFAULT 1,                -- 所在楼层（默认1层，限制1~5层）
    is_open BIT NOT NULL DEFAULT 1,                 -- 是否营业（1=营业，0=停业）
    CONSTRAINT PK_window_info PRIMARY KEY (window_id),
    CONSTRAINT FK_window_canteen FOREIGN KEY (canteen_id) REFERENCES dbo.canteen_info(canteen_id),
    CONSTRAINT CK_window_floor CHECK (floor_no BETWEEN 1 AND 5),
    CONSTRAINT UQ_window_name UNIQUE (canteen_id, window_name)
);
GO

-- 菜品信息表：存储各窗口提供的菜品详情，包括价格、热量、蛋白质等营养信息
CREATE TABLE dbo.dish_info (
    dish_id INT IDENTITY(1,1) NOT NULL,             -- 菜品唯一编号（自增主键）
    dish_name NVARCHAR(80) NOT NULL,                -- 菜品名称
    window_id INT NOT NULL,                         -- 所属窗口编号（外键关联 window_info）
    price DECIMAL(8,2) NOT NULL,                    -- 单价（元）
    calories_kcal INT NOT NULL,                     -- 热量（千卡）
    protein_g DECIMAL(6,2) NOT NULL,                -- 蛋白质含量（克）
    fat_g DECIMAL(6,1) NULL,                        -- 脂肪含量（克）
    carbs_g DECIMAL(6,1) NULL,                      -- 碳水化合物含量（克）
    is_available BIT NOT NULL DEFAULT 1,            -- 是否在售（1=在售，0=下架）
    CONSTRAINT PK_dish_info PRIMARY KEY (dish_id),
    CONSTRAINT FK_dish_window FOREIGN KEY (window_id) REFERENCES dbo.window_info(window_id),
    CONSTRAINT CK_dish_price CHECK (price > 0),
    CONSTRAINT CK_dish_calories CHECK (calories_kcal >= 0),
    CONSTRAINT CK_dish_protein CHECK (protein_g >= 0),
    CONSTRAINT UQ_dish_window_name UNIQUE (window_id, dish_name)
);
GO

-- 学生信息表：存储学生基本资料
CREATE TABLE dbo.student_info (
    student_id INT IDENTITY(1,1) NOT NULL,          -- 学生唯一编号（自增主键）
    student_no VARCHAR(20) NOT NULL,                -- 学号
    student_name NVARCHAR(40) NOT NULL,             -- 学生姓名
    gender CHAR(1) NOT NULL,                        -- 性别（M=男，F=女）
    major NVARCHAR(60) NOT NULL,                    -- 专业名称
    grade_year INT NOT NULL,                        -- 入学年份（限制2020~2030）
    CONSTRAINT PK_student_info PRIMARY KEY (student_id),
    CONSTRAINT UQ_student_no UNIQUE (student_no),
    CONSTRAINT CK_student_gender CHECK (gender IN ('M', 'F')),
    CONSTRAINT CK_student_grade CHECK (grade_year BETWEEN 2020 AND 2030)
);
GO

-- 课程安排表：存储课程的时间、教室、人数等信息，用于分析下课时间与食堂客流的关系
CREATE TABLE dbo.course_schedule (
    course_id INT IDENTITY(1,1) NOT NULL,           -- 课程唯一编号（自增主键）
    course_name NVARCHAR(80) NOT NULL,              -- 课程名称
    classroom NVARCHAR(50) NOT NULL,                -- 教室编号
    teaching_building NVARCHAR(50) NOT NULL,        -- 教学楼名称
    start_time TIME(0) NOT NULL,                    -- 上课开始时间
    end_time TIME(0) NOT NULL,                      -- 下课结束时间
    student_count INT NOT NULL,                     -- 上课学生人数
    weekday TINYINT NOT NULL,                       -- 星期几（1=周一 ~ 7=周日）
    CONSTRAINT PK_course_schedule PRIMARY KEY (course_id),
    CONSTRAINT CK_course_time CHECK (start_time < end_time),
    CONSTRAINT CK_course_student_count CHECK (student_count > 0),
    CONSTRAINT CK_course_weekday CHECK (weekday BETWEEN 1 AND 7)
);
GO

-- 天气记录表：存储每日天气情况，用于分析天气对食堂客流的影响
CREATE TABLE dbo.weather_log (
    weather_id INT IDENTITY(1,1) NOT NULL,          -- 天气记录唯一编号（自增主键）
    weather_date DATE NOT NULL,                     -- 日期
    weather_type NVARCHAR(20) NOT NULL,             -- 天气类型（晴/多云/阴/小雨/大雨/雪）
    temperature_c DECIMAL(5,2) NOT NULL,            -- 当日平均气温（摄氏度）
    is_workday BIT NOT NULL,                        -- 是否为工作日（1=工作日，0=休息日）
    CONSTRAINT PK_weather_log PRIMARY KEY (weather_id),
    CONSTRAINT UQ_weather_date UNIQUE (weather_date),
    CONSTRAINT CK_weather_type CHECK (weather_type IN (N'晴', N'多云', N'阴', N'小雨', N'大雨', N'雪')),
    CONSTRAINT CK_weather_temperature CHECK (temperature_c BETWEEN -30 AND 50)
);
GO

-- 客流量监控表：存储各食堂实时或定时采集的进出人数、排队时间等数据
CREATE TABLE dbo.traffic_monitoring (
    traffic_id BIGINT IDENTITY(1,1) NOT NULL,       -- 监控记录唯一编号（自增大整型主键）
    canteen_id INT NOT NULL,                        -- 食堂编号（外键关联 canteen_info）
    monitor_time DATETIME2(0) NOT NULL,             -- 监控时间点
    enter_count INT NOT NULL DEFAULT 0,             -- 进入人数
    leave_count INT NOT NULL DEFAULT 0,             -- 离开人数
    stay_count INT NOT NULL DEFAULT 0,              -- 当前滞留人数
    avg_queue_seconds INT NOT NULL DEFAULT 0,       -- 平均排队时长（秒）
    CONSTRAINT PK_traffic_monitoring PRIMARY KEY (traffic_id),
    CONSTRAINT FK_traffic_canteen FOREIGN KEY (canteen_id) REFERENCES dbo.canteen_info(canteen_id),
    CONSTRAINT CK_traffic_counts CHECK (enter_count >= 0 AND leave_count >= 0 AND stay_count >= 0),
    CONSTRAINT CK_traffic_queue CHECK (avg_queue_seconds >= 0)
);
GO

-- 备餐计划表：存储各窗口每日各餐段的预测客流、建议备餐份数及实际销量
CREATE TABLE dbo.meal_prep_plan (
    plan_id INT IDENTITY(1,1) NOT NULL,             -- 计划唯一编号（自增主键）
    canteen_id INT NOT NULL,                        -- 食堂编号（外键关联 canteen_info）
    window_id INT NOT NULL,                         -- 窗口编号（外键关联 window_info）
    plan_date DATE NOT NULL,                        -- 计划日期
    meal_period NVARCHAR(20) NOT NULL,              -- 餐段（早餐/午餐/晚餐）
    predicted_traffic INT NOT NULL,                 -- 预测客流量
    suggested_servings INT NOT NULL,                -- 建议备餐份数
    actual_sales INT NOT NULL DEFAULT 0,            -- 实际销量（由订单触发器自动更新）
    generated_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(), -- 计划生成时间
    CONSTRAINT PK_meal_prep_plan PRIMARY KEY (plan_id),
    CONSTRAINT FK_plan_canteen FOREIGN KEY (canteen_id) REFERENCES dbo.canteen_info(canteen_id),
    CONSTRAINT FK_plan_window FOREIGN KEY (window_id) REFERENCES dbo.window_info(window_id),
    CONSTRAINT UQ_plan_window_period UNIQUE (window_id, plan_date, meal_period),
    CONSTRAINT CK_plan_period CHECK (meal_period IN (N'早餐', N'午餐', N'晚餐')),
    CONSTRAINT CK_plan_numbers CHECK (predicted_traffic >= 0 AND suggested_servings >= 0 AND actual_sales >= 0)
);
GO

-- 订单表：存储学生下单记录，关联菜品、天气等信息
CREATE TABLE dbo.orders (
    order_id BIGINT IDENTITY(1,1) NOT NULL,         -- 订单唯一编号（自增大整型主键）
    student_id INT NOT NULL,                        -- 下单学生编号（外键关联 student_info）
    dish_id INT NOT NULL,                           -- 所购菜品编号（外键关联 dish_info）
    weather_id INT NULL,                            -- 当日天气编号（外键关联 weather_log，可为空）
    order_time DATETIME2(0) NOT NULL,               -- 下单时间
    quantity INT NOT NULL DEFAULT 1,                -- 购买数量
    paid_amount DECIMAL(10,2) NOT NULL,             -- 实付金额（元）
    CONSTRAINT PK_orders PRIMARY KEY (order_id),
    CONSTRAINT FK_orders_student FOREIGN KEY (student_id) REFERENCES dbo.student_info(student_id),
    CONSTRAINT FK_orders_dish FOREIGN KEY (dish_id) REFERENCES dbo.dish_info(dish_id),
    CONSTRAINT FK_orders_weather FOREIGN KEY (weather_id) REFERENCES dbo.weather_log(weather_id),
    CONSTRAINT CK_orders_quantity CHECK (quantity > 0),
    CONSTRAINT CK_orders_amount CHECK (paid_amount >= 0)
);
GO
