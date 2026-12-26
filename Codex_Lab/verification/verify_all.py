from pathlib import Path
import subprocess,sys,json,csv,os,tempfile,time,shutil,hashlib,sqlite3
from urllib.request import urlopen,Request
from urllib.parse import urlencode
from lxml.html import fromstring
ROOT=Path(__file__).resolve().parent.parent;V=ROOT/'verification';V.mkdir(exist_ok=True)
checks=[]
def check(name,fn):
    result=fn();checks.append({'check':name,'result':result});print(name,result,flush=True)
def run(n,*args):
    return subprocess.run([sys.executable,*args],cwd=ROOT/f'ch{n:02}'/'checkpoint',text=True,encoding='utf-8',capture_output=True,check=True)
def test(n,*mods):
    p=run(n,'-m','unittest','-v',*mods)
    (V/f'ch{n:02}_unit.txt').write_text(p.stdout+p.stderr,encoding='utf-8');return p.stderr.splitlines()[-1]
def data():
    def rows(p):
        with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
    orig=rows(ROOT/'ch02/materials/顾客留言.csv');out=rows(ROOT/'ch02/checkpoint/顾客留言整理表_人工参考.csv')
    assert len(orig)==len(out)==20 and all(all(a[k]==b[k] for k in a) for a,b in zip(orig,out))
    return '20条原始记录全部保留，编号和内容逐项一致（人工参考，非模型实测）'
check('02 数据',data)
def context():
    f=json.loads((ROOT/'ch03/checkpoint/fixtures.json').read_text());o={x['id']:x for x in f['orders']}
    assert o['A001']['eligible'] and o['A001']['verified_damage'] and o['B001']['store_stock']==2 and o['B001']['shipment_eta']=='周日' and not o['C001']['eligible']
    assert not any(k['product']=='C500' and k['batch']=='B' and k['part']=='G1' for k in f['knowledge'])
    return 'A001/B001/C001及缺失K04四组依据与资料一致'
check('03 业务资料',context)
for n,mods in [(4,('test_readtools',)),(5,('test_readtools','test_agent')),(6,('test_readtools','test_agent')),(7,('test_readtools','test_agent')),(8,('test_readtools','test_lab')),(9,('test_readtools','test_lab')),(10,('test_readtools','test_lab'))]:
    check(f'{n:02} 自动验收',lambda n=n,mods=mods:test(n,*mods))
def cli():
    p=run(5,'start.py','--offline','--order','B001','--message','杯子坏了周六出门')
    assert '规则模拟' in p.stdout and '周日' in p.stdout and '换货' in p.stdout
    (V/'ch05_cli.txt').write_text(p.stdout);return '实际输出包含周日送达、门店库存和换货审批'
check('05 命令行',cli)
def txt(p):return ' '.join(p.text_content().split())
procs=[];tmp=tempfile.TemporaryDirectory()
def get(p,path='/'):
    with urlopen(f'http://127.0.0.1:{p}'+path,timeout=4) as r:return fromstring(r.read().decode())
def post(p,page,path='',**kwargs):
    csrf=page.xpath('//input[@name="csrf"]/@value')
    data={'csrf':csrf[0],**kwargs} if csrf else kwargs
    with urlopen(Request(f'http://127.0.0.1:{p}/'+path,data=urlencode(data).encode()),timeout=4) as r:return fromstring(r.read().decode())
def act(p,page,path,button):
    f=page.xpath('//form[button[text()=$b]]',b=button)[0]
    return post(p,page,path,**{x.get('name'):x.get('value','') for x in f.xpath('.//input[@type="hidden"]') if x.get('name')!='csrf'})
def serve(n,p,app=None):
    if app is None:
        cmd=[sys.executable,'start.py','--port',str(p),'--no-browser','--offline']
    else:
        cmd=[sys.executable,'run.py','--stage',str(n),'--app',app,'--port',str(p),'--db',str(Path(tmp.name)/f'ch{n}.db'),'--offline']
    proc=subprocess.Popen(cmd,cwd=ROOT/f'ch{n:02}'/'checkpoint',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);procs.append(proc)
    for i in range(90):
        try:get(p);return
        except OSError:time.sleep(.06)
    raise RuntimeError(f'launch failure {n}')
