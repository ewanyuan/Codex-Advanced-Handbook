"""用系统分配的本机临时端口验证表 6-9，不读取凭据、不连接模型。"""
import html
import json
import re
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler

from start import create_server
from service import RuleError


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0, live=False)
        cls.http = build_opener(ProxyHandler({}))
        cls.worker = Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join(timeout=3)

    def ask(self, order, message, path="/"):
        body = urlencode(dict(order=order, message=message)).encode()
        with self.http.open(self.server.base_url + path, body, timeout=3) as response:
            return response.read().decode()

    def test_three_orders_and_tools(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        for order, message, terms, eta, stock in [
            ("A001", "杯子坏了，周六要出门怎么办？", ["杯盖", "无库存", "未知"], "未知", 0),
            ("B001", "杯子坏了，周六要出门怎么办？", ["周日", "经营者批准", "预留"], "周日", 2),
            ("C001", "杯盖破了，可以补寄吗？", ["核实", "订单凭证", "破损照片"], "未知", None),
        ]:
            with self.subTest(order=order):
                page = self.ask(order, message)
                self.assertIn("规则模拟", page)
                self.assertIn(f"<option selected>{order}</option>", page)
                self.assertIn("<details>", page)
                self.assertIn("不提交申请", page)
                self.assertEqual(page.count("<button"), 1)
                for term in terms:
                    self.assertIn(term, page)
                raw = re.search("<pre>(.*?)</pre>", page, re.S).group(1)
                call = json.loads(html.unescape(raw))
                self.assertEqual(call["name"], "query_order")
                self.assertEqual(call["result"]["id"], order)
                self.assertEqual(call["result"]["shipment_eta"], eta)
                self.assertEqual(call["result"]["store_stock"], stock)

    def test_error_is_not_advice(self):
        with patch("start.respond", side_effect=RuleError("测试错误")):
            page = self.ask("B001", "周六出门")
        self.assertIn("咨询未完成", page)
        self.assertIn("测试错误", page)
        self.assertNotIn("<details>", page)
        self.assertNotIn("门店预留", page)

    def test_no_business_endpoint(self):
        with self.assertRaises(HTTPError) as err:
            self.ask("B001", "换货", "/approve")
        self.assertEqual(err.exception.code, 404)
        err.exception.close()

    def test_form_text_escaped(self):
        page = self.ask("A001", "样例 <订单> & 备注")
        self.assertIn("样例 &lt;订单&gt; &amp; 备注", page)
        self.assertNotIn("<订单>", page)


if __name__ == "__main__":
    unittest.main()
