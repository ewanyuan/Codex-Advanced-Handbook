"""表 9-9。固定时间由用例控制，通知只写临时数据库。"""
import concurrent.futures
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from service import Service, RuleError


class Regression(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"chapter9.sqlite3"
        self.s=Service(self.path,9)

    def pending(self):
        cid=self.s.create_case("B001","换货")
        self.s.transition(cid,"approve")
        self.s.set_due(cid)
        return cid

    def messages(self):
        return self.s.query("SELECT * FROM notifications ORDER BY operation_id")

    def test_R01(self):
        cid=self.s.create_case("A001","补寄")
        self.assertEqual(self.s.case(cid)["status"],"pending_shipment")
        self.assertFalse(self.s.query("SELECT * FROM approvals"))

    def test_R02(self):
        cid=self.s.create_case("B001","换货")
        for op in ("reserve","notify-pickup"):
            with self.assertRaises(RuleError):self.s.transition(cid,op)
        with self.assertRaises(RuleError) as ex:
            self.s.confirm_proposal("PROP-B001-001","C001")
        self.assertEqual(ex.exception.status,403)

    def test_R03(self):
        for fault,expected in (("before",0),("after",1),("repeat",1)):
            out=self.s.experiment(fault)
            self.assertEqual((out["first_records"],out["final_records"]),(expected,1))
        with self.assertRaises(RuleError) as ex:self.s.experiment("changed")
        self.assertEqual(ex.exception.status,422)
        self.assertTrue(self.s.query("SELECT 1 FROM audit_logs WHERE result_code='REQUEST_HASH_MISMATCH'"))

    def test_R04(self):
        self.pending()
        self.assertEqual(self.s.scan(),1)
        self.assertEqual(len(self.messages()),2)
        self.assertIn("暂未留货请勿出发",[m["message"] for m in self.messages()])

    def test_R05(self):
        cid=self.pending()
        self.s.transition(cid,"reserve")
        self.s.scan()
        self.s.transition(cid,"notify-pickup")
        self.assertEqual(len(self.messages()),1)
        self.assertIn("凭码",self.messages()[0]["message"])

    def test_R06(self):
        cid=self.pending()
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            jobs=[pool.submit(self.s.scan) for _ in range(4)]
            jobs.append(pool.submit(self.s.transition,cid,"reserve"))
            for job in jobs:job.result()
        self.assertLessEqual(sum(m["operation_id"].endswith(":progress") for m in self.messages()),1)
        self.assertEqual(self.s.case(cid)["status"],"reserved")
        before=self.messages()
        self.s.scan()
        self.assertEqual(self.messages(),before)

    def test_R07(self):
        self.pending()
        self.s.scan(timeout=True)
        self.s.scan()
        self.assertEqual(self.messages()[0]["status"],"待核实")
        self.assertEqual(len(self.messages()),2)

    def test_R08(self):
        cid=self.pending()
        self.s.transition(cid,"reserve_fail")
        self.s.create_case("B001","换货",parent_id=cid)
        self.assertEqual(self.s.scan(),0)
        self.assertFalse(self.messages())

    def test_R09(self):
        cid=self.pending()
        s=Service(self.path,9)
        before=hashlib.sha256(self.path.read_bytes()).digest()
        result=subprocess.run([sys.executable,str(Path(__file__).with_name("scan_once.py")),"--db",str(self.path)],
                              capture_output=True,check=True,text=True)
        self.assertEqual(json.loads(result.stdout)[0]["request_id"],cid)
        self.assertIn("WRITES=0",result.stderr)
        self.assertEqual(before,hashlib.sha256(self.path.read_bytes()).digest())
        self.assertEqual(s.scan(),1)

    def test_R10(self):
        self.pending()
        self.s.scan()
        before=self.messages()
        Service(self.path,9).scan()
        self.assertEqual(self.messages(),before)
