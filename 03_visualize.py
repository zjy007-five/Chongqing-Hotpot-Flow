import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
from config import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

engine = create_engine(f'mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
flow  = pd.read_sql('SELECT * FROM fact_flow', engine)
stores= pd.read_sql('SELECT * FROM dim_store', engine)
df    = flow.merge(stores, on='store_id')

# 图1：三种日期类型日均客流对比
g1 = df.groupby('day_type')['tables_served'].mean().reindex(['工作日','周末','节假日'])
plt.figure(figsize=(7,4)); g1.plot(kind='bar', color='#c0392b')
plt.title('不同日期类型日均接待桌数'); plt.ylabel('桌数')
plt.savefig('output/01_daytype.png', dpi=120, bbox_inches='tight'); plt.close()

# 图2：分时段翻台率 + 等位流失率 双轴
g2 = df.groupby('period').agg(turnover=('turnover','mean'),
                              lost=('lost_rate','mean')).reindex(
     ['午市','下午茶','晚市前段','晚市后段'])
fig, ax = plt.subplots(figsize=(8,4))
ax.bar(g2.index, g2.turnover, color='#e67e22', label='翻台率')
ax.axhline(g2.turnover.mean(), ls='--', c='gray')
ax2 = ax.twinx(); ax2.plot(g2.index, g2.lost*100, 'o-', c='#2980b9', label='等位流失率%')
ax.set_ylabel('翻台率'); ax2.set_ylabel('流失率 %'); plt.title('分时段翻台率与等位流失')
fig.legend(loc='upper right'); plt.savefig('output/02_period.png', dpi=120, bbox_inches='tight'); plt.close()

# 图3：门店营业额 Top10
g3 = df.groupby('store_name')['revenue'].sum().sort_values(ascending=False).head(10)
plt.figure(figsize=(9,5)); g3.plot(kind='barh', color='#8e44ad')
plt.title('门店累计营业额 Top10'); plt.gca().invert_yaxis()
plt.savefig('output/03_top_store.png', dpi=120, bbox_inches='tight'); plt.close()

# 图4：客单价 vs 翻台率 散点（找"高客单低翻台"和"高翻台低客单"两类店）
g4 = df.groupby('store_name').agg(aov=('avg_order_value','mean'),
                                  tr=('turnover','mean'))
plt.figure(figsize=(8,5))
plt.scatter(g4.tr, g4.aov, s=80, c='#16a085')
for name, row in g4.iterrows():
    plt.annotate(name[:6], (row.tr, row.aov), fontsize=7)
plt.xlabel('平均翻台率'); plt.ylabel('平均客单价'); plt.title('客单价-翻台率分布')
plt.savefig('output/04_aov_turnover.png', dpi=120, bbox_inches='tight'); plt.close()

print('✅ 4 张图已保存到 output/')