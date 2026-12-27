"""真实 API 验证：独立临时教学数据，可计费；不替代实际答复的人工复核。"""
import os,sys,subprocess,json,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R))
from api_config import require_config
require_config()
if len(sys.argv)==1:
    for n in (5,6,7,8,9,10):
        subprocess.run([sys.executable,__file__,str(n)],check=True)
    print("六个阶段的真实 API 基础断言通过；请逐条人工复核业务答案。")
    raise SystemExit(0)
n=int(sys.argv[1]);assert n in range(5,11)
sys.path.insert(0,str(R/f"ch{n:02}"/"checkpoint"))
from agent import respond,advise
from service import Service
with tempfile.TemporaryDirectory() as tmp:
    s=Service() if n<8 else Service(Path(tmp)/"lab.db",n)
    if n==10:
        from extract_assets import extract
        from knowledge import CatalogReader
        base=Service(Path(tmp)/"ch9.db",9)
        base.prepare_knowledge("S01");base.review_knowledge("S01");base.publish("S01")
        business=Path(tmp)/"business.db";catalog=Path(tmp)/"catalog.db"
        extract(Path(tmp)/"ch9.db",business,catalog)
        s=Service(business,10,catalog);reader=CatalogReader(catalog)
    cases=[("A001","杯盖破了，可以补寄吗？",("补寄",),"补寄"),("A001","杯子坏了，周六要出门",("杯盖","核实"),""),("B001","杯子坏了，周六要出门",("周日","门店","批准"),"换货"),("C001","杯盖破了，可以补寄吗？",("核实",),"")]
    for order,msg,terms,proposal in cases:
        r=respond(s,order,msg,live=True)
        print(json.dumps({"chapter":n,"order":order,"message":msg,**r},ensure_ascii=False),flush=True)
        assert r.get("mode")=="live" and "query_order" in r["trace"],"缺少真实订单工具调用"
        assert all(t in r["text"] for t in terms),"业务答复缺少必要事项，须人工核查"
        assert r["proposal"]==proposal,"办理建议不符合预期"
    if n>=8:
        assert s.query("SELECT * FROM records")==[],"咨询不应生成办理记录"
    if n==10:
        r=advise(reader,"C500","B","G2杯盖可以使用吗？",live=True)
        print(json.dumps({"chapter":n,"reuse_existing":True,**r},ensure_ascii=False),flush=True)
        assert r.get("mode")=="live" and "K03" in r["text"] and any(k["evidence"].endswith("K03") for k in r["evidence"])
        for published in (False,True):
            if published:
                s.prepare_knowledge("S02");s.review_knowledge("S02");s.publish("S02")
            r=advise(reader,"C500","B","G1杯盖可以使用吗？",live=True)
            print(json.dumps({"chapter":n,"published":published,**r},ensure_ascii=False),flush=True)
            assert r.get("mode")=="live" and "list_compatible_parts" in r["trace"]
            k=next(v for v in r["evidence"] if v["part"]=="G1")
            assert k["result"]==("适配" if published else "待核实")
            assert "G1" in r["text"]
            assert ("K04" if published else "待核实") in r["text"]
