"""可选真实模型：Responses API 工具调用，仅给出建议。离线模式是规则模拟，不冒充模型。"""
import json,os,urllib.request,urllib.error
from errors import RuleError

def schema(name,description,fields):
    return {"type":"function","name":name,"description":description,"strict":True,"parameters":{"type":"object","properties":{k:{"type":"string"} for k in fields},"required":fields,"additionalProperties":False}}

def post(payload):
    key=os.environ.get("OPENAI_API_KEY")
    model=os.environ.get("OPENAI_MODEL")
    if not key or not model:raise RuleError("真实模型模式需设置 OPENAI_API_KEY 和 OPENAI_MODEL")
    req=urllib.request.Request("https://api.openai.com/v1/responses",data=json.dumps({"model":model,"store":False,**payload}).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)
    except urllib.error.HTTPError as ex:raise RuleError(f"模型接口 HTTP {ex.code}，检查模型名称、权限与额度") from None
    except (OSError,ValueError):raise RuleError("模型连接或返回格式异常；未执行任何业务写入") from None

def respond(service,order_id,message,live=False,transport=post):
    order=service.order(order_id)
    if not live:
        if any(w in message for w in ("适配","兼容","能不能使用","能使用","用哪个","能不能用")):
            part=next((v for v in ("G1","G2") if v in message.upper()),None)
            if part is None:
                return {"text":"请说明配件型号。未取得兼容依据前不能推荐。","proposal":"","trace":["query_order"]}
            k=service.compat(order["product"],order["batch"],part)
            return {"text":f"{part}：{k['result']}；依据：{k['evidence']}。","proposal":"","trace":["query_order","query_compat"]}
        if "换货" in message or "换新" in message or (order.get("shipment_eta")=="周日" and "周六" in message and (order.get("store_stock") or 0)>0):kind="换货"
        elif any(w in message for w in ("补寄","杯盖","配件","破")):kind="补寄"
        else:return {"text":"请说明需要补寄杯盖还是整件换货。","proposal":"","trace":[]}
        if not(order["eligible"] and order["verified_damage"]):
            return {"text":"该订单尚未核实办理资格或破损情况，需要人工核实；不允许直接提交。","proposal":"","trace":["query_order"]}
        return {"text":f"已读取订单 {order_id}。"+(f"预计配送{order.get('shipment_eta')}，门店查询库存{order.get('store_stock')}件；仍须核实预留。 " if kind=="换货" and order.get("store_stock") else "")+f"建议申请{kind}。"+("整件换货须经营者批准。" if kind=="换货" else "顾客确认后可提交普通补寄申请。"),"proposal":kind,"trace":["query_order","propose_action"]}
    tools=[schema("query_order","读取本次选中的模拟订单",[]),schema("query_compat","查询所选订单商品和指定杯盖的兼容知识",["part"]),schema("propose_action","提出补寄或换货建议，只记录建议，不实际办理",["kind"])]
    ins="你是教学模拟售后客服。先使用 query_order 读取客观事实。只能提出建议，不能批准或声称已办理。若未核实资格或破损情况，不提出办理。需要业务办理时调用 propose_action(kind=补寄 或 换货)。需要人工审批时明确说明。不要编造业务事实。"
    items=[{"role":"user","content":f"模拟订单 {order_id}；顾客诉求：{message}"}];trace=[];proposal=""
    for _ in range(6):
        res=transport({"instructions":ins,"input":items,"tools":tools,"parallel_tool_calls":False})
        output=res.get("output",[])
        items.extend(output)
        calls=[x for x in output if x.get("type")=="function_call"]
        if not calls:
            content="".join(y.get("text","") for x in output if x.get("type")=="message" for y in x.get("content",[]) if y.get("type")=="output_text")
            return {"text":content or "模型未返回说明，请重新尝试。","proposal":proposal,"trace":trace}
        for call in calls:
            name=call.get("name");args=json.loads(call.get("arguments","{}"));trace.append(name)
            if name=="query_order":answer=order
            elif name=="query_compat":answer=service.compat(order["product"],order["batch"],args.get("part",""))
            elif name=="propose_action":
                kind=args.get("kind")
                if kind in ("补寄","换货") and order["eligible"] and order["verified_damage"]:
                    proposal=kind;answer={"suggestion":kind,"status":"等待顾客明确确认；此处无业务写入"}
                else:answer={"status":"拒绝建议：资格未核实或动作不支持"}
            else:answer={"error":"不支持该工具"}
            items.append({"type":"function_call_output","call_id":call["call_id"],"output":json.dumps(answer,ensure_ascii=False)})
    raise RuleError("模型工具调用轮次达到上限；未执行任何业务写入")

def advise(service,product,batch,message,live=False,transport=post):
    possibilities=service.candidates(product,batch)
    if not live:
        matched=[r["part"] for r in possibilities if r["result"]=="适配"]
        pending=[r["part"] for r in possibilities if r["result"]=="待核实"]
        text=("已核实可以使用："+ "、".join(matched)+"。" if matched else "目前没有足够依据推荐配件。") + (" 尚需核实："+ "、".join(pending)+"。" if pending else "")
        return {"text":text,"trace":["list_compatible_parts"],"evidence":possibilities}
    tools=[schema("list_compatible_parts","按用户给定型号与批次查询全部配件兼容记录",[]),schema("list_products","查询教学商品属性、价格与库存",[])]
    from service import FIXTURES
    ins="你是教学商品咨询助手。必须先查询工具，只有适配结论和价格库存有证据才推荐；待核实不能推荐。不办理订单、补寄或换货，不虚构商品信息。"
    items=[{"role":"user","content":f"型号 {product}，批次 {batch or '未知'}，咨询：{message}"}];trace=[]
    for _ in range(6):
        res=transport({"instructions":ins,"input":items,"tools":tools,"parallel_tool_calls":False})
        output=res.get("output",[]);items.extend(output)
        calls=[i for i in output if i.get("type")=="function_call"]
        if not calls:
            content="".join(y.get("text","") for x in output if x.get("type")=="message" for y in x.get("content",[]) if y.get("type")=="output_text")
            return {"text":content or "模型未返回说明","trace":trace,"evidence":possibilities}
        for call in calls:
            n=call["name"];trace.append(n)
            answer=possibilities if n=="list_compatible_parts" else FIXTURES["products"] if n=="list_products" else {"error":"不支持"}
            items.append({"type":"function_call_output","call_id":call["call_id"],"output":json.dumps(answer,ensure_ascii=False)})
    raise RuleError("模型调用轮次达到上限")
