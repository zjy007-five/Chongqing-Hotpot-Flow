import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from config import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME

stores = pd.read_csv('data/stores.csv')
dim    = pd.read_csv('data/date_dim.csv')
flow   = pd.read_csv('data/store_flow.csv')

# ---------- 1. 清洗 ----------
print('清洗前行数:', len(flow))
flow = flow.drop_duplicates()
flow['revenue'] = pd.to_numeric(flow['revenue'], errors='coerce')
flow = flow.dropna(subset=['revenue'])
flow['date'] = pd.to_datetime(flow['date'])
# 异常值：单时段桌数超过座位数 2 倍视为异常
flow = flow[flow.tables_served <= flow.seats * 2]
print('清洗后行数:', len(flow))

# ---------- 2. 派生指标 ----------
# 翻台率 = 该时段服务桌数 / 门店座位组数（按 4 人一桌折算）
flow['table_units'] = (flow['seats'] / 4).round(0)
flow['turnover']    = (flow['tables_served'] / flow['table_units']).round(3)
# 客单价 = 营业额 / 订单数
flow['avg_order_value'] = (flow['revenue'] / flow['orders']).round(2)
# 等位流失率
flow['lost_rate'] = (flow['waiting_lost'] /
                     (flow['tables_served'] + flow['waiting_lost'])).round(4)

# ---------- 3. 写入 MySQL ----------
engine = create_engine(
    f'mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
)
stores.to_sql('dim_store', con=engine, if_exists='replace', index=False)
dim['date'] = pd.to_datetime(dim['date'])
dim.to_sql('dim_date', con=engine, if_exists='replace', index=False)
flow.to_sql('fact_flow', con=engine, if_exists='replace', index=False)

print('✅ 已写入 MySQL')
print(flow[['store_id','date','period','turnover','avg_order_value','lost_rate']].head())