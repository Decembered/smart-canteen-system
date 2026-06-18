-- ============================================================
-- 步骤 1：创建智慧食堂数据库
-- 说明：若 SmartCanteenDB 数据库不存在则创建，并切换至该数据库
-- ============================================================
IF DB_ID(N'SmartCanteenDB') IS NULL
BEGIN
    CREATE DATABASE SmartCanteenDB;
END;
GO

USE SmartCanteenDB;
GO

-- 验证当前使用的数据库
SELECT DB_NAME() AS current_database;
GO
