import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from readtools import query_order, query_compat


class Tests(unittest.TestCase):
    def test_order(self):
        for order_id, verified in [("A001", True), ("C001", False)]:
            with self.subTest(order_id=order_id):
                order = query_order(order_id)
                self.assertIs(order["eligible"], verified)
                self.assertIs(order["verified_damage"], verified)

    def test_unknown(self):
        self.assertEqual(query_order("NO")["error"], "订单不存在")

    def test_time(self):
        order = query_order("B001")
        self.assertEqual(order["shipment_eta"], "周日")
        self.assertEqual(order["requested_by"], "周六")
        self.assertEqual(order["store_stock"], 2)
        self.assertEqual(order["store"], "城西门店 A")
        self.assertIs(order["eligible"], True)

    def test_compat(self):
        for part in ["G1", "G2"]:
            with self.subTest(part=part):
                self.assertEqual(query_compat("C500", "B", part)["result"], "待核实")

    def test_updated_source(self):
        import readtools
        obj = json.loads(readtools.DATA.read_text(encoding="utf-8"))
        order = next(o for o in obj["orders"] if o["id"] == "B001")
        order["store_stock"] = 0
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data.json"
            data.write_text(json.dumps(obj), encoding="utf-8")
            with patch.object(readtools, "DATA", data):
                self.assertEqual(query_order("B001")["store_stock"], 0)

    def test_mcp(self):
        compat = {"product": "C500", "batch": "B", "part": "G2"}
        requests = [
            ("initialize", {"protocolVersion": "2025-11-25"}),
            ("tools/list", {}),
            ("tools/call", {"name": "query_order", "arguments": {"order_id": "B001"}}),
            ("tools/call", {"name": "query_compat", "arguments": compat}),
            ("tools/call", {"name": "query_order", "arguments": {"order_id": "NO"}}),
        ]
        messages = [
            {"jsonrpc": "2.0", "id": i, "method": method, "params": params}
            for i, (method, params) in enumerate(requests, 1)
        ]
        messages.insert(1, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("mcp_server.py"))],
            input="\n".join(map(json.dumps, messages)) + "\n",
            text=True, capture_output=True, check=True, timeout=15,
        )
        replies = [json.loads(line)["result"] for line in result.stdout.splitlines()]
        self.assertEqual(len(replies), len(requests))
        self.assertEqual(replies[0]["serverInfo"]["name"], "shop-readonly")
        self.assertEqual({t["name"] for t in replies[1]["tools"]}, {"query_order", "query_compat"})
        for reply, expected in zip(replies[2:], [query_order("B001"), query_compat(**compat), query_order("NO")]):
            self.assertEqual(reply["isError"], "error" in expected)
            self.assertEqual(json.loads(reply["content"][0]["text"]), expected)


if __name__ == "__main__":
    unittest.main()
