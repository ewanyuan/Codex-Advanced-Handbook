"""只读教学查询，输入严格匹配，不访问外部网络。"""
import json,argparse
from pathlib import Path
DATA=Path(__file__).with_name("fixtures.json")
def load():
    return json.loads(DATA.read_text(encoding="utf-8"))
def query_order(order_id):
    return next((dict(o) for o in load()["orders"] if o["id"]==order_id),{"error":"订单不存在","order_id":order_id})
def query_compat(product,batch,part):
    return next((dict(k) for k in load()["knowledge"] if (k["product"],k["batch"],k["part"])==(product,batch,part)),{"product":product,"batch":batch,"part":part,"result":"待核实","evidence":"尚无经过确认的记录"})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("order_id");a=p.parse_args()
    print(json.dumps(query_order(a.order_id),ensure_ascii=False))
