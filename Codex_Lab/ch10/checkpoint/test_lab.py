"""可重复的离线验收；不会访问外网或真实业务系统。"""
import tempfile,unittest,threading,json
from pathlib import Path
from service import Service,RuleError,SimulatedTimeout
from agent import respond,advise

class LabTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def svc(self,n):return Service(self.root/f"ch{n}.db",n)
    def initial(self,s):
        s.prepare_knowledge("S01");s.review_knowledge("S01")
        self.assertEqual(s.publish("S01"),1)
    def next_revision(self,s):
        s.prepare_knowledge("S02");s.review_knowledge("S02")
        self.assertEqual(s.publish("S02"),2)
    def test_01_confirmation_before_write(self):
        s=self.svc(8);r=respond(s,"A001","杯盖破了，可以补寄吗")
        self.assertEqual(r["proposal"],"补寄");self.assertEqual(len(s.query("SELECT * FROM records")),0)
        cid=s.create_case("A001",r["proposal"]);self.assertEqual(s.case(cid)["state"],"待寄出")
        self.assertEqual(len(s.query("SELECT * FROM records")),1)
        self.assertEqual(s.create_case("A001","补寄"),cid)
        self.assertEqual(len(s.query("SELECT * FROM records")),1)
    def test_02_approval_and_reservation(self):
        s=self.svc(8);cid=s.create_case("B001","换货")
        self.assertEqual(s.case(cid)["state"],"待审批");self.assertFalse(s.query("SELECT * FROM records"))
        with self.assertRaises(RuleError):s.transition(cid,"reserve")
        s.transition(cid,"approve");self.assertEqual(s.case(cid)["state"],"待预留")
        self.assertEqual(len(s.query("SELECT * FROM records")),1)
        s.transition(cid,"reserve");self.assertEqual(s.case(cid)["state"],"已预留")
        with self.assertRaises(RuleError):s.transition(cid,"close")
        s.transition(cid,"exchange");s.transition(cid,"close");self.assertEqual(s.case(cid)["state"],"已办结")
    def test_03_unverified_order_blocked(self):
        s=self.svc(8);self.assertEqual(respond(s,"C001","杯盖破了想补寄")["proposal"],"")
        with self.assertRaises(RuleError):s.create_case("C001","补寄")
    def test_04_delivery_and_close(self):
        s=self.svc(8);cid=s.create_case("A001","补寄")
        with self.assertRaises(RuleError):s.transition(cid,"close")
        s.transition(cid,"ship");s.transition(cid,"deliver");s.transition(cid,"close")
        self.assertEqual(s.case(cid)["state"],"已办结")
    def test_05_reject_exchange(self):
        s=self.svc(8);cid=s.create_case("B001","换货");s.transition(cid,"reject")
        self.assertFalse(s.query("SELECT * FROM records"))
        with self.assertRaises(RuleError):s.transition(cid,"approve")
    def test_06_baseline_duplicate(self):
        s=self.svc(8);r=s.experiment("after");self.assertEqual((r["first_records"],r["final_records"]),(1,2))
    def test_07_idempotency(self):
        s=self.svc(9);r=s.experiment("after");self.assertEqual((r["first_records"],r["final_records"]),(1,1));self.assertEqual(len(r["record_ids"]),1)
    def test_08_before_timeout(self):
        s=self.svc(9);r=s.experiment("before");self.assertEqual((r["first_records"],r["final_records"]),(0,1))
    def test_09_no_fault(self):
        s=self.svc(9);r=s.experiment("none");self.assertEqual((r["first_records"],r["final_records"]),(1,1))
    def test_10_conflicting_request(self):
        s=self.svc(9);s.request("KEY","A001","补寄")
        with self.assertRaises(RuleError):s.request("KEY","B001","补寄")
        self.assertEqual(len(s.query("SELECT * FROM records")),1)
    def test_11_concurrent_request(self):
        s=self.svc(9);a=[];errors=[]
        def go():
            try:a.append(s.request("SAME","A001","补寄"))
            except Exception as e:errors.append(e)
        t=[threading.Thread(target=go) for _ in range(6)]
        for x in t:x.start()
        for x in t:x.join()
        self.assertFalse(errors);self.assertEqual(len(a),6);self.assertEqual(len(set(a)),1)
        self.assertEqual(len(s.query("SELECT * FROM records")),1)
    def test_12_persist_followup(self):
        s=self.svc(9);cid=s.create_case("B001","换货");s.set_due(cid)
        new=Service(s.path,9);self.assertEqual(new.overdue()[0]["id"],cid)
        new.transition(cid,"reject");self.assertFalse(new.overdue())
    def test_13_unknown_knowledge(self):
        s=self.svc(10);self.initial(s);self.assertEqual(s.compat("C500","B","G1")["result"],"待核实")
        self.assertEqual(s.compat("C500","A","G2")["result"],"不适配")
    def test_14_shared_publish(self):
        a=self.svc(10);self.initial(a);b=Service(a.path,10)
        self.assertEqual(a.compat("C500","B","G1")["result"],"待核实")
        self.assertEqual(advise(b,"C500","B","给杯子配个盖")["evidence"][0]["result"],"待核实")
        self.next_revision(a)
        self.assertEqual(a.compat("C500","B","G1")["result"],"适配")
        self.assertEqual(advise(b,"C500","B","给杯子配个盖")["evidence"][0]["result"],"适配")
        self.assertEqual(a.publish(),2)
    def test_15_stage10_regression(self):
        s=self.svc(10);self.initial(s);self.next_revision(s);self.assertEqual(s.experiment("after")["final_records"],1)
        self.assertEqual(s.case(s.create_case("B001","换货"))["state"],"待审批")
        self.assertFalse(s.query("SELECT * FROM records WHERE order_id='B001'"))
    def test_16_model_protocol_mock(self):
        s=self.svc(8);requests=[]
        responses=iter([
          {"output":[{"type":"function_call","name":"query_order","call_id":"a","arguments":"{}"}]},
          {"output":[{"type":"function_call","name":"propose_action","call_id":"b","arguments":json.dumps({"kind":"补寄"})}]},
          {"output":[{"type":"message","content":[{"type":"output_text","text":"需要顾客确认"}]}]}
        ])
        def mock(payload):requests.append(json.loads(json.dumps(payload)));return next(responses)
        r=respond(s,"A001","补寄",True,mock)
        self.assertEqual(r["proposal"],"补寄");self.assertEqual(r["trace"],["query_order","propose_action"])
        self.assertFalse(s.query("SELECT * FROM records"))
        self.assertTrue(any(x.get("type")=="function_call_output" and x["call_id"]=="a" for x in requests[1]["input"]))
    def test_17_advisor_live_protocol_mock(self):
        s=self.svc(10);self.initial(s);requests=[]
        responses=iter([{"output":[{"type":"function_call","name":"list_compatible_parts","call_id":"a","arguments":"{}"}]},
                        {"output":[{"type":"message","content":[{"type":"output_text","text":"G2 已核实适配。"}]}]}])
        def mock(payload):requests.append(json.loads(json.dumps(payload)));return next(responses)
        r=advise(s,"C500","B","配件咨询",True,mock)
        self.assertEqual(r["trace"],["list_compatible_parts"])
        self.assertIn("G2",r["text"]);self.assertFalse(s.query("SELECT * FROM records"))
if __name__=="__main__":unittest.main(verbosity=2)
