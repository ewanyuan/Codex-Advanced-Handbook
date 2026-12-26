"""第5—7章只读服务：没有业务受理或写入接口。"""
from readtools import query_order,query_compat,load
from errors import RuleError
FIXTURES=load();ORDERS={o["id"]:o for o in FIXTURES["orders"]}
class Service:
    def order(self,order_id):
        row=query_order(order_id)
        if row.get("error"):raise RuleError(row["error"])
        return row
    def compat(self,product,batch,part):return query_compat(product,batch,part)
    def candidates(self,product,batch):return [self.compat(product,batch,x) for x in ("G1","G2")]
