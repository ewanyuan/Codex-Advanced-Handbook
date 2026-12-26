"""最小本地 STDIO MCP 教学服务；一行一条 JSON-RPC，stdout 只输出协议消息。"""
import sys,json
from readtools import query_order,query_compat
def shape(n,d,fields):
    return {"name":n,"description":d,"inputSchema":{"type":"object","properties":{x:{"type":"string"} for x in fields},"required":fields,"additionalProperties":False}}
tools=[shape("query_order","根据编号读取模拟订单事实",["order_id"]),shape("query_compat","查询配件确认关系",["product","batch","part"])]
def handle(m):
    if "id" not in m:return None
    ident=m["id"];method=m.get("method");params=m.get("params",{})
    try:
        if method=="initialize":
            v=params.get("protocolVersion","2025-11-25")
            result={"protocolVersion":v if v in {"2024-11-05","2025-03-26","2025-06-18","2025-11-25"} else "2025-11-25","capabilities":{"tools":{}},"serverInfo":{"name":"shop-readonly","version":"1.0"}}
        elif method=="ping":result={}
        elif method=="tools/list":result={"tools":tools}
        elif method=="tools/call":
            name=params.get("name");args=params.get("arguments",{})
            if name=="query_order":value=query_order(**args)
            elif name=="query_compat":value=query_compat(**args)
            else:raise ValueError("不支持的工具")
            result={"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}],"isError":bool(value.get("error"))}
        else:return {"jsonrpc":"2.0","id":ident,"error":{"code":-32601,"message":"Method not found"}}
        return {"jsonrpc":"2.0","id":ident,"result":result}
    except (TypeError,ValueError,KeyError):
        return {"jsonrpc":"2.0","id":ident,"error":{"code":-32602,"message":"Invalid params"}}
for line in sys.stdin:
    try:
        m=json.loads(line);r=handle(m)
        if r is not None:print(json.dumps(r,ensure_ascii=True),flush=True)
    except (ValueError,TypeError,KeyError):print(json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Parse error"}}),flush=True)
