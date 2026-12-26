# 教学用 Responses API 函数工具。默认仅离线验证执行层；--live 才会调用模型并可能计费。
import argparse,json,os,sys,shlex,subprocess,urllib.request
from pathlib import Path
from net_sales import calculate
BASE=Path(__file__).resolve().parent
def call(name,args):
    if name=='shell_command':
        parts=shlex.split(args['command'])
        if args['workdir'] not in ('.',str(BASE)) or len(parts)!=6 or parts[0] not in ('python','python3') or parts[1]!='net_sales.py' or parts[2]!='--sales-cents' or parts[4]!='--returns-cents':
            raise ValueError('只允许执行指定本地计算脚本')
        r=subprocess.run([sys.executable,*parts[1:]],cwd=BASE,capture_output=True,text=True,check=True)
        return json.loads(r.stdout)
    if name=='calculate':return calculate(args['a'],args['b'])
    if name=='calculate_net_sales':return calculate(**args)
    raise ValueError('未知工具')
def main():
    p=argparse.ArgumentParser();p.add_argument('--live',action='store_true');p.add_argument('--variant',choices=['A','B','C','shell'],default='C');p.add_argument('--repeat',type=int,default=1);p.add_argument('--out',default='results.json');a=p.parse_args()
    tool=json.loads((BASE/f'tool_{a.variant}.json').read_text());tasks=json.loads((BASE/'tasks.json').read_text())
    if not a.live:
        actual=[]
        for name,args in [('shell_command',{'command':'python net_sales.py --sales-cents 10000 --returns-cents 1000','workdir':'.'}),('calculate_net_sales',{'sales_cents':10000,'returns_cents':1000}),('calculate_net_sales',{'sales_cents':0,'returns_cents':500}),('calculate_net_sales',{'sales_cents':-1,'returns_cents':0})]:
            try:r=call(name,args)
            except (ValueError,subprocess.CalledProcessError) as e:r={'error':str(e)}
            actual.append({'request':{'name':name,'arguments':args},'response':r})
        assert [x['response'].get('net_cents') for x in actual[:3]]==[9000,9000,-500] and 'error' in actual[3]['response']
        print(json.dumps({'mode':'离线执行层验证，非模型调用','actual':actual},ensure_ascii=False,indent=2));return
    key=os.environ.get('OPENAI_API_KEY');model=os.environ.get('OPENAI_MODEL')
    if not key or not model:raise SystemExit('请先在本地设置 OPENAI_API_KEY 和 OPENAI_MODEL；真实 API 可能计费')
    logs=[]
    for rep in range(a.repeat):
        for task in tasks:
            inp=[{'role':'user','content':task['prompt']}];events=[]
            for turn in range(5):
                payload={'model':model,'input':inp,'tools':[tool]}
                req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
                with urllib.request.urlopen(req,timeout=120) as f:res=json.load(f)
                events.append(res);items=res.get('output',[]);inp.extend(items);calls=[x for x in items if x.get('type')=='function_call']
                if not calls:break
                for q in calls:
                    try:value=call(q['name'],json.loads(q['arguments']))
                    except (ValueError,TypeError,KeyError,subprocess.CalledProcessError) as e:value={'error':str(e)}
                    inp.append({'type':'function_call_output','call_id':q['call_id'],'output':json.dumps(value,ensure_ascii=False)})
            logs.append({'task':task,'repeat':rep,'model':model,'variant':a.variant,'events':events,'input_and_tool_results':inp})
            Path(a.out).write_text(json.dumps(logs,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
