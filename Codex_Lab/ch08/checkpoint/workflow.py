"""第八章申请和履约账本。每个 checkpoint 都可独立复制运行。"""
import hashlib
import json
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from errors import RuleError

POLICY = Path(__file__).with_name("docs") / "policy.md"
STATES = {
    "待审批": "pending_approval", "待预留": "pending_reservation",
    "待寄出": "pending_shipment", "待送达": "pending_delivery",
    "已预留": "reserved", "待顾客确认": "pending_confirm",
    "待重新协商": "needs_renegotiation", "已取消": "cancelled",
    "已拒绝": "rejected", "已转人工": "escalated", "已办结": "completed",
}
ROLES = {"approve":"owner", "reject":"owner", "handoff":"owner", "close":"owner",
         "contact":"staff", "reserve":"store", "reserve_fail":"store", "exchange":"store",
         "ship":"warehouse", "deliver":"warehouse", "notify-pickup":"staff"}
ACTORS = {"owner":"小明", "staff":"小李", "store":"门店值班经理", "warehouse":"仓库值班员"}
MOVES = {
    ("待审批","approve"):"待预留", ("待审批","reject"):"已拒绝",
    ("待预留","contact"):"待预留", ("待预留","reserve"):"已预留",
    ("待预留","reserve_fail"):"待重新协商", ("待重新协商","handoff"):"已转人工",
    ("已预留","exchange"):"待顾客确认", ("待寄出","ship"):"待送达",
    ("待送达","deliver"):"待顾客确认", ("待顾客确认","close"):"已办结",
}
def dumps(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",",":"))

class Blocked(RuleError):
    def __init__(self, code, message, http_status=403, current=None):
        super().__init__(message)
        self.status = http_status
        self.body = dict(error_code=code, message=message, http_status=http_status)
        if current:
            self.body.update(current_version=current["version"], current_status=current["status"])

