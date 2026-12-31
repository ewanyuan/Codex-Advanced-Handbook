"""真实模型：Responses API 工具调用，仅给出建议。离线模式是规则模拟，不冒充模型。"""
import json
from pathlib import Path
from errors import RuleError

def schema(name,description,fields):
    return {"type":"function","name":name,"description":description,"strict":True,"parameters":{"type":"object","properties":{k:{"type":"string"} for k in fields},"required":fields,"additionalProperties":False}}

def post(payload):
    from api_config import load_config, request_json, ConfigError
    try:
        key, model, _ = load_config()
        result = request_json(key, "/responses", {"model":model,"store":False,"include":["reasoning.encrypted_content"],**payload}, timeout=90)
        if not isinstance(result, dict):
            raise RuleError("模型返回格式异常，未生成咨询建议")
        result.setdefault("model", model)
        return result
    except ConfigError as ex:
        raise RuleError(str(ex)) from None

def _offline(service, order, message, calls):
    """规则分支只使用刚查到的教学资料，保留每次查询的参数与实际返回值。"""
    if any(w in message for w in ("适配", "兼容", "能不能使用", "能使用", "用哪个", "能不能用")):
        part = next((v for v in ("G1", "G2") if v in message.upper()), None)
        if part is None:
            return "请说明配件型号。未取得兼容依据前不能推荐。", ""
        match = service.compat(order["product"], order["batch"], part)
        calls.append({"name": "query_compat", "arguments": {"part": part}, "result": match})
        return f"{part}：{match['result']}；依据：{match['evidence']}。", ""
    if not (order["eligible"] and order["verified_damage"]):
        return "售后资格或破损事实尚未核实。请提供订单凭证和破损照片，由店员核对两项记录后再判断，暂不能提出办理申请。", ""
    urgent = any(w in message for w in ("周六", "今天", "明天", "出门", "急", "赶"))
    exchange = any(w in message for w in ("换货", "换新", "整杯", "杯身"))
    lid = "杯盖" in order.get("note", "") and "破损" in order.get("note", "")
    stock = order.get("store_stock")
    eta = order.get("shipment_eta") or "未知"
    if lid and not exchange:
        text = "订单记录显示杯盖破损，符合普通补寄条件，建议优先补寄杯盖，顾客确认后可申请补寄。"
        if "杯盖" not in message:
            text += "请确认是否只有杯盖损坏，如杯身也损坏需再核实。"
        if urgent:
            text += f"预计送达时间为{eta}，" + ("附近门店查询无库存。" if stock == 0 else "门店库存仍需核实。")
            text += "请先核实补寄时效，暂不能保证按时获得水杯。"
        return text, "补寄" if "杯盖" in message or "补寄" in message else ""
    if exchange or (urgent and eta == "周日" and (stock or 0) > 0):
        store = order.get("store", "附近门店")
        text = f"破损和办理资格已核实，普通快递预计{eta}送达，{store}的库存快照为{stock if stock is not None else '未知'}件。"
        if stock and stock > 0:
            text += "可考虑到店换货，须由顾客确认意向、经营者批准，再请门店实际预留。收到留货通知前请勿出发。"
        else:
            text += "门店暂无可确认库存，须先核实配送时效，整件换货须经营者批准。"
        return text, "换货" if stock or exchange else ""
    if any(w in message for w in ("补寄", "杯盖", "配件", "破")):
        return "订单已核实破损及资格，请确认是否属于普通配件补寄；确认配件和时效后才能提出补寄申请。", ""
    return "请说明损坏部位、需要补寄的配件或期望换货，以及希望解决的时间。", ""


