import unittest, subprocess, sys,json
from readtools import query_order,query_compat
class Tests(unittest.TestCase):
    def test_order(self):self.assertTrue(query_order("A001")["eligible"])
    def test_unknown(self):self.assertIn("error",query_order("NO"))
    def test_time(self):self.assertEqual(query_order("B001")["shipment_eta"],"周日")
    def test_compat(self):self.assertEqual(query_compat("C500","B","G1")["result"],"待核实")
    def test_updated_source(self):
        import tempfile, pathlib,readtools
        original=readtools.DATA
        with tempfile.TemporaryDirectory() as directory:
            try:
                readtools.DATA=pathlib.Path(directory)/"data.json"
                obj=json.loads(original.read_text(encoding="utf-8"))
                obj["orders"][1]["store_stock"]=0
                readtools.DATA.write_text(json.dumps(obj),encoding="utf-8")
                self.assertEqual(query_order("B001")["store_stock"],0)
            finally:readtools.DATA=original
    def test_mcp(self):
        msgs=[{"jsonrpc":"2.0","id":i,"method":m,"params":p} for i,m,p in [(1,"initialize",{"protocolVersion":"2025-11-25"}),(2,"tools/list",{}),(3,"tools/call",{"name":"query_order","arguments":{"order_id":"B001"}})]]
        r=subprocess.run([sys.executable,"mcp_server.py"],input=chr(10).join(map(json.dumps,msgs))+chr(10),text=True,capture_output=True,check=True)
        a=list(map(json.loads,r.stdout.splitlines()));self.assertEqual(len(a),3);self.assertEqual(len(a[1]["result"]["tools"]),2);self.assertEqual(json.loads(a[2]["result"]["content"][0]["text"])["id"],"B001")
if __name__=="__main__":unittest.main()