try:
    for n,p,app in [(6,18760,None),(7,18761,None),(8,18762,'customer'),(9,18763,'customer'),(10,18764,'customer'),(10,18765,'advisor')]:serve(n,p,app)
    for n,p in [(6,18760),(7,18761)]:
        a=post(p,get(p),order='B001',message='杯子坏了周六出门'); b=post(p,get(p),order='C001',message='杯盖破了补寄'); c=post(p,get(p),order='A001',message='杯子坏了，周六要出门'); assert all(x in txt(c) for x in ('补寄','杯盖','无库存','未知','核实'))
        assert '周日' in txt(a) and '核实' in txt(b)
        assert '不提交申请' in txt(a) and not a.xpath('//button[contains(text(),"确认提交")]')
        (V/f'ch{n:02}_response.html.txt').write_text(__import__('lxml').etree.tostring(a,encoding='unicode',method='html'),encoding='utf-8')
        checks.append({'check':f'{n:02} HTTP','result':'B001建议/库存/时限，C001未核实，只读界面实际返回'})
    p=18762
    a=post(p,get(p),'chat',order='A001',message='杯盖破了可以补寄吗')
    assert '建议申请补寄' in txt(a) and '暂无记录' in txt(get(p,'/records'))
    a=act(p,a,'confirm','确认提交补寄');assert '待寄出' in txt(a)
    checks.append({'check':'08 补寄','result':'咨询未写入，顾客确认后待寄出；真实模拟记录已创建'})
    a=post(p,get(p),'chat',order='B001',message='杯子坏了周六出门');a=act(p,a,'confirm','确认提交换货')
    assert '待审批' in txt(a) and 'B001 换货' not in txt(get(p,'/records'))
    a=act(p,get(p,'/admin'),'admin-action','批准换货');assert '待预留' in txt(a)
    a=act(p,get(p,'/logistics'),'logistics-action','登记预留');assert '已预留' in txt(a)
    a=act(p,get(p,'/logistics'),'logistics-action','登记实际换货');assert '待顾客确认' in txt(a)
    a=act(p,get(p,'/admin'),'admin-action','核实顾客问题已解决');assert '已办结' in txt(a)
    checks.append({'check':'08 换货','result':'审批前未实际受理，批准→预留→换货→确认→办结实际通过'})
    for p,n,result in [(18762,8,['1','2']),(18763,9,['1','1'])]:
        a=post(p,get(p,'/experiment'),'experiment',fault='after')
        assert a.xpath('//div[@class="metric"]/b/text()')==result
        checks.append({'check':f'{n:02} 重试记录','result':'→'.join(result),'response':txt(a)})
    p=18763
    a=post(p,get(p),'chat',order='B001',message='换货');a=act(p,a,'confirm','确认提交换货')
    a=act(p,get(p,'/monitor'),'due','将检查时间设为已到达');a=act(p,get(p,'/monitor'),'scan','运行一次待办检查')
    assert '本次检查发现 1 项' in txt(a)
    db=str(Path(tmp.name)/'ch9.db')
    proc=run(9,'scan_once.py','--db',db);assert len(json.loads(proc.stdout))==1
    checks.append({'check':'09 待办','result':'实际Web待办数1，独立命令扫描同一数据库为1'})
    p,q=18764,18765
    before=post(p,get(p),'compat',product='C500',batch='B',part='G1')
    before2=post(q,get(q),'advise',product='C500',batch='B',message='水杯可以用哪个杯盖')
    assert '待核实' in txt(before) and '尚需核实：G1' in txt(before2)
    a=act(p,get(p,'/knowledge'),'publish','发布教学确认单 K04')
    assert '当前正式知识版本：2' in txt(a)
    after=post(p,get(p),'compat',product='C500',batch='B',part='G1')
    after2=post(q,get(q),'advise',product='C500',batch='B',message='水杯可以用哪个杯盖')
    assert '教学配件确认单 K04' in txt(after) and '已核实可以使用：G1、G2' in txt(after2)
    checks.append({'check':'10 同源知识','result':'发布前待核实，发布后两个进程同时取得已确认K04','before':txt(before),'after':txt(after),'advisor_after':txt(after2)})
finally:
    for proc in procs:proc.terminate()
    for proc in procs:proc.wait(timeout=8)
    tmp.cleanup()
(V/'验证结果.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print("ALL",len(checks))
