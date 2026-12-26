"""CH04-005 — real Responses API experiment, no model calls without --live."""
import argparse, csv, json, os, time, urllib.request, urllib.error, sys, getpass
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
ROWS = {r["department"]: {k: int(r[k]) for k in ("previous","current")} | {"department":r["department"]}
        for r in csv.DictReader((BASE/"departments.csv").open(encoding="utf-8"))}
IDS = list(ROWS)
def anomaly(r):
    return r["previous"] > 0 and 100*(r["previous"]-r["current"]) > 10*r["previous"]
EXPECTED = sorted(k for k,v in ROWS.items() if anomaly(v))
ROW_SCHEMA = {"type":"object","properties":{"department":{"type":"string"},"previous":{"type":"integer"},"current":{"type":"integer"}},"required":["department","previous","current"],"additionalProperties":False}
RESULT_SCHEMA = {"type":"object","properties":{"checked":{"type":"integer"},"anomalies":{"type":"array","items":ROW_SCHEMA}},"required":["checked","anomalies"],"additionalProperties":False}
PARAM = {"type":"object","properties":{"department":{"type":"string","enum":IDS}},"required":["department"],"additionalProperties":False}
QUERY = {"type":"function","name":"get_department","description":"查询一个部门上期、本期收入。每次返回一个部门。","parameters":PARAM,"strict":True}
TASK = "查询D01至D20全部20个部门的上期、本期收入，找出下降严格超过10%的部门（等于10%不算），返回checked（实际覆盖部门数量）和anomalies（每条含department、previous、current）。缺少数据须据实报告，不能猜测。"
LABELS = {"A":"模型直接组织","B":"调用预先封装的分析工具","C":"官方 Programmatic Tool Calling"}
def config(group):
    if group=="A": return [QUERY],TASK+" 请逐部门调用查询工具，然后判断。"
    if group=="B": return [{"type":"function","name":"analyze_departments","description":"查询全部20个部门，筛出下降严格超过10%的部门，返回覆盖数和异常明细。","parameters":{"type":"object","properties":{},"required":[],"additionalProperties":False},"strict":True}],TASK+" 请调用已有分析工具。"
    return [QUERY|{"output_schema":ROW_SCHEMA,"allowed_callers":["programmatic"]},{"type":"programmatic_tool_calling"}],TASK+" 必须使用programmatic_tool_calling生成JavaScript程序；程序只通过tools.get_department查询，逐部门查询一次，利用循环和严格不等式筛选，使用text(JSON.stringify({checked,anomalies}))输出覆盖和异常明细。最后按结果回答。"
class Data:
    def __init__(self): self.reads=[]
    def read(self,department):
        if department not in ROWS: raise ValueError("未知部门")
        self.reads.append(department)
        return dict(ROWS[department])
    def execute(self,name,args):
        if name=="get_department" and set(args)=={"department"}: return self.read(args["department"])
        if name=="analyze_departments" and not args:
            rows=[self.read(k) for k in IDS]
            return {"checked":len(rows),"anomalies":[r for r in rows if anomaly(r)]}
        raise ValueError("不允许的工具或参数")
def valid(value):
    if not isinstance(value,dict) or set(value)!={"checked","anomalies"} or value["checked"]!=20 or not isinstance(value["anomalies"],list): return False
    try:
        rows=value["anomalies"]
        return sorted(r["department"] for r in rows)==EXPECTED and all(r==ROWS[r["department"]] for r in rows)
    except (KeyError,TypeError): return False
def api(payload,key):
    req=urllib.request.Request("https://api.openai.com/v1/responses",data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=120) as f:return json.load(f)
    except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP {e.code}: "+e.read(3000).decode(errors="replace")) from None
