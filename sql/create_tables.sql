-- 创建数据库
CREATE DATABASE IF NOT EXISTS hotpot_flow;
USE hotpot_flow;

-- 门店维表
DROP TABLE IF EXISTS dim_store;
CREATE TABLE dim_store (
    store_id     INT PRIMARY KEY,
    store_name   VARCHAR(50),
    district     VARCHAR(50),
    seats        INT,
    avg_price    DECIMAL(10,2)
);

-- 日期维表
DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
    date_id      INT PRIMARY KEY,
    date         DATE,
    day_type     VARCHAR(20),
    weather      VARCHAR(20)
);

-- 经营事实表
DROP TABLE IF EXISTS fact_flow;
CREATE TABLE fact_flow (
    flow_id      INT AUTO_INCREMENT PRIMARY KEY,
    store_id     INT,
    date_id      INT,
    period       VARCHAR(20),
    tables_served INT,
    revenue      DECIMAL(12,2),
    turnover     DECIMAL(5,3),
    lost_rate    DECIMAL(5,3),
    avg_order_value DECIMAL(10,2),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id)
);