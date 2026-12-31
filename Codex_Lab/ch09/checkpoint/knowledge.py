"""正式知识只读查询、候选资料与受控发布；标识明确的教学确认单。"""
from pathlib import Path
import hashlib,json
from errors import RuleError

DOCS=Path(__file__).resolve().parent/"docs"
SOURCES={"S01":("S01.md","S01.json"),"S02":("K04.md","K04.json")}
FIELDS=("product","batch","part","result","evidence")
EXPECTED={"S01":{"教学配件确认单 K01","教学配件确认单 K02","教学配件确认单 K03"},
          "S02":{"教学配件确认单 K04"}}

def version(conn):
    return int(conn.execute("SELECT value FROM meta WHERE key='knowledge_version'").fetchone()[0])

def lookup(conn, product, batch, part):
    v=version(conn)
    row=conn.execute("SELECT result,evidence,version FROM knowledge WHERE product=? AND batch=? AND part=?",(product,batch,part)).fetchone()
    missing=[k for k,val in (("product",product),("batch",batch),("part",part)) if not val]
    if not row:
        return {"product":product,"batch":batch,"part":part,"result":"待核实","result_code":"needs_verification",
                "evidence":"尚无经过确认的记录" if not missing else "缺少型号、批次或配件标识，请核对杯底钢印",
                "evidence_id":None,"missing_fields":missing,"record_version":None,"version":v,"knowledge_version":v}
    return {"product":product,"batch":batch,"part":part,**dict(row),"knowledge_version":v,
            "result_code":"compatible" if row["result"]=="适配" else "incompatible",
            "evidence_id":row["evidence"].split()[-1],"record_version":row["version"],"missing_fields":[]}


def shared_lookup(conn,product,batch,part):
    """表 10-5 对外契约。保留原界面的中文字段供早期调用方使用。"""
    row=lookup(conn,product,batch,part)
    return {**row,"result":row["result_code"],"evidence":row["evidence_id"]}


def candidates(conn, product, batch):
    return [lookup(conn,product,batch,p) for p in ("G1","G2")]

def get_batch(conn,source_id):
    row=conn.execute("SELECT * FROM knowledge_batches WHERE source_id=?",(source_id,)).fetchone()
    if not row:raise RuleError("请先准备候选知识")
    return dict(row)

def prepare(conn,source_id):
    if source_id not in SOURCES:raise RuleError("不支持的确认单")
    existing=conn.execute("SELECT * FROM knowledge_batches WHERE source_id=?",(source_id,)).fetchone()
    if existing:return dict(existing)
    source,extract=SOURCES[source_id]
    try:
        raw=(DOCS/source).read_bytes()
        rows=json.loads((DOCS/extract).read_text(encoding="utf-8"))
        raw_text=raw.decode("utf-8")
    except (OSError,ValueError) as ex:
        raise RuleError("无法取得原始确认单或结构化候选，请核对资料路径与内容") from ex
    if (not isinstance(rows,list) or not rows or any(not isinstance(r,dict) or set(r)!=set(FIELDS) or
        any(not isinstance(r[k],str) or not r[k].strip() for k in FIELDS) or
        r["result"] not in ("适配","不适配") for r in rows) or
        {r["evidence"] for r in rows}!=EXPECTED[source_id] or len(rows)!=len(EXPECTED[source_id]) or
        len({tuple(r[k] for k in FIELDS[:3]) for r in rows})!=len(rows)):
        raise RuleError("候选记录格式、编号或组合重复，请核对提取结果")
    conn.execute("INSERT INTO knowledge_batches(source_id,source_text,source_sha,rows_json,status) VALUES(?,?,?,?,'待审核')",
                 (source_id,raw_text,hashlib.sha256(raw).hexdigest(),json.dumps(rows,ensure_ascii=False)))
    return get_batch(conn,source_id)

def review(conn,source_id):
    batch=get_batch(conn,source_id)
    if batch["status"]=="待审核":
        conn.execute("UPDATE knowledge_batches SET status='已审核',reviewed=CURRENT_TIMESTAMP WHERE source_id=?",(source_id,))
    return get_batch(conn,source_id)

def preview(conn,source_id):
    """只显示候选组合的差异；未发布候选不参与正式业务查询。"""
    batch=get_batch(conn,source_id)
    return [{**r,"before":lookup(conn,r["product"],r["batch"],r["part"])["result"]} for r in json.loads(batch["rows_json"])]

def publish(conn,source_id):
    batch=get_batch(conn,source_id)
    if batch["status"]=="已发布":return version(conn)
    if batch["status"]!="已审核":raise RuleError("候选知识尚未审核，不能发布")
    if source_id=="S02" and not conn.execute("SELECT 1 FROM knowledge WHERE evidence='教学配件确认单 K03'").fetchone():
        raise RuleError("请先完成初始知识的发布")
    pending=[]
    for r in json.loads(batch["rows_json"]):
        old=conn.execute("SELECT result,evidence FROM knowledge WHERE product=? AND batch=? AND part=?",
                         tuple(r[k] for k in FIELDS[:3])).fetchone()
        if old:
            if old["result"]!=r["result"] or old["evidence"]!=r["evidence"]:
                raise RuleError("候选与正式知识冲突，需另行核实修订，不能直接覆盖")
        else:pending.append(r)
    v=version(conn)
    if pending:
        v+=1
        for r in pending:
            conn.execute("INSERT INTO knowledge(product,batch,part,result,evidence,version) VALUES(?,?,?,?,?,?)",(*[r[k] for k in FIELDS],v))
        conn.execute("UPDATE meta SET value=? WHERE key='knowledge_version'",(str(v),))
        conn.execute("INSERT INTO events(kind,detail) VALUES('knowledge_publish',?)",(source_id+" 已审核；发布版本 "+str(v),))
    conn.execute("UPDATE knowledge_batches SET status='已发布',published_version=? WHERE source_id=?",(v,source_id))
    return v


# 只读访问器可独立用于其他应用；不需要售后业务数据库。
from contextlib import contextmanager
import sqlite3
@contextmanager
def connection(path,readonly=False):
    path=Path(path).resolve()
    c=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=15) if readonly else sqlite3.connect(path,timeout=15)
    c.row_factory=sqlite3.Row
    try:
        yield c
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:c.close()

def init(c):
    c.executescript("""
    CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS knowledge(product TEXT,batch TEXT,part TEXT,result TEXT,evidence TEXT,version INTEGER,PRIMARY KEY(product,batch,part));
    CREATE TABLE IF NOT EXISTS knowledge_batches(source_id TEXT PRIMARY KEY,source_text TEXT NOT NULL,source_sha TEXT NOT NULL,rows_json TEXT NOT NULL,status TEXT NOT NULL,reviewed TEXT,published_version INTEGER);
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT,detail TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
    INSERT OR IGNORE INTO meta VALUES('knowledge_version','0');
    UPDATE meta SET value='0' WHERE key='knowledge_version' AND value='1' AND NOT EXISTS(SELECT 1 FROM knowledge);
    """)

class CatalogReader:
    stage=10
    def __init__(self,path):
        self.path=Path(path).resolve()
        with connection(self.path,True) as c:
            assert version(c)>=1, "请先提取已发布的正式知识"
    def compat(self,product,batch,part):
        with connection(self.path,True) as c:return lookup(c,product,batch,part)
    def candidates(self,product,batch):
        with connection(self.path,True) as c:return candidates(c,product,batch)
