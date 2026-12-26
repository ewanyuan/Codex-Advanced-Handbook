import unittest
from service import Service,RuleError
from agent import respond
class Tests(unittest.TestCase):
    def test_advice(self):self.assertEqual(respond(Service(),"A001","杯盖破了补寄")["proposal"],"补寄")
    def test_deadline(self):
        r=respond(Service(),"B001","杯子坏了周六出门");self.assertEqual(r["proposal"],"换货");self.assertIn("周日",r["text"]);self.assertIn("批准",r["text"])
    def test_unknown(self):self.assertFalse(respond(Service(),"C001","补寄")["proposal"])
    def test_compat_unknown(self):self.assertIn("待核实",respond(Service(),"B001","G1能不能用")["text"])
    def test_readonly(self):self.assertFalse(hasattr(Service(),"create_case"))
    def test_live_mock(self):
        a=iter([{"output":[{"type":"function_call","name":"query_order","call_id":"q","arguments":"{}"}]},{"output":[{"type":"function_call","name":"propose_action","call_id":"p","arguments":"{\"kind\":\"补寄\"}"}]},{"output":[{"type":"message","content":[{"type":"output_text","text":"请确认"}]}]}])
        self.assertEqual(respond(Service(),"A001","补寄",True,lambda payload:next(a))["proposal"],"补寄")
if __name__=="__main__":unittest.main()
