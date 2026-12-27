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

    def create_case(self,order_id,kind,evidence=None,parent_id=None):
        o=self.order(order_id)
        if order_id=="L001":raise RuleError("L001 仅用于故障实验")
        if not o["eligible"] or not o["verified_damage"]:raise RuleError("不能办理：资格或破损情况尚未核实")
        if kind not in ("补寄","换货"):raise RuleError("未知业务")
        if kind=="补寄" and "杯盖破损" not in o["note"]:raise RuleError("本订单不符合普通配件补寄条件")
        if kind=="换货" and (not o.get("store_stock") or (evidence and not evidence.get("facts",{}).get("store_stock"))):raise RuleError("未确认有可供换货的门店库存")
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            old=c.execute("SELECT id FROM cases WHERE order_id=? AND kind=? AND state NOT IN ('已办结','已拒绝','已取消','已转人工')",(order_id,kind)).fetchone()
            if parent_id:
                prior=c.execute("SELECT * FROM cases WHERE id=?",(parent_id,)).fetchone()
                if not prior or prior["order_id"]!=order_id or prior["state"]!="待重新协商":raise RuleError("原方案当前不允许重新申请")
                if old and old["id"]!=parent_id:raise RuleError("已有活动申请")
                c.execute("UPDATE cases SET state='已取消',note='预留失败，原方案已撤销' WHERE id=?",(parent_id,))
                c.execute("INSERT INTO events(kind,detail) VALUES('cancelled',?)",(parent_id+" 原预留失败方案已撤销",))
            elif old:return old["id"]
            cid="S-"+uuid.uuid4().hex[:8].upper();req="RQ-"+cid
            c.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?)",(cid,order_id,kind,"待审批" if kind=="换货" else "待受理",req,time.time()+3600,"顾客已确认"))
            if evidence:c.execute("INSERT INTO case_details VALUES(?,?,?)",(cid,json.dumps(evidence,ensure_ascii=False),parent_id))
        if kind=="补寄":self.accept_case(cid)
        return cid

    def proposal(self,order_id,kind,message,result,facts=None,parent_id=None):
        facts=facts or self.order(order_id)
        if kind not in ("补寄","换货") or not (facts["eligible"] and facts["verified_damage"]):
            raise RuleError("办理条件不足")
        if kind=="换货" and not facts.get("store_stock"):raise RuleError("无法确认门店库存")
        if kind=="补寄" and "杯盖破损" not in facts["note"]:raise RuleError("不符合配件补寄条件")
        evid={"message":message,"reply":result["text"],"trace":result["trace"],"facts":facts,"policy":"docs/policy.md（R1）","mode":result.get("mode","offline")}
        # 随建议留存当时的规则原文。审批时不拿更新后的政策替代历史依据。
        evid["policy_text"] = Path(__file__).with_name("docs").joinpath("policy.md").read_text(encoding="utf-8")
        token=uuid.uuid4().hex
        with self.db() as c:
            c.execute("INSERT INTO proposals VALUES(?,?,?,?,?,NULL)",(token,order_id,kind,json.dumps(evid,ensure_ascii=False),parent_id))
        return token
    def confirm_proposal(self,token):
        p=self.query("SELECT * FROM proposals WHERE id=?",(token,))
        if not p:raise RuleError("请先咨询并确认实际建议")
        p=p[0]
        if p["case_id"]:return p["case_id"]
        cid=self.create_case(p["order_id"],p["kind"],json.loads(p["evidence"]),p["parent_id"])
        with self.db() as c:c.execute("UPDATE proposals SET case_id=? WHERE id=?",(cid,token))
        return cid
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
        if old.get("store")=="教学第二门店":
            o.update(store="教学第二门店",store_stock=0,source="教学门店反馈：两家门店均无法预留")
        else:
            o.update(store="教学第二门店",store_stock=1,source="教学门店反馈：附近门店预留失败；第二门店库存查询 S-B001-02")
        return o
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
                c.execute("INSERT INTO events(kind,detail) VALUES('approved',?)",(cid+" 已批准本次方案",))
            self.accept_case(cid);return
        pairs={
            ("待审批","reject"):"已拒绝",
            ("待预留","reserve"):"已预留",("待预留","reserve_fail"):"待重新协商",("待重新协商","handoff"):"已转人工",("已预留","exchange"):"待顾客确认",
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
        return self.query("SELECT * FROM cases WHERE due<=? AND state NOT IN ('已办结','已拒绝','已取消','已转人工')",(time.time() if now is None else now,))
    def set_due(self,cid):
        self.case(cid)
        with self.db() as c:c.execute("UPDATE cases SET due=? WHERE id=?",(time.time()-1,cid))
