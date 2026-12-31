"""跨章数据库、候选审核、共享知识的独立回归；不调用外部API。"""
import tempfile,unittest,sqlite3
from pathlib import Path
from service import Service,RuleError
from agent import respond,advise

class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"continuity.db"
    def migrate(self,legacy=False):
        s=Service(self.db,9)
        cid=s.create_case("B001","换货");s.transition(cid,"approve");s.set_due(cid)
        question="我的C500能不能使用G2杯盖？"
        r=respond(s,"A001",question)
        self.assertEqual(r["compat_checks"][0]["result"],"待核实")
        self.assertEqual(s.record_feedback("A001",question,r),[1])
        if legacy:
            with s.db() as c:c.execute("UPDATE meta SET value='1' WHERE key='knowledge_version'")
        before={t:s.query("SELECT * FROM "+t) for t in ("cases","requests","records","knowledge_feedback")}
        upgraded=Service(self.db,10)
        for t,v in before.items():self.assertEqual(upgraded.query("SELECT * FROM "+t),v)
        self.assertEqual(upgraded.knowledge_status(),0)
        self.assertEqual(upgraded.overdue()[0]["id"],cid)
        return upgraded
    def initial(self,s):
        s.prepare_knowledge("S01");s.review_knowledge("S01");self.assertEqual(s.publish("S01"),1)
    def test_legacy_migration_and_missing_knowledge(self):
        s=self.migrate(legacy=True)
        self.assertEqual(s.compat("C500","A","G2")["result"],"待核实")
        self.initial(s)
        self.assertEqual(s.compat("C500","A","G2")["evidence"],"教学配件确认单 K02")
        self.assertEqual(s.compat("C500","A","G2")["result"],"不适配")
        self.assertEqual(s.feedback()[0]["version"],0)
        self.assertEqual(s.feedback()[0]["order_id"],"A001")
        self.assertEqual(len(s.overdue()),1)
        self.assertEqual(s.publish("S01"),1)
    def test_unreviewed_candidate_not_formal(self):
        s=self.migrate()
        with self.assertRaises(RuleError):s.publish("S01")
        b=s.prepare_knowledge("S01")
        self.assertEqual(b["status"],"待审核")
        self.assertTrue(b["source_sha"])
        self.assertEqual(len(s.preview_knowledge("S01")),3)
        with self.assertRaises(RuleError):s.publish("S01")
        s.review_knowledge("S01")
        self.assertEqual(s.compat("C500","A","G2")["result"],"待核实")
        self.assertEqual(s.publish("S01"),1)
        self.assertEqual(s.compat("C500","B","G1")["result"],"待核实")
    def test_version_preview_and_old_results(self):
        s=self.migrate();self.initial(s)
        before=[s.compat("C500",b,p) for b,p in (("A","G1"),("A","G2"),("B","G2"))]
        s.prepare_knowledge("S02")
        self.assertEqual(s.preview_knowledge("S02")[0]["before"],"待核实")
        self.assertEqual(s.preview_knowledge("S02")[0]["result"],"适配")
        with self.assertRaises(RuleError):s.publish("S02")
        s.review_knowledge("S02")
        advisor=Service(self.db,10)
        self.assertEqual(advisor.compat("C500","B","G1")["result"],"待核实")
        self.assertEqual(s.publish("S02"),2)
        self.assertEqual(advisor.compat("C500","B","G1")["evidence"],"教学配件确认单 K04")
        self.assertEqual(s.publish("S02"),2)
        for old,new in zip(before,[s.compat("C500",b,p) for b,p in (("A","G1"),("A","G2"),("B","G2"))]):
            self.assertEqual({k:v for k,v in old.items() if k!="knowledge_version"},{k:v for k,v in new.items() if k!="knowledge_version"})
        self.assertEqual(s.compat("C500","","G2")["result"],"待核实")
        self.assertEqual(len(s.query("SELECT * FROM records WHERE order_id='B001'")),1)
    def test_second_batch_cannot_publish_first(self):
        s=Service(self.db,10);s.prepare_knowledge("S02");s.review_knowledge("S02")
        with self.assertRaises(RuleError):s.publish("S02")
        self.assertEqual(s.knowledge_status(),0)
    def test_conflict_blocked_no_partial_write(self):
        s=self.migrate();self.initial(s)
        with s.db() as c:c.execute("INSERT INTO knowledge VALUES('C500','B','G1','不适配','其他有效来源',1)")
        s.prepare_knowledge("S02");s.review_knowledge("S02")
        with self.assertRaises(RuleError):s.publish("S02")
        self.assertEqual(s.knowledge_status(),1)
        self.assertEqual(s.compat("C500","B","G1")["result"],"不适配")
    def test_no_fabricated_gap(self):
        s=self.migrate();self.initial(s)
        r=respond(s,"A001","C500能不能使用G2杯盖？")
        self.assertEqual(s.record_feedback("A001","same question",r),[])
        self.assertEqual(len(s.feedback()),1)
        self.assertEqual(s.feedback()[0]["answer"],"G2：待核实；依据：尚无经过确认的记录。")
    def test_extract_separate_catalog_and_reader(self):
        from extract_assets import extract
        from knowledge import CatalogReader
        old=Service(self.db,9);self.initial(old)
        src=self.db.read_bytes()
        dest=self.db.with_name("business.db");cat=self.db.with_name("catalog.db")
        self.assertEqual(extract(self.db,dest,cat)["records"],3)
        self.assertEqual(src,self.db.read_bytes())
        svc=Service(dest,10,cat);reader=CatalogReader(cat)
        self.assertEqual(svc.compat("C500","B","G2"),reader.compat("C500","B","G2"))
        self.assertFalse(svc.query("SELECT name FROM sqlite_master WHERE name='knowledge'"))
        self.assertFalse(svc.knowledge_query("SELECT name FROM sqlite_master WHERE name='cases'"))
        with self.assertRaises(ValueError):extract(self.db,dest,cat)

    def test_offline_preview_preserves_both_databases(self):
        from extract_assets import extract
        from rehearse import rehearse
        from knowledge import connection,shared_lookup
        svc=Service(self.db,9)
        cid=svc.create_case("B001","换货")
        svc.transition(cid,"approve")
        self.initial(svc)
        base=self.db.read_bytes()
        business=self.db.with_name("business.sqlite3")
        catalog=self.db.with_name("catalog.sqlite3")
        extract(self.db,business,catalog)
        app=Service(business,10,catalog)
        app.prepare_knowledge("S02")
        with self.assertRaises(ValueError):
            rehearse(business,catalog)
        app.review_knowledge("S02")
        before=business.read_bytes(),catalog.read_bytes()
        result=rehearse(business,catalog)
        self.assertEqual((result["preview_version"],result["formal_version"]),(2,1))
        self.assertEqual(len(result["checks"]),5)
        self.assertEqual(before,(business.read_bytes(),catalog.read_bytes()))
        self.assertEqual(base,self.db.read_bytes())
        with connection(catalog,True) as conn:
            missing=shared_lookup(conn,"C500","","G1")
            self.assertEqual((missing["result"],missing["missing_fields"]),("needs_verification",["batch"]))
            valid=shared_lookup(conn,"C500","A","G2")
            self.assertEqual((valid["result"],valid["evidence"],valid["record_version"]),("incompatible","K02",1))
