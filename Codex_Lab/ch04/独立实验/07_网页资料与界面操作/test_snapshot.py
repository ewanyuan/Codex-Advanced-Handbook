import unittest,json
from pathlib import Path
from collect_snapshot import select
class TestSnapshot(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads(Path(__file__).with_name("research_snapshot.json").read_text(encoding="utf-8"))["records"]
    def test_five(self):
        self.assertEqual(len(select(self.rows,"2026-12-01","2026-12-26",5)),5)
    def test_range(self):
        self.assertEqual(len(select(self.rows,"2026-12-20","2026-12-26",5)),3)
    def test_dedupe(self):
        self.assertEqual(len(select(self.rows+self.rows,"2026-12-01","2026-12-26",10)),5)
    def test_empty(self):
        self.assertEqual(select(self.rows,"2027-01-01","2027-01-02",5),[])
    def test_invalid(self):
        with self.assertRaises(ValueError): select(self.rows,"2026-12-26","2026-12-01",5)
if __name__=="__main__": unittest.main()
