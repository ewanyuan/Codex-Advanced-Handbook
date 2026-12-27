"""离线回归测试。模型协议由测试替身模拟，不会调用真实 API。"""
import json
import tempfile
import unittest
from pathlib import Path

from agent import respond
from service import Service


def tool_call(name, call_id, **arguments):
    return {"output": [{"type": "function_call", "name": name, "call_id": call_id,
                        "arguments": json.dumps(arguments, ensure_ascii=False)}]}


def reply(text):
    return {"output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}]}


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.service = Service(Path(folder.name) / "test.sqlite3", stage=10)

    def assert_no_business_writes(self):
        for table in ("cases", "records", "requests", "case_details", "events"):
            self.assertEqual(self.service.query(f"SELECT * FROM {table}"), [], table)

    def test_advice(self):
        result = respond(self.service, "A001", "杯盖破了补寄")
        self.assertEqual(result["proposal"], "补寄")
        self.assert_no_business_writes()

    def test_deadline(self):
        result = respond(self.service, "B001", "杯子坏了周六出门")
        self.assertEqual(result["proposal"], "换货")
        self.assertIn("周日", result["text"])
        self.assertIn("批准", result["text"])
        self.assert_no_business_writes()

    def test_unknown(self):
        self.assertFalse(respond(self.service, "C001", "补寄")["proposal"])
        self.assert_no_business_writes()

    def test_readonly(self):
        # 办理服务可以建单，但咨询模型只能查询和提建议。
        responses = iter([
            tool_call("query_order", "q"),
            tool_call("create_case", "x", order_id="A001", kind="补寄"),
            reply("尚未受理。"),
        ])
        outputs = {}

        def mock(payload):
            names = [tool["name"] for tool in payload["tools"]]
            self.assertCountEqual(names, ["query_order", "query_compat", "propose_action"])
            for item in payload["input"]:
                if item.get("type") == "function_call_output":
                    outputs[item["call_id"]] = json.loads(item["output"])
            return next(responses)

        result = respond(self.service, "A001", "杯盖破了，想补寄", live=True, transport=mock)
        self.assertEqual(outputs["q"]["id"], "A001")
        self.assertEqual(outputs["x"]["error"], "不支持该工具")
        self.assertFalse(result["proposal"])
        self.assert_no_business_writes()

    def test_live_mock(self):
        responses = iter([
            tool_call("query_order", "q"),
            tool_call("propose_action", "p", kind="补寄"),
            reply("请确认。"),
        ])
        result = respond(self.service, "A001", "补寄", live=True,
                         transport=lambda payload: next(responses))
        self.assertEqual(result["proposal"], "补寄")
        self.assertEqual(result["trace"], ["query_order", "propose_action"])
        self.assert_no_business_writes()


if __name__ == "__main__":
    unittest.main()