def run(group,model,send,folder,mode):
    folder.mkdir(parents=True,exist_ok=False)
    data=Data(); tools,prompt=config(group); inp=[{"role":"user","content":prompt}]
    log=[]; calls=[]; programs=set(); completed=set(); valid_programs=set(); nested=[]; usages=[]; answer=None; error=None
    start=time.monotonic()
    try:
        for turn in range(30):
            payload={"model":model,"store":False,"include":["reasoning.encrypted_content"],"input":inp,"tools":tools,
                     "text":{"format":{"type":"json_schema","name":"department_result","schema":RESULT_SCHEMA,"strict":True}}}
            response=send(payload); log.append(response); usages.append(response.get("usage") or {})
            (folder/"responses.json").write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding="utf-8")
            if response.get("status") in ("incomplete","failed","cancelled"):
                raise RuntimeError("API未完成："+str(response.get("incomplete_details") or response.get("error") or response.get("status")))
            items=response.get("output",[]); inp.extend(items); pending=[q for q in items if q.get("type")=="function_call"]
            for q in items:
                if q.get("type")=="program": programs.add(q.get("call_id"))
                if q.get("type")=="program_output" and q.get("status")=="completed":
                    completed.add(q.get("call_id"))
                    try:
                        if valid(json.loads(q["result"])): valid_programs.add(q.get("call_id"))
                    except (ValueError,KeyError,TypeError): pass
            for q in pending:
                if len(calls)>=40: raise RuntimeError("达到工具调用安全上限40")
                caller=q.get("caller")
                if group=="C" and (not isinstance(caller,dict) or caller.get("caller_id") not in programs):
                    raise RuntimeError("C组未获得有效的program调用关联")
                if group!="C" and caller and caller.get("caller_id") in programs: raise RuntimeError("非C组出现程序调用")
                try:
                    if q["name"] not in {t.get("name") for t in tools}: raise ValueError("本组没有这个工具")
                    value=data.execute(q["name"],json.loads(q["arguments"]))
                except (KeyError,ValueError,TypeError) as exc: value={"error":str(exc)}
                item={"type":"function_call_output","call_id":q["call_id"],"output":json.dumps(value,ensure_ascii=False)}
                if caller is not None:item["caller"]=caller
                calls.append({"request":q,"response":value}); inp.append(item)
                if group=="C": nested.append(caller["caller_id"])
            (folder/"calls.json").write_text(json.dumps(calls,ensure_ascii=False,indent=2),encoding="utf-8")
            if pending:continue
            messages=[q for q in items if q.get("type")=="message" and q.get("role")=="assistant"]
            if messages:
                raw="".join(c.get("text","") for q in messages for c in q.get("content",[]) if c.get("type")=="output_text")
                answer=json.loads(raw);break
            if not items:raise RuntimeError("API没有返回可继续的项目")
        else:raise RuntimeError("达到模型请求上限30，未得到最终结果")
    except Exception as exc:error=str(exc)
    route_ok=(group=="A" and len(calls)==20 and all(c["request"]["name"]=="get_department" for c in calls) or
              group=="B" and len(calls)==1 and calls[0]["request"]["name"]=="analyze_departments" or
              group=="C" and len(calls)==20 and len(nested)==20 and set(nested)<=completed and programs and valid_programs and set(nested)&valid_programs)
    result={"模式":mode,"组":group,"方式":LABELS[group],"模型":model,"底层查询次数":len(data.reads),"覆盖部门":len(set(data.reads)),
            "模型直接工具次数":sum(1 for c in calls if not (c["request"].get("caller") or {}).get("caller_id") in programs),"程序内工具次数":len(nested),
            "API请求次数":len(log),"程序执行次数":len(programs),"程序完成次数":len(completed),
            "输入Token":sum(u.get("input_tokens",0) or 0 for u in usages) if any(usages) else None,
            "输出Token":sum(u.get("output_tokens",0) or 0 for u in usages) if any(usages) else None,
            "耗时秒":round(time.monotonic()-start,3),"最终结果":answer,
            "通过":bool(not error and route_ok and len(data.reads)==20 and set(data.reads)==set(IDS) and valid(answer)),
            "错误":error}
    (folder/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result
def fixture(group):
    """Deterministic protocol fixture, not a model response or timing benchmark."""
    pc="test_program"
    def call(name,args,i,caller=None):
        q={"type":"function_call","call_id":f"test_{i}","name":name,"arguments":json.dumps(args)}
        if caller:q["caller"]=caller
        return q
    def send(payload):
        if not any(q.get("type")=="function_call_output" for q in payload["input"]):
            if group=="A": output=[call("get_department",{"department":k},i) for i,k in enumerate(IDS)]
            elif group=="B":output=[call("analyze_departments",{},1)]
            else:output=[{"type":"program","call_id":pc,"code":"TEST FIXTURE — NOT MODEL-GENERATED","fingerprint":"test"}]+[call("get_department",{"department":k},i,{"type":"program","caller_id":pc}) for i,k in enumerate(IDS)]
        else:
            outputs=[q for q in payload["input"] if q.get("type")=="function_call_output"]
            if group=="C":assert all(q["caller"]["caller_id"]==pc for q in outputs)
            if group=="B": result=json.loads(outputs[0]["output"])
            else:
                rows=[json.loads(q["output"]) for q in outputs]
                result={"checked":len(rows),"anomalies":[r for r in rows if anomaly(r)]}
            output=([{"type":"program_output","call_id":pc,"status":"completed","result":json.dumps(result)}] if group=="C" else [])+[{"type":"message","role":"assistant","content":[{"type":"output_text","text":json.dumps(result)}]}]
        return {"status":"completed","output":output}
    return send
def main():
    p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");p.add_argument("--group",choices=["A","B","C","all"],default="all");p.add_argument("--model",default=os.getenv("OPENAI_MODEL"));p.add_argument("--out",type=Path);a=p.parse_args()
    if a.live:
        key=os.getenv("OPENAI_API_KEY")
        if not key and sys.stdin.isatty():key=getpass.getpass("输入OpenAI API密钥（不回显，不保存）：").strip()
        if not a.model and sys.stdin.isatty():a.model=input("输入支持Programmatic Tool Calling的API模型ID：").strip()
        if not key or not a.model:p.error("真实API需OPENAI_API_KEY及OPENAI_MODEL（模型须支持程序化工具调用）；可能计费。")
        print("真实API可能计费；同一模型、各组最多30次API请求/40次工具调用。",flush=True)
    root=a.out or BASE/"runs"/datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    root.mkdir(parents=True,exist_ok=False)
    mode="真实 Responses API" if a.live else "离线协议测试（非模型实测）"
    print(mode); results=[]
    for group in ("ABC" if a.group=="all" else a.group):
        r=run(group,a.model if a.live else "无模型",lambda p:api(p,key),root/group,mode) if a.live else run(group,"无模型",fixture(group),root/group,mode)
        results.append(r); print(json.dumps(r,ensure_ascii=False,indent=2),flush=True)
    fields=[k for k in results[0] if k!="最终结果"]
    with (root/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(results)
    print("记录位置:",root)
    return 0 if all(r["通过"] for r in results) else 1
if __name__=="__main__":raise SystemExit(main())