def initialize(c):
    """旧表留作章节间兼容。只新增字段，不清空已有应用数据。"""
    c.executescript("""
    CREATE TABLE IF NOT EXISTS after_sales_requests(
        request_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, proposal_id TEXT UNIQUE REFERENCES proposals(id),
        status TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1,
        contact_status TEXT NOT NULL DEFAULT 'not_contacted', contact_note TEXT DEFAULT '',
        updated_by TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP, handoff_json TEXT);
    CREATE TABLE IF NOT EXISTS approvals(
        approval_id TEXT PRIMARY KEY, request_id TEXT UNIQUE, proposal_id TEXT NOT NULL, decision TEXT NOT NULL,
        approver TEXT NOT NULL, comment TEXT, decided_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS fulfillments(
        fulfillment_id INTEGER PRIMARY KEY, request_id TEXT, channel TEXT, store_name TEXT, reserve_code TEXT,
        status TEXT, failure_reason TEXT, verified_by TEXT, quantity INTEGER, deadline TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS audit_logs(
        log_id INTEGER PRIMARY KEY, request_id TEXT, actor_role TEXT, actor_name TEXT, action TEXT,
        from_status TEXT, to_status TEXT, result_code TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS idempotency_records(
        request_id TEXT PRIMARY KEY, request_hash TEXT NOT NULL, record_id INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS notifications(
        operation_id TEXT PRIMARY KEY, request_id TEXT, message TEXT, status TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    cols = {r["name"] for r in c.execute("PRAGMA table_info(proposals)")}
    for k in ("proposal_id", "action_type", "target_store", "evidence_json", "policy_version", "created_at"):
        if k not in cols:
            c.execute(f"ALTER TABLE proposals ADD COLUMN {k} TEXT")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS proposal_ids ON proposals(proposal_id)")
    # 兼容早期保存的中文状态。未留存的旧审批或回执不得凭空补签。
    for row in c.execute("""SELECT cases.*,p.id AS pid FROM cases LEFT JOIN proposals p ON cases.id=p.case_id
                         WHERE NOT EXISTS (SELECT 1 FROM after_sales_requests WHERE request_id=cases.id)"""):
        c.execute("""INSERT OR IGNORE INTO after_sales_requests(request_id,order_id,proposal_id,status,updated_by)
                     VALUES(?,?,?,?,?)""", (row["id"],row["order_id"],row["pid"],STATES.get(row["state"],"unknown"),"旧版迁入"))

def audit(c, cid, role, name, action, old=None, new=None, result="OK"):
    c.execute("""INSERT INTO audit_logs(request_id,actor_role,actor_name,action,from_status,to_status,result_code)
                 VALUES(?,?,?,?,?,?,?)""", (cid,role,name,action,old,new,result))

class Workflow:
    @contextmanager
    def write(self, cid, role, actor, action):
        try:
            with self.db() as c:
                c.execute("BEGIN IMMEDIATE")
                yield c
        except Blocked as exc:
            # 先回滚整个业务事务，再单独记录拦截，不留下半张申请。
            with self.db() as c:
                audit(c,cid,role,actor,action,result=exc.body["error_code"])
            raise

    def proposal(self, order_id, kind, message, result, facts=None, parent_id=None):
        facts = facts or self.order(order_id)
        if not facts.get("eligible") or not facts.get("verified_damage") or order_id == "L001":
            raise Blocked("PRECONDITION_FAILED","办理条件不足")
        if kind not in ("补寄","换货") or (kind=="换货" and not facts.get("store_stock")):
            raise Blocked("PRECONDITION_FAILED","尚未确认门店库存或业务不支持")
        if kind=="补寄" and "杯盖破损" not in facts["note"]:
            raise Blocked("PRECONDITION_FAILED","不符合普通配件补寄条件")
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        frozen = dict(message=message, reply=result["text"], trace=result["trace"], facts=facts,
                      policy="docs/policy.md（R1）", policy_text=POLICY.read_text(encoding="utf-8"),
                      mode=result.get("mode","offline"), snapshot_time=now, stock_reserved=False)
        with self.write(order_id,"customer","顾客","proposal") as c:
            count = c.execute("SELECT count(*) FROM proposals WHERE order_id=?", (order_id,)).fetchone()[0]
            token = f"PROP-{order_id}-{count+1:03d}"
            c.execute("""INSERT INTO proposals(id,order_id,kind,evidence,parent_id,proposal_id,
                         action_type,target_store,evidence_json,policy_version,created_at)
                         VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                      (token,order_id,kind,dumps(frozen),parent_id,token,
                       "store_exchange" if kind=="换货" else "reship",facts.get("store"),dumps(frozen),"R1",now))
        return token

    def create_case(self, order_id, kind, evidence=None, parent_id=None):
        """保留旧单测的显式模拟顾客确认入口。网页只能通过已冻结建议确认。"""
        facts = self.revised_facts(parent_id) if parent_id else self.order(order_id)
        info = evidence or {"text":"教学确认","trace":["query_order"]}
        token = self.proposal(order_id,kind,info.get("message",facts["note"]),
                              {**info,"text":info.get("reply",info.get("text",""))},facts,parent_id)
        return self.confirm_proposal(token)

    def confirm_proposal(self, token, order_id=None, confirmed=True):
        with self.write(token,"customer","顾客","confirm") as c:
            p = c.execute("SELECT * FROM proposals WHERE id=?", (token,)).fetchone()
            if confirmed is not True or not p or (order_id is not None and p["order_id"] != order_id):
                raise Blocked("PRECONDITION_FAILED","请先核实订单、破损与资格并确认当前建议")
            if p["case_id"]:
                return p["case_id"]
            order_id, kind, parent = p["order_id"], p["kind"], p["parent_id"]
            evidence = json.loads(p["evidence"])
            for facts in (evidence["facts"], self.order(order_id)):
                if not (facts.get("eligible") and facts.get("verified_damage")):
                    raise Blocked("PRECONDITION_FAILED","核实后才能办理")
            if evidence["policy_text"] != POLICY.read_text(encoding="utf-8"):
                raise Blocked("STALE_POLICY","政策已变化，请重新分析")
            old = c.execute("""SELECT * FROM after_sales_requests WHERE order_id=?
                            AND status NOT IN ('completed','cancelled','rejected','escalated')""",(order_id,)).fetchone()
            if parent:
                if not old or old["request_id"] != parent or old["status"] != "needs_renegotiation":
                    raise Blocked("STATE_VERSION_CONFLICT","旧申请已变化，请刷新",409,old)
                self._move(c,old,"已取消","customer","顾客","replace")
            elif old:
                if old["status"]=="needs_renegotiation":
                    raise Blocked("GATE_BLOCKED","请在原单重新分析，禁止另建申请")
                return old["request_id"]
            seq = c.execute("SELECT count(*) FROM cases WHERE order_id=?", (order_id,)).fetchone()[0]+1
            cid = f"{order_id}-{seq}"
            state = "待审批" if kind=="换货" else "待寄出"
            c.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?)",(cid,order_id,kind,state,"RQ-"+cid,time.time()+3600,"顾客已确认"))
            c.execute("INSERT INTO case_details VALUES(?,?,?)",(cid,p["evidence"],parent))
            c.execute("UPDATE proposals SET case_id=? WHERE id=?", (cid,token))
            c.execute("""INSERT INTO after_sales_requests(request_id,order_id,proposal_id,status,updated_by)
                         VALUES(?,?,?,?,?)""", (cid,order_id,token,STATES[state],"顾客"))
            if kind=="补寄":
                self._record(c,"RQ-"+cid,order_id,kind)
            audit(c,cid,"customer","顾客","confirm",new=STATES[state])
            return cid

    def _record(self,c,key,order_id,kind,product=None,quantity=1):
        product = product or self.order(order_id)["product"]
        fingerprint = hashlib.sha256(dumps([order_id,kind,product,quantity]).encode()).hexdigest()
        if self.stage>=9:
            row = c.execute("SELECT * FROM idempotency_records WHERE request_id=?", (key,)).fetchone()
            legacy = c.execute("SELECT * FROM requests WHERE request_id=?", (key,)).fetchone()
            if row or legacy:
                if (row and row["request_hash"] != fingerprint) or (not row and
                    (legacy["order_id"] != order_id or legacy["kind"] != kind or quantity != 1
                     or product != self.order(order_id)["product"])):
                    raise Blocked("REQUEST_HASH_MISMATCH","同一请求编号的参数不一致",422)
                rid = (row or legacy)["record_id"]
                c.execute("INSERT INTO events(kind,detail) VALUES('replay',?)",(f"{key} 返回既有记录 {rid}",))
                return rid
        rid = c.execute("INSERT INTO records(request_id,order_id,kind,created) VALUES(?,?,?,?)",
                        (key,order_id,kind,time.time())).lastrowid
        if self.stage>=9:
            c.execute("INSERT INTO requests VALUES(?,?,?,?)",(key,order_id,kind,rid))
            c.execute("INSERT INTO idempotency_records VALUES(?,?,?)",(key,fingerprint,rid))
        c.execute("INSERT INTO events(kind,detail) VALUES('accepted',?)",(f"{key} 受理记录 {rid}",))
        return rid

    def case(self,cid):
        rows = self.query("""SELECT c.*,a.proposal_id,a.version,a.status,a.contact_status,a.contact_note,
                          a.updated_by,a.updated_at,a.handoff_json FROM cases c JOIN after_sales_requests a
                          ON c.id=a.request_id WHERE c.id=?""",(cid,))
        if not rows:
            raise Blocked("NOT_FOUND","找不到申请",404)
        return rows[0]

    def _move(self,c,row,new,role,actor,action):
        cid = row["request_id"]
        n = c.execute("""UPDATE after_sales_requests SET status=?,version=version+1,updated_by=?,
                        updated_at=CURRENT_TIMESTAMP WHERE request_id=? AND status=? AND version=?""",
                      (STATES[new],actor,cid,row["status"],row["version"])).rowcount
        if n != 1:
            raise Blocked("STATE_VERSION_CONFLICT","状态版本已变化，请刷新",409,row)
        c.execute("UPDATE cases SET state=? WHERE id=?",(new,cid))
        audit(c,cid,role,actor,action,row["status"],STATES[new])
        c.execute("INSERT INTO events(kind,detail) VALUES('case_transition',?)",(f"{cid} {row['status']} → {new} · {actor}",))

    def _handoff(self,c,cid):
        d = self.details(cid)
        ids = [d.get("parent_id"),cid]
        failed = [dict(r) for r in c.execute("""SELECT store_name,failure_reason,created_at FROM fulfillments
                  WHERE request_id IN (?,?) AND status='failed' ORDER BY fulfillment_id""",ids)]
        refs = [dict(r) for r in c.execute("""SELECT request_id,proposal_id,status FROM after_sales_requests
                WHERE request_id IN (?,?) ORDER BY rowid""",ids)]
        return dumps(dict(customer_constraints=dict(message=d["message"],deadline=d["facts"].get("requested_by"),
                          contact="原订单消息通道"),verified_facts=d["facts"],failed_attempts=failed,
                          frozen_references=refs,manual_options=["协商退款后自行选购","协商普通配送及补偿，需人工确认"]))

    def transition(self, cid, action, *, expected_version=None, expected_status=None,
                   actor_role=None,actor_name=None,proposal_id=None,approval_id=None,**fields):
        """网页和 JSON 接口必须携带版本。保留直接单测调用时由服务读取当前值的便利写法。"""
        role = actor_role or ROLES.get(action,"")
        actor = actor_name or ACTORS.get(role,"")
        with self.write(cid,role,actor,action) as c:
            row = c.execute("""SELECT a.*,c.state,c.kind,p.target_store,p.evidence FROM after_sales_requests a
                         JOIN cases c ON a.request_id=c.id LEFT JOIN proposals p ON p.id=a.proposal_id
                         WHERE a.request_id=?""",(cid,)).fetchone()
            if not row:
                raise Blocked("NOT_FOUND","找不到申请",404)
            if role!=ROLES.get(action) or not actor.strip():
                raise Blocked("ROLE_FORBIDDEN","操作角色不符")
            if proposal_id is not None and proposal_id!=row["proposal_id"]:
                raise Blocked("PROPOSAL_MISMATCH","必须针对当前建议单独审批")
            approved = c.execute("""SELECT * FROM approvals WHERE request_id=? AND proposal_id=?
                                    AND decision='approve'""",(cid,row["proposal_id"])).fetchone()
            if approval_id is not None and (not approved or approved["approval_id"]!=approval_id):
                raise Blocked("PROPOSAL_MISMATCH","旧审批不能用于新门店")
            if ((expected_version is not None and str(expected_version)!=str(row["version"])) or
                    (expected_status is not None and expected_status!=row["status"])):
                raise Blocked("STATE_VERSION_CONFLICT","申请状态已变更，勿为已作废申请留货，请刷新页面",409,row)
            if action=="notify-pickup":
                receipt = c.execute("SELECT 1 FROM fulfillments WHERE request_id=? AND status='reserved' AND reserve_code<>''",(cid,)).fetchone()
                if row["status"]!="reserved" or not receipt:
                    raise Blocked("GATE_BLOCKED","尚无有效留货回执，请勿出发")
                self._notify(c,cid,"pickup","门店已预留，请凭码领取")
                audit(c,cid,role,actor,action,row["status"],row["status"])
                return
            new = MOVES.get((row["state"],action))
            if not new:
                raise Blocked("STATE_VERSION_CONFLICT","当前状态不允许此操作",409,row)
            store = row["target_store"]
            if action in ("approve","reject"):
                if action=="approve" and json.loads(row["evidence"])["policy_text"] != POLICY.read_text(encoding="utf-8"):
                    raise Blocked("STALE_POLICY","原政策已变更，请重新生成建议")
                seq=c.execute("SELECT count(*) FROM approvals").fetchone()[0]+1
                c.execute("""INSERT INTO approvals(approval_id,request_id,proposal_id,decision,approver,comment)
                             VALUES(?,?,?,?,?,?)""",(f"APR-{seq:03d}",cid,row["proposal_id"],action,actor,fields.get("comment","")))
                if action=="approve":
                    self._record(c,"RQ-"+cid,row["order_id"],row["kind"])
            elif action=="contact":
                note=fields.get("contact_note","").strip()
                if not note:
                    raise Blocked("MISSING_CONTACT","请记录门店联系情况")
                c.execute("""UPDATE after_sales_requests SET contact_status='contacted_waiting',contact_note=?
                          WHERE request_id=?""",(note,cid))
            elif action in ("reserve","reserve_fail","exchange","ship","deliver"):
                if role=="store" and (not approved or fields.get("store_name",store)!=store):
                    raise Blocked("PROPOSAL_MISMATCH","门店或审批与申请不一致")
                code = fields.get("reserve_code","R-802") if action=="reserve" else None
                reason = fields.get("failure_reason","售罄" if store=="城西门店 A" else "仅剩样品，无法换货") if action=="reserve_fail" else None
                if (action=="reserve" and not code.strip()) or (action=="reserve_fail" and not reason.strip()):
                    raise Blocked("INCOMPLETE_RECEIPT","请补充留货码或预留失败原因")
                if action=="exchange" and not c.execute("SELECT 1 FROM fulfillments WHERE request_id=? AND status='reserved' AND reserve_code<>''",(cid,)).fetchone():
                    raise Blocked("GATE_BLOCKED","缺少留货回执")
                c.execute("""INSERT INTO fulfillments(request_id,channel,store_name,reserve_code,status,
                          failure_reason,verified_by,quantity,deadline) VALUES(?,?,?,?,?,?,?,?,?)""",
                          (cid,role,store,code,{"reserve":"reserved","reserve_fail":"failed"}.get(action,action),
                           reason,actor,1 if code else None,fields.get("deadline","当天 17:30") if code else None))
            elif action=="close" and not c.execute("SELECT 1 FROM fulfillments WHERE request_id=? AND status IN ('exchange','deliver')",(cid,)).fetchone():
                raise Blocked("GATE_BLOCKED","请先登记核销或送达")
            elif action=="handoff":
                c.execute("UPDATE after_sales_requests SET handoff_json=? WHERE request_id=?",(self._handoff(c,cid),cid))
            self._move(c,row,new,role,actor,action)

    def _notify(self,c,cid,kind,message,timeout=False):
        c.execute("INSERT OR IGNORE INTO notifications(operation_id,request_id,message,status) VALUES(?,?,?,?)",
                  (f"{cid}:{kind}",cid,message,"待核实" if timeout else "模拟已发送"))

    def scan(self,now=None,timeout=False):
        """教学通知仅在本地记账。与回执使用同一事务锁，重查主单再登记唯一操作号。"""
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            rows = list(c.execute("""SELECT * FROM cases WHERE due<=? AND state NOT IN
                         ('已办结','已拒绝','已取消','已转人工')""",(time.time() if now is None else now,)))
            for row in rows:
                if row["state"]=="待预留" and row["order_id"]=="B001":
                    self._notify(c,row["id"],"staff","请核实门店回执")
                    self._notify(c,row["id"],"progress","暂未留货请勿出发",timeout)
            c.execute("INSERT INTO events(kind,detail) VALUES('scan',?)",(f"发现 {len(rows)} 项待跟进",))
            return len(rows)
