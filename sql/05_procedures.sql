-- ============================================================
-- 步骤 5：创建存储过程
-- 说明：定义备餐计划生成存储过程 sp_generate_meal_prep_plan
--   根据目标日期、食堂、餐段，结合天气因素和历史销量，智能生成/更新备餐计划
-- ============================================================
USE SmartCanteenDB;
GO

CREATE OR ALTER PROCEDURE dbo.sp_generate_meal_prep_plan
    @plan_date DATE,        -- 计划日期
    @canteen_id INT,        -- 目标食堂编号
    @meal_period NVARCHAR(20) -- 餐段（早餐/午餐/晚餐）
AS
BEGIN
    SET NOCOUNT ON;

    -- 校验餐段参数合法性
    IF @meal_period NOT IN (N'早餐', N'午餐', N'晚餐')
    BEGIN
        THROW 50001, N'计划时段只能是：早餐、午餐、晚餐。', 1;
    END;

    -- 计算目标日期对应的星期几（1=周一 ~ 7=周日）
    DECLARE @weekday TINYINT = CAST((DATEDIFF(DAY, '19000101', @plan_date) % 7) + 1 AS TINYINT);

    -- 获取目标日期的天气类型，若无记录则默认晴天
    DECLARE @weather_type NVARCHAR(20) = COALESCE(
        (SELECT weather_type FROM dbo.weather_log WHERE weather_date = @plan_date),
        N'晴'
    );

    -- 根据天气类型计算客流调整系数
    DECLARE @weather_factor DECIMAL(6,2) =
        CASE
            WHEN @weather_type IN (N'大雨', N'雪') THEN 1.20
            WHEN @weather_type = N'小雨' THEN 1.12
            WHEN @weather_type = N'阴' THEN 1.05
            ELSE 1.00
        END;

    -- 统计目标日期、目标餐段下课的课程总人数（作为客流基数）
    -- 早餐：07:30~09:50 下课；午餐：10:30~12:20 下课；晚餐：16:00~18:20 下课
    DECLARE @course_people INT = COALESCE((
        SELECT SUM(student_count)
        FROM dbo.course_schedule
        WHERE weekday = @weekday
          AND (
              (@meal_period = N'早餐' AND end_time BETWEEN '07:30' AND '09:50')
              OR (@meal_period = N'午餐' AND end_time BETWEEN '10:30' AND '12:20')
              OR (@meal_period = N'晚餐' AND end_time BETWEEN '16:00' AND '18:20')
          )
    ), 120);

    -- 计算各窗口该餐段的历史平均销量（无历史则默认30）
    ;WITH window_base AS (
        SELECT
            w.canteen_id,
            w.window_id,
            COALESCE(AVG(CAST(v.sales_count AS DECIMAL(10,2))), 30.0) AS avg_sales
        FROM dbo.window_info AS w
        LEFT JOIN dbo.v_window_daily_sales AS v
            ON w.window_id = v.window_id
           AND v.meal_period = @meal_period
           AND v.order_date < @plan_date
        WHERE w.canteen_id = @canteen_id
          AND w.is_open = 1
        GROUP BY w.canteen_id, w.window_id
    ),
    -- 综合课程人数、历史销量、天气因子，计算预测客流和建议备餐份数
    plan_source AS (
        SELECT
            canteen_id,
            window_id,
            CAST(ROUND((@course_people / 12.0 + avg_sales) * @weather_factor, 0) AS INT) AS predicted_traffic,
            CAST(ROUND((@course_people / 12.0 + avg_sales) * @weather_factor * 1.12, 0) AS INT) AS suggested_servings
        FROM window_base
    )
    -- 使用 MERGE 语句：存在则更新，不存在则插入
    MERGE dbo.meal_prep_plan AS target
    USING plan_source AS source
        ON target.window_id = source.window_id
       AND target.plan_date = @plan_date
       AND target.meal_period = @meal_period
    WHEN MATCHED THEN
        UPDATE SET
            predicted_traffic = source.predicted_traffic,
            suggested_servings = source.suggested_servings,
            generated_at = SYSDATETIME()
    WHEN NOT MATCHED THEN
        INSERT (canteen_id, window_id, plan_date, meal_period, predicted_traffic, suggested_servings, actual_sales)
        VALUES (source.canteen_id, source.window_id, @plan_date, @meal_period, source.predicted_traffic, source.suggested_servings, 0);

    -- 返回生成后的备餐计划详情
    SELECT
        p.plan_id,
        c.canteen_name,
        w.window_name,
        p.plan_date,
        p.meal_period,
        p.predicted_traffic,
        p.suggested_servings,
        p.actual_sales,
        p.generated_at
    FROM dbo.meal_prep_plan AS p
    INNER JOIN dbo.canteen_info AS c ON p.canteen_id = c.canteen_id
    INNER JOIN dbo.window_info AS w ON p.window_id = w.window_id
    WHERE p.canteen_id = @canteen_id
      AND p.plan_date = @plan_date
      AND p.meal_period = @meal_period
    ORDER BY w.window_id;
END;
GO
