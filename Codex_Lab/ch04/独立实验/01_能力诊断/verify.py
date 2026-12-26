import csv,json
from collections import defaultdict
from pathlib import Path
B=Path(__file__).parent
def read(n):
    with (B/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
sales=read('sales.csv');stores={x['门店']:x['所属地区'] for x in read('stores.csv')}
shop=defaultdict(int);region=defaultdict(int)
for x in sales:
    if x['订单状态']=='已完成':shop[x['门店']]+=int(x['金额'])-int(x['退款金额'])
for k,n in shop.items():region[stores[k]]+=n
assert len(sales)==4 and dict(shop)=={'A':80,'B':200} and dict(region)=={'华东':80,'华南':200}
print(json.dumps({'记录数':len(sales),'门店净额':shop,'地区净额':region,'合计':sum(region.values())},ensure_ascii=False,indent=2))
