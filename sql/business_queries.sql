USE hotpot_flow;

-- Q1 哪家店总营业额最高？
SELECT s.store_name, SUM(f.revenue) AS total_rev
FROM fact_flow f JOIN dim_store s ON f.store_id = s.store_id
GROUP BY s.store_name ORDER BY total_rev DESC LIMIT 5;

-- Q2 节假日 vs 周末 vs 工作日 日均客流对比（节假日系数）
SELECT day_type,
       ROUND(AVG(tables_served),1) AS avg_tables,
       ROUND(AVG(turnover),3)      AS avg_turnover
FROM fact_flow GROUP BY day_type;

-- Q3 各时段翻台率 & 等位流失率（找高峰瓶颈）
SELECT period,
       ROUND(AVG(turnover),3)      AS avg_turnover,
       ROUND(AVG(lost_rate)*100,2) AS lost_pct
FROM fact_flow GROUP BY period ORDER BY avg_turnover DESC;

-- Q4 雨天 vs 晴天 客流差异（天气修正验证）
SELECT weather, ROUND(AVG(tables_served),1) AS avg_tables
FROM fact_flow GROUP BY weather ORDER BY avg_tables DESC;

-- Q5 Top5 高客单价门店 vs 其翻台率（客单-翻台权衡）
SELECT s.store_name, s.avg_price,
       ROUND(AVG(f.avg_order_value),2) AS real_aov,
       ROUND(AVG(f.turnover),3)        AS avg_turnover
FROM fact_flow f JOIN dim_store s ON f.store_id=s.store_id
GROUP BY s.store_name ORDER BY real_aov DESC LIMIT 5;