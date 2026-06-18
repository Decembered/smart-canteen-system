-- ============================================================
-- 步骤 99：清理数据库（危险操作）
-- 说明：将 SmartCanteenDB 设为单用户模式并删除整个数据库
--   仅用于彻底清理环境，执行前请确保已备份重要数据！
-- ============================================================
USE master;
GO

IF DB_ID(N'SmartCanteenDB') IS NOT NULL
BEGIN
    ALTER DATABASE SmartCanteenDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE SmartCanteenDB;
END;
GO
