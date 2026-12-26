import unittest
from service import Service,RuleError
from agent import respond
class Tests(unittest.TestCase):
    def test_advice(self):self.assertEqual(respond(Service(),"A001","杯盖破了补寄")["proposal"],"补寄")
    def test_deadline(self):
        r=respond(Service(),"B001","杯子坏了周六出门");self.assertEqual(r["proposal"],"换货");self.assertIn("周日",r["text"]);self.assertIn("批准",r["text"])
    def test_unknown(self):self.assertFalse(respond(Service(),"C001","补寄")["proposal"])
    def test_a001_urgent_ambiguous(self):
        r=respond(Service(),"A001","杯子坏了，周六要出门")
        self.assertIn("杯盖",r["text"]);self.assertIn("补寄",r["text"]);self.assertIn("无库存",r["text"])
        self.assertIn("未知",r["text"]);self.assertIn("核实",r["text"]);self.assertEqual(r["proposal"],"")
        self.assertEqual(r["trace"],["query_order"])
    def test_compat_unknown(self):self.assertIn("待核实",respond(Service(),"B001","G1能不能用")["text"])
    def test_readonly(self):self.assertFalse(hasattr(Service(),"create_case"))
    def test_live_mock(self):
        a=iter([{"output":[{"type":"function_call","name":"query_order","call_id":"q","arguments":"{}"}]},{"output":[{"type":"function_call","name":"propose_action","call_id":"p","arguments":"{\"kind\":\"补寄\"}"}]},{"output":[{"type":"message","content":[{"type":"output_text","text":"请确认"}]}]}])
        self.assertEqual(respond(Service(),"A001","补寄",True,lambda payload:next(a))["proposal"],"补寄")
    def test_live_ambiguous_proposal_rejected(self):
        outputs=iter([
            {"output":[{"type":"function_call","name":"query_order","call_id":"q","arguments":"{}"}]},
            {"output":[{"type":"function_call","name":"propose_action","call_id":"p","arguments":'{"kind":"补寄"}'}]},
            {"output":[{"type":"message","content":[{"type":"output_text","text":"请确认杯盖或杯身破损并核实时间"}]}]}])
        def transport(payload):
            if len(payload["input"])==1:
                self.assertEqual(payload["tool_choice"]["name"],"query_order")
            return next(outputs)
        r=respond(Service(),"A001","杯子坏了，周六要出门",True,transport)
        self.assertFalse(r["proposal"])
        self.assertEqual(r["mode"],"live")
    def test_live_failure_does_not_fallback(self):
        with self.assertRaises(RuleError):
            respond(Service(),"A001","杯盖破了",True,lambda p:{"output":[]})
if __name__=="__main__":unittest.main()
