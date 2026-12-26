from pathlib import Path
from contextlib import contextmanager
import sqlite3,json,uuid,time
import knowledge

FIXTURES=json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))
ORDERS={x["id"]:x for x in FIXTURES["orders"]}
from errors import RuleError
from readtools import query_order
class SimulatedTimeout(Exception): pass

class Service:
    def __init__(self,path,stage):
        self.path=str(path);self.stage=stage
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, order_id TEXT, kind TEXT, state TEXT, request_id TEXT, due REAL, note TEXT DEFAULT '');
            CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT, order_id TEXT, kind TEXT, created REAL);
            CREATE TABLE IF NOT EXISTS requests(request_id TEXT PRIMARY KEY, order_id TEXT, kind TEXT, record_id INTEGER);
            CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, detail TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT);
            CREATE TABLE IF NOT EXISTS knowledge(product TEXT,batch TEXT,part TEXT,result TEXT,evidence TEXT,version INTEGER,PRIMARY KEY(product,batch,part));
            """)
            if not c.execute("SELECT 1 FROM meta WHERE key='knowledge_version'").fetchone():
                c.execute("INSERT INTO meta VALUES('knowledge_version','1')")
                for k in FIXTURES["knowledge"]:
                    c.execute("INSERT INTO knowledge VALUES(?,?,?,?,?,1)",tuple(k[x] for x in ("product","batch","part","result","evidence")))
    @contextmanager
    def db(self):
        c=sqlite3.connect(self.path,timeout=15);c.row_factory=sqlite3.Row
        try:
            yield c;c.commit()
        except BaseException:
            c.rollback();raise
        finally:c.close()

    def query(self,sql,args=()):
        with self.db() as c:return [dict(x) for x in c.execute(sql,args)]
    def event(self,kind,detail):
        with self.db() as c:c.execute("INSERT INTO events(kind,detail) VALUES(?,?)",(kind,detail))
    def order(self,order_id):
        if order_id not in ORDERS:raise RuleError("找不到该模拟订单")
        return query_order(order_id)
    def compat(self,product,batch,part):
        with self.db() as c:return knowledge.lookup(c,product,batch,part)
    def candidates(self,product,batch):
        with self.db() as c:return knowledge.candidates(c,product,batch)
    def publish(self):
        if self.stage<10:raise RuleError("知识发布见第十章")
        with self.db() as c:return knowledge.publish_sample(c)

    def request(self,request_id,order_id,kind,fault="none"):
        """确定性模拟办理接口。故障只影响教学数据库。第8章未防重复，第9章增加唯一请求登记。"""
        if kind not in ("补寄","换货"):raise RuleError("不支持的业务")
        order=self.order(order_id)
        if not(order["eligible"] and order["verified_damage"]):raise RuleError("未核实办理资格")
        if fault=="before":
            self.event("timeout_before",f"{request_id} 请求未到达")
            raise SimulatedTimeout("请求未到达")
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            if self.stage>=9:
                row=c.execute("SELECT * FROM requests WHERE request_id=?",(request_id,)).fetchone()
                if row:
                    if (row["order_id"],row["kind"])!=(order_id,kind):raise RuleError("同一请求编号的内容不一致")
                    c.execute("INSERT INTO events(kind,detail) VALUES('replay',?)",(f"{request_id} 返回既有记录 {row['record_id']}",))
                    return row["record_id"]
            rid=c.execute("INSERT INTO records(request_id,order_id,kind,created) VALUES(?,?,?,?)",(request_id,order_id,kind,time.time())).lastrowid
            if self.stage>=9:
                c.execute("INSERT INTO requests VALUES(?,?,?,?)",(request_id,order_id,kind,rid))
            c.execute("INSERT INTO events(kind,detail) VALUES('accepted',?)",(f"{request_id} 受理记录 {rid}",))
        if fault=="after":
            self.event("timeout_after",f"{request_id} 已受理，响应丢失")
            raise SimulatedTimeout("业务已经受理，但调用方未收到响应")
        return rid

    def create_case(self,order_id,kind):
        o=self.order(order_id)
        if order_id=="L001":raise RuleError("L001 仅用于故障实验")
        if not o["eligible"] or not o["verified_damage"]:raise RuleError("不能办理：资格或破损情况尚未核实")
        if kind not in ("补寄","换货"):raise RuleError("未知业务")
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            old=c.execute("SELECT id FROM cases WHERE order_id=? AND kind=? AND state NOT IN ('已办结','已拒绝')",(order_id,kind)).fetchone()
            if old:return old["id"]
            cid="S-"+uuid.uuid4().hex[:8].upper();req="RQ-"+cid
            c.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?)",(cid,order_id,kind,"待审批" if kind=="换货" else "待受理",req,time.time()+3600,"顾客已确认"))
        if kind=="补寄":self.accept_case(cid)
        return cid

    def case(self,cid):
        rows=self.query("SELECT * FROM cases WHERE id=?",(cid,))
        if not rows:raise RuleError("找不到申请")
        return rows[0]
    def accept_case(self,cid):
        row=self.case(cid)
        if row["state"]!="待受理":raise RuleError("当前状态不允许受理")
        try:
            self.request(row["request_id"],row["order_id"],row["kind"])
        except SimulatedTimeout:
            self.event("pending",cid+" 待核实");return
        with self.db() as c:
            c.execute("UPDATE cases SET state=? WHERE id=? AND state='待受理'",("待预留" if row["kind"]=="换货" else "待寄出",cid))
    def transition(self,cid,action):
        row=self.case(cid);state=row["state"];kind=row["kind"]
        if action=="approve" and state=="待审批" and kind=="换货":
            with self.db() as c:
                n=c.execute("UPDATE cases SET state='待受理' WHERE id=? AND state='待审批'",(cid,)).rowcount
                if not n:raise RuleError("申请已处理")
            self.accept_case(cid);return
        pairs={
            ("待审批","reject"):"已拒绝",
            ("待预留","reserve"):"已预留",("已预留","exchange"):"待顾客确认",
            ("待寄出","ship"):"待送达",("待送达","deliver"):"待顾客确认",
            ("待顾客确认","close"):"已办结",
        }
        new=pairs.get((state,action))
        if not new:raise RuleError(f"当前状态 {state} 不允许此操作")
        with self.db() as c:
            n=c.execute("UPDATE cases SET state=? WHERE id=? AND state=?",(new,cid,state)).rowcount
            if not n:raise RuleError("状态已发生变化，请刷新")
            c.execute("INSERT INTO events(kind,detail) VALUES('case_transition',?)",(f"{cid} {state} → {new}",))

    def experiment(self,fault,kind="补寄"):
        if fault not in ("none","before","after"):raise RuleError("未知实验条件")
        key="LAB-"+uuid.uuid4().hex[:10];first=None
        try:first=self.request(key,"L001",kind,fault);obs="收到成功响应"
        except SimulatedTimeout as e:obs=str(e)
        before=self.query("SELECT * FROM records WHERE request_id=?",(key,))
        response=self.request(key,"L001",kind) if first is None else first
        after=self.query("SELECT * FROM records WHERE request_id=?",(key,))
        return {"request_id":key,"fault":fault,"observation":obs,"first_records":len(before),"final_records":len(after),"record_ids":[r["id"] for r in after],"returned_record":response}
    def overdue(self,now=None):
        return self.query("SELECT * FROM cases WHERE due<=? AND state NOT IN ('已办结','已拒绝')",(time.time() if now is None else now,))
    def set_due(self,cid):
        self.case(cid)
        with self.db() as c:c.execute("UPDATE cases SET due=? WHERE id=?",(time.time()-1,cid))
