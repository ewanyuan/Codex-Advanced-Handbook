"""Offline acceptance for CH04-005/007/013/014. Never calls a model."""
import json, sys, tempfile, threading, time, unittest, subprocess
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parent.parent
LAB=ROOT/"ch04"/"独立实验"
for d in ("02_净销售额API","05_软件调用Codex","06_REA教学程序"):sys.path.insert(0,str(LAB/d))
import compare_modes as cm, skill_trials as st, project_manager as pm, sample_lab as sl
from codex_runner import launch
class Experiments(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def test_05_three_modes(self):
        for g in "ABC":
            r=cm.run(g,"无模型",cm.fixture(g),self.root/g,"离线协议测试")
            self.assertTrue(r["通过"]);self.assertEqual(r["底层查询次数"],20);self.assertEqual(r["覆盖部门"],20)
            self.assertEqual(r["程序内工具次数"],20 if g=="C" else 0)
            self.assertEqual(r["模型直接工具次数"],{"A":20,"B":1,"C":0}[g])
            self.assertEqual(sorted(x["department"] for x in r["最终结果"]["anomalies"]),["D02","D04","D07","D10","D18"])
    def test_05_reject_incomplete(self):
        r=cm.run("C","无模型",lambda p:{"status":"incomplete","incomplete_details":{"reason":"fixture"}},self.root/"incomplete","离线协议测试")
        self.assertFalse(r["通过"]);self.assertIn("未完成",r["错误"])
    def test_05_reject_wrong_caller(self):
        r=cm.run("C","无模型",cm.fixture("A"),self.root/"wrong","离线协议测试")
        self.assertFalse(r["通过"]);self.assertIn("关联",r["错误"])
    def test_07_native_program(self):
        root=self.root/"sample";sl.prepare(root);self.assertTrue(sl.verify(root))
        r=json.loads((root/"verification.json").read_text(encoding="utf-8"));self.assertEqual(len(r["测试"]),10)
    def test_013_six_isolated_projects(self):
        root=st.prepare(self.root/"cases")
        skill_hashes=[]
        for case in st.CASES:
            p=root/case/"project";self.assertTrue(p.is_dir())
            skill=p/".agents/skills/software-delivery/SKILL.md";skill_hashes.append(skill.read_bytes())
            self.assertNotIn("software-delivery",(root/case/"task.txt").read_text(encoding="utf-8"))
            self.assertNotIn("应使用",(root/case/"task.txt").read_text(encoding="utf-8"))
            self.assertEqual(st.file_hashes(p),json.loads((root/case/"before.json").read_text(encoding="utf-8")))
        self.assertTrue(all(x==skill_hashes[0] for x in skill_hashes))
        for case in ("P1","P2","P3"):self.assertTrue(st.accept(case,root/case/"project").startswith("未通过"))
        # Controlled reference patches, not model-generated work or shipped solutions.
        p=root/"P1/project/duplicate_check.py"
        p.write_text('''"""Fixture-only corrected implementation."""
import sys,hashlib,json
from pathlib import Path
groups={}
for f in Path(sys.argv[1]).iterdir():
    if f.is_file():groups.setdefault(hashlib.sha256(f.read_bytes()).hexdigest(),[]).append(f.name)
print(json.dumps({"duplicates":[sorted(v) for v in groups.values() if len(v)>1]}))
''',encoding="utf-8")
        (root/"P2/project/booking.py").write_text("def conflicts(a,b,c,d):return a<d and c<b\n",encoding="utf-8")
        (root/"P3/project/inventory.py").write_text('''import csv,json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--input",type=Path);p.add_argument("--export",type=Path);a=p.parse_args()
r=json.loads(a.input.read_text(encoding="utf-8"))
if a.export:
    with a.export.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["id","name","quantity"]);w.writeheader();w.writerows(r)
else:print(json.dumps(r))
''',encoding="utf-8")
        for case in ("P1","P2","P3"):self.assertEqual(st.accept(case,root/case/"project"),"通过")
        # Logs without provider evidence must never be classified as a negative success.
        self.assertIn("无法核实",st.skill_evidence(root/"missing.jsonl")[0])
    def fixture_runner(self,kind):
        def run(project,out,prompt,schema=None,model=None,timeout=1):
            result={"summary":"仅测试夹具：人工验收缺失、回退未确认","evidence":["fixture: "+name for name in pm.SOURCE_NAMES],"unknowns":["fixture: 人工验收和回退方案"]}
            if kind=="valid":
                code=f"import pathlib,json;print(json.dumps({{'type':'turn.started'}}));print(json.dumps({{'type':'turn.completed'}}));pathlib.Path({str(out/'report.json')!r}).write_text({json.dumps(result,ensure_ascii=False)!r},encoding='utf-8')"
            elif kind in ("noevent","failed_event","command","missing_evidence"):
                event={"noevent":"","failed_event":json.dumps({"type":"turn.failed"}),"command":json.dumps({"type":"item.completed","item":{"type":"command_execution","status":"failed"}}),"missing_evidence":json.dumps({"type":"turn.started"})+"\n"+json.dumps({"type":"turn.completed"})}[kind]
                r=result.copy()
                if kind=="missing_evidence":r["evidence"]=["fixture: delivery.md"]
                code=f"import pathlib;print({event!r});pathlib.Path({str(out/'report.json')!r}).write_text({json.dumps(r,ensure_ascii=False)!r},encoding='utf-8')"
            elif kind=="invalid":code=f"import pathlib;pathlib.Path({str(out/'report.json')!r}).write_text('{{}}')"
            elif kind=="missing":code="pass"
            elif kind=="nonzero":code="import sys;sys.exit(7)"
            else:code="import time;time.sleep(8)"
            return launch(project,out,prompt,schema=schema,timeout=0.35 if kind=="timeout" else 8,command=[sys.executable,"-c",code])
        return run
    def test_014_http_and_process(self):
        c=pm.Controller(self.root/"jobs",runner=self.fixture_runner("valid"))
        srv=pm.server(0,c);th=threading.Thread(target=srv.serve_forever,daemon=True);th.start()
        try:
            url=f"http://127.0.0.1:{srv.server_port}"
            with urlopen(url+"/",timeout=3) as f:self.assertIn("生成项目检查报告",f.read().decode())
            req=Request(url+"/api/start",data=b"{}",headers={"Origin":url,"Content-Type":"application/json"},method="POST")
            with urlopen(req,timeout=3) as f:self.assertEqual(f.status,202)
            for _ in range(100):
                with urlopen(url+"/api/status",timeout=3) as f:r=json.load(f)
                if r["state"]!="running":break
                time.sleep(.04)
            self.assertEqual(r["state"],"completed");self.assertTrue(r["项目文件未改变"])
            self.assertEqual(r["读取的教学文件"],list(pm.SOURCE_NAMES)); self.assertTrue((c.out/"input_snapshot.json").is_file()); self.assertIn("仅测试夹具",r["report"]["summary"]);self.assertIn("turn.completed",r["events"])
            bad=Request(url+"/api/start",data=b"{}",headers={"Origin":"https://example.invalid"},method="POST")
            with self.assertRaises(HTTPError) as e:urlopen(bad,timeout=3)
            self.assertEqual(e.exception.code,403)
        finally:srv.shutdown();srv.server_close();th.join()
    def test_014_failure_branches(self):
        for kind,expected in [("invalid","failed"),("missing","failed"),("nonzero","failed"),("timeout","timeout"),("noevent","failed"),("failed_event","failed"),("command","failed"),("missing_evidence","failed")]:
            p=self.root/kind;p.mkdir()
            r=pm.run_job(p,4,runner=self.fixture_runner(kind));self.assertEqual(r["state"],expected);self.assertTrue(r["项目文件未改变"])
            self.assertNotIn("report",r)
if __name__=="__main__":unittest.main(verbosity=2)
