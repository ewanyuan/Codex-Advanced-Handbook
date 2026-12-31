"""第9章至第10章的实际 HTTP 连续验收（标准库、离线、独立临时数据）。"""
import os,hashlib,contextlib,json,sqlite3,subprocess,sys,tempfile,time,socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parent.parent

class Forms(HTMLParser):
    def __init__(self,html):
        super().__init__();self.forms=[];self.current=None;self.in_button=False;self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="form":self.current=[a.get("action"),{},""]
        elif self.current and tag=="input" and a.get("type")=="hidden":self.current[1][a["name"]]=a.get("value","")
        elif self.current and tag=="button":self.in_button=True
    def handle_data(self,data):
        if self.current and self.in_button:self.current[2]+=data
    def handle_endtag(self,tag):
        if tag=="button":self.in_button=False
        elif tag=="form" and self.current:self.forms.append(self.current);self.current=None

@contextlib.contextmanager
def serve(n,db,app="customer",catalog=None):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    cmd=[sys.executable,"run.py","--stage",str(n),"--app",app,"--port",str(port),"--offline"]
    if db is not None:cmd+=["--db",str(db)]
    if catalog is not None:cmd+=["--knowledge-db",str(catalog)]
    proc=subprocess.Popen(cmd,cwd=ROOT/f"ch{n:02}/checkpoint",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    def req(path="/",data=None,status=200):
        try:
            with urlopen(Request(f"http://127.0.0.1:{port}"+path,data=urlencode(data).encode() if data is not None else None),timeout=4) as r:
                assert r.status==status
                return r.read().decode()
        except HTTPError as ex:
            assert ex.code==status,(ex.code,status)
            return ex.read().decode()
    def act(page,label,status=200,**extras):
        if page.startswith("/"):page=req(page)
        path,fields,_=next(f for f in Forms(page).forms if f[2]==label)
        return req(path,{**fields,**extras},status)
    try:
        for _ in range(120):
            if proc.poll() is not None:raise RuntimeError("服务启动失败")
            try:
                page=req();assert "规则模拟（不调用模型）" in page;break
            except OSError:time.sleep(.05)
        else:raise RuntimeError("服务启动超时")
        yield req,act
    finally:
        proc.terminate();proc.wait(timeout=5)

def rows(db,sql,args=()):
    with contextlib.closing(sqlite3.connect(db)) as c:return c.execute(sql,args).fetchall()

def backup(src,dst):
    with contextlib.closing(sqlite3.connect(src)) as a,contextlib.closing(sqlite3.connect(dst)) as b:a.backup(b)
def version(db):return int(rows(db,"SELECT value FROM meta WHERE key='knowledge_version'")[0][0])
def snap(db):
    return {t:rows(db,"SELECT * FROM "+t) for t in ("cases","requests","records","case_details","proposals","knowledge_feedback")}
def post_direct(req,path,**values):
    csrf=Forms(req()).forms[0][1]["csrf"]
    return req(path,{"csrf":csrf,**values},status=400)
def note(label,**evidence):
    print(json.dumps({"check":label,**evidence},ensure_ascii=False),flush=True)

# The SQLite context manager commits transactions but does not close the file on Windows.
if not __debug__:
    raise SystemExit("请取消 Python -O 优化，让验收断言正常执行。")
if hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
with tempfile.TemporaryDirectory() as d:
    base=Path(d)/"ch9.db";db=Path(d)/"business.db";cat=Path(d)/"catalog.db";rehearsal=Path(d)/"rehearsal.db"
    question="我的C500水杯能不能使用G2杯盖？"
    with serve(9,base) as (req,act):
        a=act("/","向客服咨询",order="B001",message="杯子坏了，周六要出门")
        assert "待审批" in act(a,"确认提交换货")
        assert "待预留" in act("/admin","批准换货")
        act("/monitor","将检查时间设为已到达")
        assert "本次检查发现 1 项待跟进事项" in act("/monitor","运行一次待办检查")
        a=act("/knowledge","准备 S01（K01–K03） 候选")
        assert "待审核" in a and "K02" in a
        assert "尚未审核" in post_direct(req,"/publish",source="S01")
        a=act(a,"核对原始确认单，审核通过 S01（K01–K03）")
        assert version(base)==0
        act(a,"发布 S01（K01–K03）")
        assert version(base)==1
        assert "G2：不适配；依据：教学配件确认单 K02" in act("/","向客服咨询",order="A001",message=question)
        assert "G2：适配；依据：教学配件确认单 K03" in act("/","向客服咨询",order="B001",message=question)
        v1=rows(base,"SELECT * FROM knowledge ORDER BY batch,part")
        assert rows(base,"SELECT order_id,state FROM cases")==[("B001","待预留")]
        assert rows(base,"SELECT COUNT(*) FROM records")==[(1,)]
        note("CH09-LAB-004 已有正式知识",formal=v1,case=rows(base,"SELECT order_id,state FROM cases"),business_records=rows(base,"SELECT count(*) FROM records")[0][0])
    before_scan=hashlib.sha256(base.read_bytes()).digest()
    scan=subprocess.check_output([sys.executable,"scan_once.py","--db",str(base)],
                                 cwd=ROOT/"ch09/checkpoint",encoding="utf-8",
                                 env={**os.environ,"PYTHONIOENCODING":"utf-8"})
    pending=json.loads(scan)
    assert len(pending)==1 and "B001" in scan
    assert hashlib.sha256(base.read_bytes()).digest()==before_scan, "只读巡检改变了第九章数据库"
    note("第九章只读巡检",order="B001",count=len(pending),database_unchanged=True)
    snapshot=snap(base);source_sha=hashlib.sha256(base.read_bytes()).hexdigest()
    cmd=[sys.executable,"extract_assets.py","--source",str(base),"--business-db",str(db),"--knowledge-db",str(cat)]
    r=json.loads(subprocess.check_output(cmd,cwd=ROOT/"ch10/checkpoint",text=True,encoding="utf-8",env={**os.environ,"PYTHONIOENCODING":"utf-8"}))
    assert r["records"]==3 and version(cat)==1 and rows(cat,"SELECT * FROM knowledge ORDER BY batch,part")==v1
    assert rows(cat,"SELECT * FROM knowledge_batches")==rows(base,"SELECT * FROM knowledge_batches")
    assert not rows(db,"SELECT name FROM sqlite_master WHERE name IN ('knowledge','knowledge_batches')")
    assert not rows(cat,"SELECT name FROM sqlite_master WHERE name IN ('cases','records','requests','proposals','knowledge_feedback')")
    assert snap(db)==snapshot
    note("CH10-LAB-001 提取已发布资产",records=r["records"],version=1,source_record_and_review_preserved=True,business_unchanged=True,catalog_tables=rows(cat,"SELECT name FROM sqlite_master WHERE type='table'"))
    with serve(10,db,catalog=cat) as (req,act):
        assert "待预留" in req("/monitor")
        assert "G2：不适配；依据：教学配件确认单 K02" in act("/","向客服咨询",order="A001",message=question)
        assert "G2：适配；依据：教学配件确认单 K03" in act("/","向客服咨询",order="B001",message=question)
        assert snap(db)==snapshot
        note("CH10-LAB-002 原应用切换共享库回归",A_G2="不适配 K02",B_G2="适配 K03",version=1)
    with serve(10,db,catalog=cat) as (req,act),serve(10,None,"advisor",cat) as (aq,aa):
        assert "K03" in aa("/","咨询商品助手",product="C500",batch="B",message="G2杯盖可以使用吗？")
        assert "K02" in aa("/","查询兼容性",product="C500",batch="A",part="G2")
        assert "K03" in act("/","查询兼容性",product="C500",batch="B",part="G2")
        assert version(cat)==1 and snap(db)==snapshot
        note("CH10-LAB-003 新应用复用既有知识",customer="B/G2 适配 K03",advisor="B/G2 适配 K03；无订单输入",version=1)
        assert aq("/knowledge",status=404)
        for route in ("/publish","/confirm","/admin-action","/review-knowledge","/prepare-knowledge"):
            assert "无售后办理权限" in post_direct(aq,route,source="S02")
        a=act("/knowledge","准备 S02（K04） 候选")
        assert "待审核" in a and "K04" in a
        assert "尚未审核" in post_direct(req,"/publish",source="S02")
        act(a,"核对原始确认单，审核通过 S02（K04）")
        assert version(cat)==1
        backup(cat,rehearsal);practice=Path(d)/"practice.db";backup(db,practice)
        with serve(10,practice,catalog=rehearsal) as (rq,ra):
            ra("/knowledge","发布 S02（K04）")
            assert version(rehearsal)==2
            for b,p,result,evidence in (("A","G1","适配","K01"),("A","G2","不适配","K02"),("B","G2","适配","K03"),("B","G1","适配","K04")):
                a=ra("/","查询兼容性",product="C500",batch=b,part=p)
                assert "<b>"+result+"</b>" in a and evidence in a
            assert "待核实" in ra("/","查询兼容性",product="C500",batch="",part="G2")
        assert version(cat)==1
        note("CH10-LAB-004 发布预演",preview_version=2,main_version=1,old_three_unchanged=True,unknown_batch_pending=True)
        act("/knowledge","发布 S02（K04）")
        assert version(cat)==2
        a=act("/","查询兼容性",product="C500",batch="B",part="G1")
        b=aa("/","咨询商品助手",product="C500",batch="B",message="G1杯盖可以使用吗？")
        assert "<b>适配</b>" in a and "K04" in a and "K04" in b and "已核实可以使用：G1、G2" in b
        act("/knowledge","发布 S02（K04）")
        assert version(cat)==2 and rows(cat,"SELECT * FROM knowledge WHERE version=1 ORDER BY batch,part")==v1
        assert "请先确认" in aa("/","咨询商品助手",product="C500",batch="",message="买个杯盖")
        assert "请前往售后客服" in aa("/","咨询商品助手",product="C500",batch="B",message="我要免费补寄")
        assert snap(db)==snapshot
        note("CH10-LAB-005 一次发布，两应用复用",customer="适配 K04 v2",advisor="G1、G2均适配；G1依据K04",repeat_version=2,denied_advisor_routes=5,existing_business="B001 待预留")
        cmd=[sys.executable,"query_knowledge.py","--db",str(cat),"--product","C500","--batch","B","--part","G1"]
        r=json.loads(subprocess.check_output(cmd,cwd=ROOT/"ch10/checkpoint",text=True,encoding="utf-8",env={**os.environ,"PYTHONIOENCODING":"utf-8"}))
        assert r["result"]=="适配" and r["evidence"].endswith("K04") and r["knowledge_version"]==2
        note("只读查询命令",result=r)
    assert hashlib.sha256(base.read_bytes()).hexdigest()==source_sha and snap(base)==snapshot and version(base)==1
    with serve(10,db,catalog=cat) as (req,act):
        assert version(cat)==2 and "K04" in act("/","查询兼容性",product="C500",batch="B",part="G1")
        assert "待预留" in req("/monitor")
    note("重启与基线保护",base_version=1,new_version=2,original_sha_unchanged=True)

    note("第九至十章联合验收",result="PASS")