def respond(service,order_id,message,live=False,transport=post):
    order = service.order(order_id)
    evidence = {"order": order["id"], "source": order.get("source"), "policy": "docs/policy.md"}
    log = []
    if not live:
        log.append({"name": "query_order", "arguments": {"order_id": order_id}, "result": order})
        text, proposal = _offline(service, order, message, log)
        return {"text": text, "proposal": proposal, "trace": [c["name"] for c in log],
                "calls": log, "evidence": evidence, "mode": "offline", "model": None}
    tools=[schema("query_order","读取本次选中的模拟订单",[]),schema("query_compat","查询所选订单商品和指定杯盖的兼容知识",["part"]),schema("propose_action","提出补寄或换货建议，只记录建议，不实际办理",["kind"])]
    policy=Path(__file__).with_name("docs").joinpath("policy.md").read_text(encoding="utf-8")
    ins=("你是售后咨询助手，全部是虚构教学订单。先查询订单，再理解顾客真正想解决的问题，结合如下现行规则回答。"
         "依订单记录的损坏部位选择方案：明确为杯盖破损应优先考虑普通补寄，泛称杯子坏了且损坏部位不清时先确认，不能直接推荐整件换货。"
         "顾客有时间要求时比较预计送达和门店库存；未知时效需核实，库存0不能承诺到店有货，库存快照不是预留。"
         "未核实资格或破损不提出办理；仅在顾客诉求明确且有依据时调用 propose_action。普通补寄须顾客确认，整件换货须顾客确认、经营者批准和门店实际预留。未收到门店留货通知前不得让顾客出发。"
         "不声称已经受理、预留、寄出或办结；简明、自然地回答顾客，列出待核实事项。不要编造业务事实。\n现行规则：\n"+policy)
    items=[{"role":"user","content":f"模拟订单 {order_id}；顾客诉求：{message}"}];trace=[];proposal=""
    for _ in range(6):
        res=transport({"instructions":ins,"input":items,"tools":tools,"parallel_tool_calls":False,**({"tool_choice":{"type":"function","name":"query_order"}} if not trace else {})})
        output=res.get("output",[])
        items.extend(output)
        calls=[x for x in output if x.get("type")=="function_call"]
        if not calls:
            content="".join(y.get("text","") for x in output if x.get("type")=="message" for y in x.get("content",[]) if y.get("type")=="output_text")
            if "query_order" not in trace or not content.strip():
                raise RuleError("模型未返回可核查的咨询结果；请重试")
            return {"text":content,"proposal":proposal,"trace":trace,"evidence":evidence,"mode":"live","model":res.get("model"),"calls":log}
        for call in calls:
            name = call.get("name")
            try:
                args = json.loads(call.get("arguments", "{}"))
            except (ValueError, TypeError):
                raise RuleError("模型返回的工具参数无法解析，请重试") from None
            if not isinstance(args, dict) or not call.get("call_id"):
                raise RuleError("模型返回的工具调用不完整，请重试")
            trace.append(name)
            if name=="query_order":answer=order
            elif name=="query_compat":answer=service.compat(order["product"],order["batch"],args.get("part",""))
            elif name=="propose_action":
                kind=args.get("kind")
                lid="杯盖" in order.get("note","") and "破损" in order.get("note","")
                explicit_exchange=any(w in message for w in ("换货","换新","整杯","杯身"))
                if ("query_order" in trace and kind in ("补寄","换货") and order["eligible"] and order["verified_damage"]
                    and not (kind=="换货" and lid and not explicit_exchange)
                    and not (kind=="补寄" and lid and "杯盖" not in message and "补寄" not in message)):
                    proposal=kind;answer={"suggestion":kind,"status":"等待顾客明确确认；"+("整件换货需经营者批准；" if kind=="换货" else "")+"此处无业务写入"}
                else:answer={"status":"拒绝建议：资格、业务依据或办理方式不满足条件"}
            else:answer={"error":"不支持该工具"}
            log.append({"name": name, "arguments": args, "result": answer})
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
    ins="你是教学商品咨询助手。先查询当前正式知识，只推荐已确认适配的配件；未确认的明确待核实。区分已确认、不适配和待核实，说明对应记录依据。价格库存仅在需求明确且有实际查询证据时提供。不办理订单、补寄或换货，不虚构商品信息。"
    items=[{"role":"user","content":f"型号 {product}，批次 {batch or '未知'}，咨询：{message}"}];trace=[]
    for _ in range(6):
        res=transport({"instructions":ins,"input":items,"tools":tools,"parallel_tool_calls":False,**({"tool_choice":{"type":"function","name":"list_compatible_parts"}} if not trace else {})})
        output=res.get("output",[]);items.extend(output)
        calls=[i for i in output if i.get("type")=="function_call"]
        if not calls:
            content="".join(y.get("text","") for x in output if x.get("type")=="message" for y in x.get("content",[]) if y.get("type")=="output_text")
            if "list_compatible_parts" not in trace or not content.strip():
                raise RuleError("模型未返回可核查的商品建议；请重试")
            return {"text":content,"trace":trace,"evidence":possibilities,"mode":"live"}
        for call in calls:
            n=call["name"];trace.append(n)
            answer=possibilities if n=="list_compatible_parts" else FIXTURES["products"] if n=="list_products" else {"error":"不支持"}
            log.append({"name": name, "arguments": args, "result": answer})
            items.append({"type":"function_call_output","call_id":call["call_id"],"output":json.dumps(answer,ensure_ascii=False)})
    raise RuleError("模型调用轮次达到上限")
