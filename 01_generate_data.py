import pandas as pd
import numpy as np
import os

np.random.seed(42)
os.makedirs('data', exist_ok=True)
os.makedirs('output', exist_ok=True)

stores = pd.read_csv('data/stores.csv')

# ---------- 1. 生成日期维度 ----------
dates = pd.date_range('2026-10-01', periods=60, freq='D')
holidays = set(pd.date_range('2026-10-01', '2026-10-07'))  # 国庆
weather_pool = ['晴', '晴', '多云', '小雨', '中雨']
date_dim = pd.DataFrame({
    'date': dates,
    'weekday': dates.day_name(),
    'is_weekend': dates.weekday >= 5,
    'is_holiday': [d in holidays for d in dates],
    'weather': np.random.choice(weather_pool, len(dates))
})
date_dim['day_type'] = np.where(date_dim.is_holiday, '节假日',
                        np.where(date_dim.is_weekend, '周末', '工作日'))
date_dim.to_csv('data/date_dim.csv', index=False, encoding='utf-8-sig')

# ---------- 2. 生成分时段经营明细 ----------
# 时段参考餐饮通用划分[13](@ref)
periods = [('午市', 11, 14, 0.25),
           ('下午茶', 14, 17, 0.08),
           ('晚市前段', 17, 20, 0.42),
           ('晚市后段', 20, 23, 0.25)]

rows = []
for _, s in stores.iterrows():
    for _, d in date_dim.iterrows():
        # 基础客流系数
        base = s.seat_count * 1.8
        if d.is_holiday:      base *= 1.7      # 节假日系数[2](@ref)
        elif d.is_weekend:    base *= 1.3
        w_factor = {'晴':1.0,'多云':0.95,'小雨':0.85,'中雨':0.75}[d.weather]
        base *= w_factor

        for pname, sh, eh, ratio in periods:
            tables = int(base * ratio / 4)          # 约 4 人/桌
            tables = max(tables, 0)
            wait    = int(tables * np.random.uniform(0.05, 0.35))  # 等位流失
            orders  = tables
            revenue = orders * s.avg_price * np.random.uniform(0.85, 1.15)

            rows.append({
                'store_id': s.store_id,
                'date': d.date.strftime('%Y-%m-%d'),
                'day_type': d.day_type,
                'weather': d.weather,
                'period': pname,
                'tables_served': tables,
                'waiting_lost': wait,
                'orders': orders,
                'revenue': round(revenue, 2),
                'seats': s.seat_count
            })

flow = pd.DataFrame(rows)
flow.to_csv('data/store_flow.csv', index=False, encoding='utf-8-sig')

print('日期维度行数:', len(date_dim))
print('经营明细行数:', len(flow))
print(flow.head(10))