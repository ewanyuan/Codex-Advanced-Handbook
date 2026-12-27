"""第8章新增验收。模型协议替身及离线规则均不是在线模型实测。"""
import tempfile, unittest, json, subprocess, sys, time, socket
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.parse import urlencode
from html.parser import HTMLParser
from service import Service, RuleError
from agent import respond

class Forms(HTMLParser):
    def __init__(self,html):
        super().__init__();self.forms=[];self.current=None;self.button=False;self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='form':self.current=[a.get('action'),{},'']
        elif self.current and tag=='input' and a.get('type')=='hidden':self.current[1][a['name']]=a['value']
        elif self.current and tag=='button':self.button=True
    def handle_data(self,data):
        if self.current and self.button:self.current[2]+=data
    def handle_endtag(self,tag):
        if tag=='button':self.button=False
        if tag=='form' and self.current:self.forms.append(self.current);self.current=None

class ReplanTests(unittest.TestCase):
    def test_new_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Service(Path(folder)/'db',8)
            msg='杯子坏了，周六送人'
            r=respond(s,'B001',msg);token=s.proposal('B001',r['proposal'],msg,r)
            self.assertFalse(s.query('SELECT * FROM records'))
            cid=s.confirm_proposal(token);self.assertEqual(s.case(cid)['state'],'待审批')
            self.assertEqual(s.details(cid)['facts']['store_stock'],2)
            s.transition(cid,'approve');s.transition(cid,'reserve_fail')
            with self.assertRaises(RuleError):s.transition(cid,'reserve')
            with self.assertRaises(RuleError):s.transition(cid,'close')
            facts=s.revised_facts(cid);self.assertEqual((facts['store'],facts['store_stock']),('教学第二门店',1))
            r=respond(s,'B001',msg,order_override=facts)
            tok=s.proposal('B001',r['proposal'],msg,r,facts,cid)
            self.assertEqual(len(s.query('SELECT * FROM records')),1)
            new=s.confirm_proposal(tok);self.assertNotEqual(cid,new);self.assertEqual(s.case(cid)['state'],'已取消')
            self.assertEqual(s.case(new)['state'],'待审批');self.assertEqual(len(s.query('SELECT * FROM records')),1)
            with self.assertRaises(RuleError):s.transition(cid,'approve')
            s.transition(new,'approve');s.transition(new,'reserve_fail')
            f=s.revised_facts(new);r=respond(s,'B001',msg,order_override=f)
            self.assertEqual(r['proposal'],'');s.transition(new,'handoff')
            self.assertEqual(s.case(new)['state'],'已转人工')
            self.assertEqual(len(s.query('SELECT * FROM records')),2)
            self.assertEqual(s.confirm_proposal(tok),new)
    def test_no_forged_confirmation(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Service(Path(folder)/'db',8)
            with self.assertRaises(RuleError):s.confirm_proposal('arbitrary')
            self.assertFalse(s.query('SELECT * FROM records'))
    def test_model_protocol_with_updated_facts(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Service(Path(folder)/'db',8);cid=s.create_case('B001','换货');s.transition(cid,'approve');s.transition(cid,'reserve_fail')
            f=s.revised_facts(cid);calls=[]
            outputs=iter([{'output':[{'type':'function_call','name':'query_order','call_id':'a','arguments':'{}'}]},{'output':[{'type':'function_call','name':'propose_action','call_id':'b','arguments':'{"kind":"换货"}'}]},{'output':[{'type':'message','content':[{'type':'output_text','text':'考虑第二门店换货，等待确认及审批'}]}]}])
            def mock(p):calls.append(json.loads(json.dumps(p)));return next(outputs)
            r=respond(s,'B001','周六需要水杯，原门店预留失败',True,mock,order_override=f)
            self.assertEqual(r['proposal'],'换货')
            self.assertTrue(any('教学第二门店' in i.get('output','') for i in calls[1]['input']))
    def test_http(self):
        with tempfile.TemporaryDirectory() as folder:
            with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
            db=Path(folder)/'http.db'
            p=subprocess.Popen([sys.executable,'run.py','--stage','8','--offline','--port',str(port),'--db',str(db)],cwd=Path(__file__).parent,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                root=f'http://127.0.0.1:{port}'
                def get(path='/'):
                    with urlopen(root+path,timeout=3) as r:return r.read().decode()
                for _ in range(60):
                    try:home=get();break
                    except OSError:time.sleep(.05)
                else:self.fail('无法启动服务')
                def post(path,data):
                    with urlopen(Request(root+path,data=urlencode(data).encode()),timeout=3) as r:return r.read().decode()
                def act(html,label,**extras):
                    form=next(f for f in Forms(html).forms if f[2]==label)
                    return post(form[0],{**form[1],**extras})
                a=act(home,'向客服咨询',order='B001',message='杯子坏了，周六送人')
                self.assertIn('周日',a);a=act(a,'确认提交换货');self.assertIn('待审批',a)
                a=get('/admin');self.assertIn('顾客诉求',a);self.assertIn('周六送人',a);self.assertIn('库存：2',a)
                self.assertIn('破损与办理资格：已核实', a)
                self.assertIn('查看申请时的政策', a)
                self.assertIn('整件换货必须经营者批准', a)
                old_id = next(form[1]['cid'] for form in Forms(a).forms if form[2] == '批准换货')
                act(a,'批准换货');a=act(get('/logistics'),'登记预留失败');self.assertIn('待重新协商',a)
                a=act(get('/admin'),'重新分析方案');self.assertIn('教学第二门店',a);self.assertIn('库存 1 件',a)
                a=act(a,'顾客确认新换货方案');self.assertIn('待审批',a);a=get('/admin');self.assertIn('已取消',a)
                self.assertIn('原申请编号：' + old_id, a)
                self.assertIn('S-B001-02', a)
                self.assertEqual(a.count('顾客诉求：杯子坏了，周六送人<br>'), 2)
                act(a,'批准换货');a=act(get('/logistics'),'登记预留');self.assertIn('已预留',a)
                a=act(get('/logistics'),'登记实际换货');self.assertIn('待顾客确认',a)
                a=act(get('/admin'),'核实顾客问题已解决');self.assertIn('已办结',a)
                a=act(get(),'查询办理进度',order='B001');self.assertIn('已办结',a);self.assertIn('已取消',a)
                print('HTTP 实测：待审批→待预留→待重新协商→新方案待审批→待预留→已预留→待顾客确认→已办结；原方案已取消')
            finally:p.terminate();p.wait(timeout=8)
if __name__=='__main__':unittest.main(verbosity=2)
