"""Actual local HTTP/process/configuration tests. All credentials and responses are fake.
The fixture is never enabled by an option or environment variable in the production code.
"""
import json
import os
from pathlib import Path
import subprocess
import re
import socket
import time
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import urlencode
from urllib.request import urlopen, Request

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import api_config as cfg
import configure_api

FAKE = "test-only-not-an-api-key"
MODEL = "fixture-text-tools"


class FakeVault:
    def __init__(self, path):
        self.path = path

    def get_password(self, service, account):
        return self._all().get(account)

    def _all(self):
        return json.loads(self.path.read_text()) if self.path.exists() else {}

    def set_password(self, service, account, password):
        assert password == FAKE or password == FAKE + "-new"
        values = self._all()
        values[account] = password
        self.path.write_text(json.dumps(values))

    def delete_password(self, service, account):
        values = self._all()
        values.pop(account, None)
        self.path.write_text(json.dumps(values))


def response_text(s):
    return {"status": "completed", "output": [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": s}]}]}


def call(name, args=None, i=1):
    return {"type": "function_call", "name": name, "call_id": "fixture-" + str(i), "arguments": json.dumps(args or {})}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, value, code=200, retry=None):
        data = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        if retry is not None:
            self.send_header("Retry-After", retry)
        self.end_headers()
        self.wfile.write(data)

    def reply_429(self):
        code = self.path.rsplit("/", 1)[-1]
        if code == "invalid":
            return self.reply(b"not json", 429)
        if code == "missing":
            return self.reply({}, 429)
        if code == "unknown":
            return self.reply({"error": {"code": FAKE, "message": FAKE}}, 429)
        if code == "quota_type":
            return self.reply({"error": {"type": "insufficient_quota", "message": FAKE}}, 429)
        return self.reply({"error": {"code": code, "message": FAKE}}, 429,
                          retry="12" if code == "rate_limit_exceeded" else None)

    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer " + FAKE:
            return self.reply({"error": "intentionally not logged"}, 401)
        if self.path.startswith("/v1/test-429/"):
            return self.reply_429()
        if self.path == "/v1/models":
            return self.reply({"data": [{"id": "fixture-other"}], "has_more": True, "last_id": "fixture-other"})
        if self.path == "/v1/models?after=fixture-other":
            return self.reply({"data": [{"id": MODEL}], "has_more": False})
        return self.reply({}, 404)

    def do_POST(self):
        if self.headers.get("Authorization") != "Bearer " + FAKE:
            return self.reply({}, 401)
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.startswith("/v1/test-429/"):
            return self.reply_429()
        if self.path == "/v1/responses" and p.get("model") == "fixture-other":
            return self.reply({"error": {"code": "credit_balance_exhausted", "message": FAKE}}, 429)
        if self.path != "/v1/responses" or p.get("model") != MODEL or p.get("store") is not False:
            return self.reply({}, 400)
        inp = p["input"]
        tools = {t.get("name") for t in p.get("tools", [])}
        outputs = [x for x in inp if x.get("type") == "function_call_output"]
        if "api_setup_check" in tools:
            if not outputs:
                return self.reply({"status": "completed", "output": [call("api_setup_check")]})
            assert json.loads(outputs[0]["output"]) == {"ok": True}
            return self.reply(response_text("OK (fixture)"))
        if "query_order" in tools:
            if not outputs:
                return self.reply({"status": "completed", "output": [call("query_order")]})
            order = json.loads(outputs[0]["output"])
            msg = inp[0]["content"]
            kind = "补寄" if order["id"] == "A001" and "杯盖" in msg else "换货" if order["id"] == "B001" else ""
            if kind and len(outputs) == 1:
                return self.reply({"status": "completed", "output": [call("propose_action", {"kind": kind}, 2)]})
            if kind:
                assert kind in outputs[1]["output"]
            answers = {"A001": "杯盖破损，建议补寄，请核实配送时效。", "B001": "周日预计送达，门店库存2件，建议换货，须批准。", "C001": "资格及破损待核实。"}
            return self.reply(response_text(answers[order["id"]]))
        if "list_compatible_parts" in tools:
            if not outputs:
                return self.reply({"status": "completed", "output": [call("list_compatible_parts")]})
            part = "G2" if "G2" in inp[0]["content"] else "G1"
            k = next(x for x in json.loads(outputs[0]["output"]) if x["part"] == part)
            return self.reply(response_text(part + "：" + k["result"] + "，" + str(k["evidence"])))
        if "calculate_net_sales" in tools:
            if outputs:
                return self.reply(response_text(outputs[0]["output"]))
            prompt = inp[0]["content"]
            values = {"销售100元，退货10元，计算净额": (10000,1000), "销售2.5万元，退货1200元，计算净额": (2500000,120000), "退货20元，销售300元，计算净额": (30000,2000)}
            if prompt not in values:
                return self.reply(response_text("请核实或查询缺少的数据"))
            a,b=values[prompt]
            return self.reply({"status":"completed","output":[call("calculate_net_sales",{"sales_cents":a,"returns_cents":b})]})
        if "get_department" in tools or "analyze_departments" in tools:
            import compare_modes
            group = "B" if "analyze_departments" in tools else "C" if any(t["type"]=="programmatic_tool_calling" for t in p["tools"]) else "A"
            return self.reply(compare_modes.fixture(group)(p))
        return self.reply({}, 400)


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/v1"
        sys.path.insert(0, str(ROOT / "ch04/独立实验/02_净销售额API"))

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.vault = FakeVault(self.path / "FAKE-vault.json")
        self.config = self.path / "user" / "api.json"
        for p in [patch.object(cfg, "CONFIG", self.config), patch.object(cfg, "_native_backend", return_value=self.vault),
                  patch.object(configure_api, "_native_backend", return_value=self.vault), patch.object(cfg, "API_BASE", self.url),
                  patch.dict(os.environ, {"OPENAI_API_KEY": "", "OPENAI_MODEL": ""})]:
            p.start()
            self.addCleanup(p.stop)

    def save(self):
        cfg.save_config(FAKE, MODEL)

    def test_models_and_probe(self):
        self.assertEqual(cfg.model_ids(FAKE), ["fixture-other", MODEL])
        cfg.probe(FAKE, MODEL)
        with self.assertRaisesRegex(cfg.ConfigError, "401"):
            cfg.model_ids(FAKE + "-wrong")
        with self.assertRaisesRegex(cfg.ConfigError, "400"):
            cfg.probe(FAKE, "not-available")

    def test_http_429_diagnoses(self):
        cases = {
            "credit_balance_exhausted": "余额已用完",
            "insufficient_quota": "不一定是余额为零",
            "quota_type": "不一定是余额为零",
            "organization_spend_limit_exceeded": "组织已达到支出上限",
            "project_spend_limit_exceeded": "项目已达到支出上限",
            "api_key_spend_limit_exceeded": "密钥已达到支出上限",
            "organization_usage_limit_exceeded": "获准的使用额度",
            "rate_limit_exceeded": "等待至少12秒",
            "slow_down": "请求频率或速率达到限制",
            "invalid": "不要仅凭429判断需要充值",
            "missing": "不要仅凭429判断需要充值",
            "unknown": "不要仅凭429判断需要充值",
        }
        for case, explanation in cases.items():
            for payload in (None, {"model": MODEL}):
                with self.subTest(case=case, method="GET" if payload is None else "POST"):
                    with self.assertRaises(cfg.ConfigError) as caught:
                        cfg.request_json(FAKE, "/test-429/" + case, payload)
                    self.assertIn("API HTTP 429", str(caught.exception))
                    self.assertIn(explanation, str(caught.exception))
                    self.assertNotIn(FAKE, str(caught.exception))

    def test_wizard_429_preserves_config_and_stops(self):
        import contextlib
        import io
        self.save()
        before = self.config.read_bytes()
        output = io.StringIO()
        with patch("sys.argv", ["configure_api.py"]), patch.object(sys.stdin, "isatty", return_value=True), patch.object(configure_api.getpass, "getpass", return_value=FAKE), patch("builtins.input", side_effect=["1", "y"]) as user_input, contextlib.redirect_stdout(output):
            self.assertEqual(configure_api.main(), 1)
        self.assertEqual(user_input.call_count, 2)
        self.assertIn("余额已用完", output.getvalue())
        self.assertIn("本次验证已停止", output.getvalue())
        self.assertNotIn(FAKE, output.getvalue())
        self.assertEqual(self.config.read_bytes(), before)
        self.assertEqual(cfg.load_config()[:2], (FAKE, MODEL))

    def test_wizard_selection(self):
        with patch("sys.argv", ["configure_api.py"]), patch.object(sys.stdin,"isatty",return_value=True), patch.object(configure_api.getpass,"getpass",return_value=FAKE), patch("builtins.input",side_effect=["0","2","y"]):
            self.assertEqual(configure_api.main(),0)
        self.assertEqual(cfg.load_config()[:2],(FAKE,MODEL))
        self.assertNotIn(FAKE,self.config.read_text())

    def test_persist_replace_and_missing(self):
        self.save()
        self.assertEqual(cfg.load_config()[:2],(FAKE,MODEL))
        self.assertNotIn(FAKE,self.config.read_text())
        cfg.save_config(FAKE+"-new","new-model")
        self.assertEqual(cfg.load_config()[:2],(FAKE+"-new","new-model"))
        self.assertEqual(len(self.vault._all()),1)
        account=json.loads(self.config.read_text())["credential_id"]
        self.vault.delete_password(cfg.SERVICE,account)
        with self.assertRaisesRegex(cfg.ConfigError,"丢失"):cfg.load_config()

    def test_env_pair_and_config_precedence(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":FAKE,"OPENAI_MODEL":""}):
            with self.assertRaises(cfg.ConfigError):cfg.load_config()
        with patch.dict(os.environ,{"OPENAI_API_KEY":FAKE+"-new","OPENAI_MODEL":"old"}):
            self.assertEqual(cfg.load_config()[:2],(FAKE+"-new","old"))
            self.save()
            self.assertEqual(cfg.load_config()[:2],(FAKE,MODEL))

    def test_failed_save_keeps_old(self):
        self.save()
        with patch.object(cfg.os,"replace",side_effect=OSError):
            with self.assertRaises(cfg.ConfigError):cfg.save_config(FAKE+"-new","new-model")
        self.assertEqual(cfg.load_config()[:2],(FAKE,MODEL))
        self.assertEqual(len(self.vault._all()),1)

    def child_env(self):
        # Only test subprocesses load a deliberately fake adapter / local HTTP endpoint.
        adapter=self.path/"sitecustomize.py"
        adapter.write_text(
            f"import sys; sys.path.insert(0,{str(ROOT)!r}); sys.path.insert(0,{str(Path(__file__).parent)!r})\n"
            "from test_api_config import FakeVault\nimport api_config as c\nfrom pathlib import Path\n"
            f"c.CONFIG=Path({str(self.config)!r}); c.API_BASE={self.url!r}\n"
            f"c._native_backend=lambda: FakeVault(Path({str(self.vault.path)!r}))\n", encoding="utf-8")
        env=os.environ.copy()
        for k in ["OPENAI_API_KEY","OPENAI_MODEL"]:
            env.pop(k,None)
        env["PYTHONPATH"]=str(self.path)
        env["PYTHONIOENCODING"]="utf-8"
        return env

    def run_child(self, script, *args, cwd=ROOT, input=None):
        p=subprocess.run([sys.executable,str(script),*args],cwd=cwd,env=self.child_env(),input=input,encoding="utf-8",capture_output=True,timeout=60)
        self.assertNotIn(FAKE,p.stdout+p.stderr)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        return p.stdout

    def test_new_process_and_all_stages(self):
        self.save()
        self.assertIn(MODEL,self.run_child(ROOT/"configure_api.py","--status"))
        self.assertIn("验证通过",self.run_child(ROOT/"configure_api.py","--check"))
        for n in range(5,11):
            out=self.run_child(ROOT/"verification/verify_live.py",str(n))
            self.assertIn('"mode": "live"',out)
            self.assertIn("周日",out)
        # Root launcher creates another child; the original setup process is not involved.
        out=self.run_child(ROOT/"start.py","--chapter","5",input="B001\n杯子坏了，周六要出门\n")
        self.assertIn("周日",out)
        self.assertIn("换货",out)

    def test_live_web_processes(self):
        self.save()
        # Make a clean chapter 9 S01 release; the advisor must see only its extracted catalog.
        business, catalog = self.path/"business.db", self.path/"catalog.db"
        self.run_child(ROOT/"verification/prepare_s01.py", self.path)
        for chapter, app in [(6,"customer"),(7,"customer"),(8,"customer"),(9,"customer"),(10,"customer"),(10,"advisor")]:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1",0))
                port=sock.getsockname()[1]
            d=ROOT/f"ch{chapter:02}"/"checkpoint"
            args=["start.py","--no-browser"] if chapter<8 else ["run.py","--stage",str(chapter),"--app",app,"--db",str(self.path/f"db{chapter}.sqlite3")]
            if chapter==10:
                args=["run.py","--stage","10","--app",app,"--knowledge-db",str(catalog)]
                if app=="customer":
                    args+=["--db",str(business)]
            cmd=[sys.executable,*args,"--port",str(port),"--live"]
            with subprocess.Popen(cmd,cwd=d,env=self.child_env(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
                try:
                    root=f"http://127.0.0.1:{port}"
                    for _ in range(80):
                        if proc.poll() is not None:self.fail(f"Web process exited: {chapter}/{app}")
                        try:
                            with urlopen(root,timeout=0.3) as f:page=f.read().decode()
                            break
                        except OSError:time.sleep(.05)
                    else:self.fail("Web process did not start")
                    self.assertIn("真实",page)
                    data={"order":"B001","message":"杯子坏了，周六要出门"}
                    path="/" if chapter<8 else "/chat"
                    if chapter>=8:
                        data["csrf"]=re.search(r'name="csrf" value="([^"]+)"',page).group(1)
                    if app=="advisor":
                        data.update({"product":"C500","batch":"B","message":"G1杯盖可以使用吗？"})
                        path="/advise"
                    with urlopen(Request(root+path,data=urlencode(data).encode()),timeout=5) as f:result=f.read().decode()
                    self.assertNotIn(FAKE,result)
                    if app=="advisor":
                        self.assertIn("待核实",result)
                    else:
                        self.assertIn("周日",result)
                        self.assertIn("query_order",result)
                finally:
                    proc.terminate()
                    proc.wait(timeout=5)

    def test_chapter4_live_branches_with_fixture(self):
        self.save()
        lab=ROOT/"ch04/独立实验/02_净销售额API"
        out=self.path/"C.json"
        self.run_child(lab/"api_experiment.py","--live","--variant","C","--out",str(out),cwd=lab)
        records=json.loads(out.read_text())
        self.assertEqual(len(records),5)
        self.assertIn("9000",json.dumps(records[0]))
        self.assertNotIn(FAKE,out.read_text())
        folder=self.path/"compare"
        self.run_child(ROOT/"lab04.py","05","--live","--out",str(folder))
        self.assertTrue(all(json.loads((folder/g/"result.json").read_text())["通过"] for g in "ABC"))

    def test_all_helper_copies(self):
        for d in [ROOT/"my-project",ROOT/"ch04/独立实验/02_净销售额API",*[ROOT/f"ch{n:02}/checkpoint" for n in range(5,11)]]:
            self.assertEqual((d/"api_config.py").read_bytes(),(ROOT/"api_config.py").read_bytes())


if __name__=="__main__":
    unittest.main(verbosity=2)
