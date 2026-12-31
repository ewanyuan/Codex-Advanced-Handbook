from pathlib import Path
from contextlib import contextmanager
import sqlite3,json,uuid,time
import knowledge

FIXTURES=json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))
ORDERS={x["id"]:x for x in FIXTURES["orders"]}
from errors import RuleError
from readtools import query_order
class SimulatedTimeout(Exception): pass

from workflow import Workflow, initialize

class Service(Workflow):
    def __init__(self,path,stage,knowledge_path=None):
        self.path=str(path);self.stage=stage
        self.knowledge_path=str(knowledge_path or path)
        if knowledge_path is not None:knowledge.CatalogReader(knowledge_path)
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, order_id TEXT, kind TEXT, state TEXT, request_id TEXT, due REAL, note TEXT DEFAULT '');
            CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT, order_id TEXT, kind TEXT, created REAL);
            CREATE TABLE IF NOT EXISTS requests(request_id TEXT PRIMARY KEY, order_id TEXT, kind TEXT, record_id INTEGER);
            CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, detail TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY, order_id TEXT NOT NULL, kind TEXT NOT NULL, evidence TEXT NOT NULL, parent_id TEXT, case_id TEXT);
            CREATE TABLE IF NOT EXISTS case_details(case_id TEXT PRIMARY KEY, evidence TEXT NOT NULL, parent_id TEXT);
            CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT);
            CREATE TABLE IF NOT EXISTS knowledge_feedback(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id TEXT NOT NULL,message TEXT NOT NULL,answer TEXT NOT NULL,product TEXT,batch TEXT,part TEXT,evidence TEXT,version INTEGER,trace TEXT,mode TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
            """)
            initialize(c)
            if Path(self.knowledge_path).resolve()==Path(self.path).resolve():knowledge.init(c)
    def catalog(self,readonly=False):
        return knowledge.connection(self.knowledge_path,readonly)
    def knowledge_query(self,sql,args=()):
        with self.catalog(True) as c:return [dict(x) for x in c.execute(sql,args)]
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
        with self.catalog(True) as c:return knowledge.lookup(c,product,batch,part)
    def candidates(self,product,batch):
        with self.catalog(True) as c:return knowledge.candidates(c,product,batch)
    def record_feedback(self,order_id,message,result):
        if self.stage<9:return []
        ids=[]
        with self.db() as c:
            for k in result.get("compat_checks",[]):
                if k["result"]!="待核实" or not all(k.get(field) for field in ("product","batch","part")):continue
                row=c.execute("INSERT INTO knowledge_feedback(order_id,message,answer,product,batch,part,evidence,version,trace,mode) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (order_id,message,result["text"],k["product"],k["batch"],k["part"],k["evidence"],k["knowledge_version"],
                     json.dumps(result["trace"],ensure_ascii=False),result.get("mode","offline")))
                ids.append(row.lastrowid)
        return ids
    def feedback(self):
        return self.query("SELECT * FROM knowledge_feedback ORDER BY id")
    def knowledge_status(self):
        with self.catalog(True) as c:return knowledge.version(c)
    def prepare_knowledge(self,source):
        if self.stage<9 or (self.stage==9 and source!="S01"):raise RuleError("此阶段不能维护该确认单")
        with self.catalog() as c:
            c.execute("BEGIN IMMEDIATE")
            return knowledge.prepare(c,source)
    def review_knowledge(self,source):
        if self.stage<9 or (self.stage==9 and source!="S01"):raise RuleError("此阶段不能维护该确认单")
        with self.catalog() as c:
            c.execute("BEGIN IMMEDIATE")
            return knowledge.review(c,source)
    def preview_knowledge(self,source):
        if self.stage<9 or (self.stage==9 and source!="S01"):raise RuleError("此阶段不能维护该确认单")
        with self.catalog(True) as c:return knowledge.preview(c,source)
    def publish(self,source="S02"):
        if self.stage<9 or (self.stage==9 and source!="S01"):raise RuleError("此阶段不能维护该确认单")
        with self.catalog() as c:
            c.execute("BEGIN IMMEDIATE")
            return knowledge.publish(c,source)

    def request(self,request_id,order_id,kind,fault="none",product=None,quantity=1):
        """确定性模拟办理接口。故障只影响教学数据库。第8章未防重复，第9章增加唯一请求登记。"""
        if kind not in ("补寄","换货"):raise RuleError("不支持的业务")
        order=self.order(order_id)
        if not(order["eligible"] and order["verified_damage"]):raise RuleError("未核实办理资格")
        if fault=="before":
            self.event("timeout_before",f"{request_id} 请求未到达")
            raise SimulatedTimeout("请求未到达")
        with self.write(request_id,"service","受理台","request") as c:
            rid=self._record(c,request_id,order_id,kind,product,quantity)
        if fault=="after":
            self.event("timeout_after",f"{request_id} 已受理，响应丢失")
            raise SimulatedTimeout("业务已经受理，但调用方未收到响应")
        return rid

    def details(self,cid):
        rows=self.query("SELECT * FROM case_details WHERE case_id=?",(cid,))
        if not rows:
            return {}
        evidence = json.loads(rows[0]["evidence"])
        if rows[0]["parent_id"]:
            evidence["parent_id"] = rows[0]["parent_id"]
        return evidence
    def revised_facts(self,cid):
        r=self.case(cid)
        if r["state"]!="待重新协商" or r["order_id"]!="B001":raise RuleError("本事项不允许重新分析")
        old=self.details(cid).get("facts",{});o=self.order(r["order_id"])
        # 独立的教学情境：第一家门店反馈无货，第二家门店查询有货；不代表实际预留。
        if old.get("store")=="朝阳门店 B":
            o.update(store="朝阳门店 B",store_stock=0,source="教学门店反馈：两家门店均无法预留")
        else:
            o.update(store="朝阳门店 B",store_stock=1,source="教学门店反馈：城西门店 A 预留失败；朝阳门店 B 库存查询 S-B001-02")
        return o
    def experiment(self,fault,kind="补寄"):
        if fault not in ("none","before","after","repeat","changed"):raise RuleError("未知实验条件")
        key="LAB-"+uuid.uuid4().hex[:10];first=None
        try:first=self.request(key,"L001",kind,fault);obs="收到成功响应"
        except SimulatedTimeout as e:obs=str(e)
        before=self.query("SELECT * FROM records WHERE request_id=?",(key,))
        response=self.request(key,"L001",kind,quantity=2 if fault=="changed" else 1) if first is None or fault in ("repeat","changed") else first
        after=self.query("SELECT * FROM records WHERE request_id=?",(key,))
        return {"request_id":key,"fault":fault,"observation":obs,"first_records":len(before),"final_records":len(after),"record_ids":[r["id"] for r in after],"returned_record":response}
    def overdue(self,now=None):
        return self.query("SELECT * FROM cases WHERE due<=? AND state NOT IN ('已办结','已拒绝','已取消','已转人工')",(time.time() if now is None else now,))
    def set_due(self,cid):
        self.case(cid)
        with self.db() as c:c.execute("UPDATE cases SET due=? WHERE id=?",(time.time()-1,cid))
