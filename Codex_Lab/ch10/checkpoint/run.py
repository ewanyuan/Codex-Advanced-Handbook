"""本地教学 Web 应用，只监听回环地址。Python 3.10+，无需第三方包。"""
import argparse,html,json,secrets,sys,os
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from service import Service,RuleError,ORDERS,FIXTURES
from agent import respond,advise
from workflow import Blocked

BASE=Path(__file__).resolve().parent
E=lambda x:html.escape(str(x),quote=True)
CSS="""*{box-sizing:border-box}body{margin:0;font-family:system-ui,'Microsoft YaHei','Noto Sans CJK SC',sans-serif;background:#f1f5f9;color:#172336;line-height:1.6;font-size:15px}header{background:#16283e;color:white;padding:18px 28px;display:flex;align-items:center;justify-content:space-between;gap:14px}header strong{font-size:22px;font-weight:650}header small{color:#c5d7e9}nav{background:white;border-bottom:1px solid #d8e1e9;padding:10px 28px;display:flex;gap:16px;flex-wrap:wrap}nav a{color:#235371;text-decoration:none;padding:8px 12px;border-radius:6px}nav a.current{color:white;background:#145d65}main{max-width:1160px;margin:22px auto;padding:0 20px}h1{font-size:25px;margin:0 0 9px}h2{font-size:19px;margin:0 0 12px}p{margin:7px 0 15px}section{background:white;border:1px solid #d8e1e9;border-radius:10px;padding:22px;margin:15px 0;overflow:auto}label{display:block;color:#334155;font-weight:600;margin:8px 0 4px}input,select,textarea{font:inherit;width:100%;border:1px solid #aebfca;border-radius:6px;padding:9px;background:white}textarea{min-height:76px;resize:vertical}button{font:inherit;border:0;border-radius:6px;background:#145d65;color:white;padding:9px 15px;cursor:pointer;font-weight:600;margin:5px 4px 5px 0}button.secondary{background:#e3edf0;color:#164451}button.warn{background:#9d3434}.row{display:flex;gap:20px;flex-wrap:wrap}.row>div{flex:1;min-width:180px}.inline{display:inline}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;border-bottom:1px solid #dce5ed;padding:10px;vertical-align:top}th{background:#eaf0f5;color:#334155}td{overflow-wrap:anywhere}.notice{background:#e2f1ef;border-left:4px solid #14716e;padding:12px 16px;border-radius:4px}.error{background:#feeaea;border-color:#b63f3f}.tag{background:#e2f1ef;color:#145d65;font-size:13px;border-radius:12px;padding:2px 8px}.muted{font-size:13px;color:#52657a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.metric{background:#f0f5f8;border-radius:8px;padding:14px}.metric b{display:block;font-size:27px;color:#145d65}pre{white-space:pre-wrap}footer{max-width:1160px;margin:12px auto;padding:0 20px;color:#52657a;font-size:13px}a{color:#145d65}"""
def table(headers,rows):
    if not rows:return '<p class="muted">暂无记录</p>'
    return '<table><thead><tr>'+''.join(f'<th>{E(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def field(name,value):return f'<input type="hidden" name="{E(name)}" value="{E(value)}">'

class Handler(BaseHTTPRequestHandler):
    def log_message(self,format,*args):print("%s - %s"%(self.address_string(),format%args),flush=True)
    def form(self,action,body,cls=""):
        return f'<form class="{cls}" method="post" action="/{action}">{field("csrf",self.server.csrf)}{body}</form>'
    def btn(self,action,label,values={},cls="secondary"):
        return self.form(action,''.join(field(k,v) for k,v in values.items())+f'<button class="{cls}">{E(label)}</button>',"inline")
    def send(self,text,page="/",status=200):
        s=self.server;nav=[("/","顾客咨询"),("/admin","经营者后台"),("/logistics","模拟业务后台"),("/records","业务记录")]
        if s.svc.stage>=9:nav+=[("/experiment","故障实验"),("/monitor","运行管理")]
        elif s.svc.stage==8:nav+=[("/experiment","故障实验（基线）")]
        if s.svc.stage>=9:nav+=[("/knowledge","知识管理")]
        if s.app=="advisor":nav=[("/","商品选购")]
        navhtml=''.join(f'<a class="{"current" if page==p else ""}" href="{p}">{label}</a>' for p,label in nav)
        label="商品咨询助手" if s.app=="advisor" else "AI 售后客服"
        mode="真实模型（API，可能计费）" if s.live else "规则模拟（不调用模型）"
        payload=f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{label}</title><style>{CSS}</style><header><strong>{label}</strong><small>第{s.svc.stage}章检查点 · {mode}</small></header><nav>{navhtml}</nav><main>{text}</main><footer>教学模拟环境 · 所有订单、商品、库存及业务记录均为虚构数据 · 仅限本机使用</footer></html>'.encode()
        self.send_response(status);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
    def compat_form(self,advisor=False):
        path="compat"
        return self.form(path,'<div class="row"><div><label>水杯型号</label><input name="product" value="C500" required></div><div><label>生产批次</label><select name="batch"><option>A</option><option>B</option><option value="">尚不清楚</option></select></div><div><label>杯盖型号</label><select name="part"><option>G1</option><option>G2</option></select></div></div><button>查询兼容性</button>')
    def home(self,result="",order="A001"):
        s=self.server;svc=s.svc
        if s.app=="advisor":
            self.send('<h1>商品选购与配件咨询</h1><section><h2>配件选购建议</h2>'+self.form("advise",'<div class="row"><div><label>水杯型号</label><input name="product" value="C500" required></div><div><label>生产批次</label><select name="batch"><option>A</option><option>B</option><option value="">尚不清楚</option></select></div></div><label>顾客诉求</label><textarea name="message" required placeholder="例如：我想给家里的水杯配个新杯盖"></textarea><button>咨询商品助手</button>')+result+'</section><section><h2>检查杯盖是否适配</h2>'+self.compat_form(True)+'</section><section><h2>当前模拟商品</h2>'+table(["型号","名称","价格（元）","库存"],[[E(p[k]) for k in ("id","name","price","stock")] for p in FIXTURES["products"]])+'</section>')
            return
        opts=''.join(f'<option value="{k}" {"selected" if k==order else ""}>{E(k)} · {E(v["note"])}</option>' for k,v in ORDERS.items() if k!="L001")
        body='<h1>顾客咨询</h1><p>选择模拟订单，描述问题；只有在你明确确认建议后，程序才会创建业务申请。</p><section>'+self.form("chat",f'<label>模拟订单</label><select name="order">{opts}</select><label>顾客诉求</label><textarea name="message" required placeholder="例如：杯盖破了，可以补寄一个吗？"></textarea><button>向客服咨询</button>')+result+'</section>'
        body+='<section>'+self.form("progress",f'<label>查询实际办理进度</label><select name="order">{opts}</select><button>查询办理进度</button>')+'</section>'
        if svc.stage>=9:body+='<section><h2>配件兼容性查询</h2>'+self.compat_form()+'</section>'
        self.send(body)
    def admin(self,notice=""):
        svc=self.server.svc;rows=svc.query("SELECT * FROM cases ORDER BY rowid DESC")
        data=[]
        for r in rows:
            vals=self.guard(r["id"]);act=""
            ledger=svc.case(r["id"])
            if r["state"]=="待预留":
                act=self.form("admin-action","".join(field(k,v) for k,v in vals.items())+
                    field("action","contact")+'<label>经手店员<input name="actor_name" value="小李" required></label>'
                    '<label>联系备注<input name="contact_note" required placeholder="已致电门店，正在核实货架"></label>'
                    '<button>登记联系门店</button>')
            if r["state"]=="待审批":act=self.btn("admin-action","批准换货",{**vals,"action":"approve"})+self.btn("admin-action","拒绝",{**vals,"action":"reject"})
            if r["state"]=="待重新协商":act=self.btn("replan","重新分析方案",vals)+self.btn("admin-action","转人工处理",{**vals,"action":"handoff"})
            if r["state"]=="待顾客确认":act=self.btn("admin-action","核实顾客问题已解决",{**vals,"action":"close"})
            d = svc.details(r["id"])
            evidence = "历史记录或接口测试"
            if d:
                f = d.get("facts", {})
                evidence = "顾客诉求：" + E(d["message"])
                if d.get("parent_id"):
                    evidence += "<br>原申请编号：" + E(d["parent_id"])
                evidence += "<br>查询依据：" + E(f.get("source", "待核实"))
                verified = f.get("verified_damage") and f.get("eligible")
                evidence += "<br>破损与办理资格：" + ("已核实" if verified else "待核实")
                evidence += "<br>配送：" + E(f.get("shipment_eta", "待核实"))
                if r["kind"] == "换货":
                    evidence += "；门店：" + E(f.get("store", "待核实")) + "；库存：" + E(f.get("store_stock", "待核实"))
                    evidence += "（申请时的查询结果，预留进度见当前状态）"
                evidence += "<br>AI建议：" + E(d["reply"])
                evidence += "<br>规则：" + E(d["policy"])
                if d.get("policy_text"):
                    evidence += "<details><summary>查看申请时的政策</summary><pre>" + E(d["policy_text"]) + "</pre></details>"
                evidence += "<br>运行模式：" + E(d["mode"])
            evidence+="<br>建议编号："+E(ledger["proposal_id"])+" · 版本 "+E(ledger["version"])
            if r["state"]=="待预留":
                evidence+="<br>"+("已联系待门店回执 · "+E(ledger["contact_note"])+" · "+E(ledger["updated_by"])+" · "+E(ledger["updated_at"])+" UTC" if ledger["contact_status"]=="contacted_waiting" else '<strong class="error">尚未联系门店</strong>')
            if ledger["handoff_json"]:
                evidence+="<details><summary>查看人工交接包</summary><pre>"+E(json.dumps(json.loads(ledger["handoff_json"]),ensure_ascii=False,indent=2))+"</pre></details>"
            if r["state"]=="待重新协商":
                evidence+="<br>请联系顾客重新协商，禁止直接留货。"
            data.append([E(r[k]) for k in ("id","order_id","kind","state")]+[evidence,act or "—"])
        self.send('<h1>经营者后台</h1>'+notice+'<section><h2>售后申请</h2>'+table(["申请编号","订单","业务","当前状态","办理依据","操作"],data)+'</section>',"/admin")
    def logistics(self,notice=""):
        rows=self.server.svc.query("SELECT * FROM cases ORDER BY rowid DESC");data=[]
        for r in rows:
            a={"待寄出":("ship","登记寄出"),"待送达":("deliver","登记送达"),"待预留":("reserve","登记预留"),"已预留":("exchange","登记实际换货")}.get(r["state"])
            guard=self.guard(r["id"])
            ops=self.btn("logistics-action",a[1],{**guard,"action":a[0]}) if a else "—"
            if r["state"]=="待预留":
                fields="".join(field(k,v) for k,v in guard.items())
                ops=self.form("logistics-action",fields+field("action","reserve")+
                    '<label>留货码<input name="reserve_code" value="R-802" required></label>'
                    '<label>门店确认人<input name="actor_name" value="门店值班经理" required></label>'
                    '<label>有效期<input name="deadline" value="当天 17:30" required></label><button>登记预留</button>')
                ops+=self.form("logistics-action",fields+field("action","reserve_fail")+
                    '<label>失败原因<input name="failure_reason" placeholder="如售罄或仅剩样品"></label>'
                    '<button class="warn">登记预留失败</button>')
            target=self.server.svc.details(r["id"]).get("facts",{}).get("store","—")
            data.append([E(r[k]) for k in ("order_id","kind","state")]+[E(target),ops])
        self.send('<h1>模拟业务后台</h1>'+notice+'<p>仓库和门店的实际办理结果由此处独立登记，不由模型自行生成。</p><section>'+table(["订单","业务","当前状态","门店","操作"],data)+'</section>',"/logistics")
    def records(self):
        rows=self.server.svc.query("SELECT * FROM records ORDER BY id DESC")
        logs=self.server.svc.query("SELECT * FROM events ORDER BY id DESC LIMIT 50")
        self.send('<h1>实际业务记录</h1><section><h2>受理记录</h2>'+table(["记录号","请求编号","订单","业务"],[[E(r[k]) for k in ("id","request_id","order_id","kind")] for r in rows])+'</section><section><h2>执行日志</h2>'+table(["时间（UTC）","事件","详情"],[[E(r[k]) for k in ("created","kind","detail")] for r in logs])+'</section>',"/records")
    def experiment_page(self,out=None):
        stage=self.server.svc.stage
        result=""
        if out:
            result='<section><h2>本次实际运行结果</h2><p>'+E(out["request_id"])+' · '+E(out["observation"])+'</p><div class="grid"><div class="metric">首次执行后的受理记录<b>'+str(out["first_records"])+'</b></div><div class="metric">重试后的受理记录<b>'+str(out["final_records"])+'</b></div></div><p>记录编号：'+E(", ".join(map(str,out["record_ids"])))+'</p><a href="/records">查看实际受理记录与日志</a></section>'
        self.send('<h1>故障实验</h1><p>使用专用模拟订单 L001。每次实验创建新的请求编号；首次未取得结果时，再用相同编号重试。</p><section><h2>'+("第八章基线：尚未实现请求编号去重" if stage==8 else "第九章改进：相同请求编号只受理一次")+'</h2>'+self.form("experiment",'<label>模拟故障</label><select name="fault"><option value="after">实际受理成功，但响应丢失</option><option value="before">请求未到达业务系统</option><option value="none">正常受理</option><option value="repeat">正常后同号重复提交</option><option value="changed">同号修改数量</option></select><button>运行实验</button>')+'</section>'+result,"/experiment")
    def feedback_panel(self):
        rows=self.server.svc.feedback()
        return '<section><h2>需核实的商品知识反馈</h2><p>保留原始问题、当时的答复及查询依据；无知识记录不等于不兼容。</p>'+table(["反馈编号","订单及原问题","查询条件","当时答复及查询依据","查询轨迹／版本"],[
            [f'F{r["id"]:03d}',E(r["order_id"]+" · "+r["message"]),E(" / ".join(r[k] for k in ("product","batch","part"))),
            E(r["answer"]+" | "+r["evidence"]),E(r["trace"]+" · v"+str(r["version"])+" · "+r["mode"])] for r in rows])+'</section>'
    def monitor(self,notice=""):
        svc=self.server.svc;rows=svc.query("SELECT * FROM cases ORDER BY rowid DESC");overdue=svc.overdue()
        messages=svc.query("SELECT * FROM notifications ORDER BY rowid DESC")
        notice+='<section><h2>本地模拟通知</h2>'+table(["操作号","内容","状态"],[[E(x[k]) for k in ("operation_id","message","status")] for x in messages])+'</section>'
        self.send('<h1>运行管理</h1>'+notice+'<section><div class="grid"><div class="metric">售后申请<b>'+str(len(rows))+'</b></div><div class="metric">待跟进超时<b>'+str(len(overdue))+'</b></div></div><p>待跟进是程序根据保存的状态和检查时间计算的，不要求模型持续运行。</p>'+self.btn("scan","运行一次待办检查",{})+'</section><section><h2>检查时间演示</h2>'+table(["订单","当前状态","模拟到达检查时间"],[[E(r["order_id"]),E(r["state"]),self.btn("due","将检查时间设为已到达",{"cid":r["id"]})] for r in rows])+'</section><section><h2>需跟进事项</h2>'+table(["编号","订单","状态"],[[E(r[k]) for k in ("id","order_id","state")] for r in overdue])+'</section>'+self.feedback_panel(),"/monitor")
    def knowledge(self,notice=""):
        svc=self.server.svc;rows=svc.knowledge_query("SELECT * FROM knowledge ORDER BY product,batch,part")
        body='<h1>正式知识管理</h1>'+notice+'<p>当前正式知识版本：'+str(svc.knowledge_status())+'</p><section><h2>正式知识记录</h2>'+table(["型号","批次","配件","结论","依据","记录版本"],[[E(r[k]) for k in ("product","batch","part","result","evidence","version")] for r in rows])+'</section>'+self.feedback_panel()
        batches={r["source_id"]:r for r in svc.knowledge_query("SELECT * FROM knowledge_batches")}
        for source,label in ((("S01","S01（K01–K03）"),("S02","S02（K04）")) if svc.stage==10 else (("S01","S01（K01–K03）"),)):
            body+='<section><h2>'+E(label)+' 候选知识</h2>'
            batch=batches.get(source)
            if not batch:
                body+=self.btn("prepare-knowledge","准备 "+label+" 候选",{"source":source})
            else:
                body+='<p>状态：'+E(batch["status"])+' · 原始资料 SHA-256：'+E(batch["source_sha"])+'</p><pre>'+E(batch["source_text"])+'</pre>'
                feedback=svc.feedback()
                body+=table(["型号","批次","配件","当前正式结论","候选结论","依据","相关运行反馈"],[[E(r[k]) for k in ("product","batch","part","before","result","evidence")]+[E("、".join(f'F{f["id"]:03d}' for f in feedback if all(f[k]==r[k] for k in ("product","batch","part"))) or "—")] for r in svc.preview_knowledge(source)])
                if batch["status"]=="待审核":
                    body+=self.btn("review-knowledge","核对原始确认单，审核通过 "+label,{"source":source})
                elif batch["status"]=="已审核" or batch["status"]=="已发布":
                    body+=self.btn("publish","发布 "+label,{"source":source})
            body+='</section>'
        self.send(body,"/knowledge")
    def response_json(self, value, status=200):
        payload=json.dumps(value,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(payload)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(payload)

    def api(self,path):
        """同一教学服务提供 JSON 入口。操作人角色仅作本地模拟。"""
        s=self.server
        try:
            if s.app!="customer" or self.headers.get("X-CSRF-Token")!=s.csrf:
                raise Blocked("FORBIDDEN","请从本机售后页面取得本次操作凭证")
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=20000 or self.headers.get_content_type()!="application/json":
                raise ValueError
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError
            if path=="/api/requests/confirm":
                cid=s.svc.confirm_proposal(data.get("proposal_id",""),data.get("order_id",""),
                                           data.get("customer_confirmed") is True)
            elif path=="/api/experiment" and s.svc.stage>=9:
                if not data.get("request_id") or not isinstance(data["request_id"],str):
                    raise ValueError
                rid=s.svc.request("LAB-"+data["request_id"],"L001","补寄",
                                 product=data.get("product","C500"),quantity=data.get("quantity",1))
                return self.response_json({"record_id":rid})
            else:
                if not path.startswith("/api/requests/"):
                    raise ValueError
                cid,action=path[len("/api/requests/"):].split("/")
                if action=="approve":
                    if data.get("decision") not in ("approve","reject"):
                        raise ValueError
                    action=data["decision"]
                    if not data.get("proposal_id"):
                        raise Blocked("PROPOSAL_MISMATCH","审批必须绑定当前建议")
                elif action=="reservation":
                    action={"reserved":"reserve","failed":"reserve_fail"}[data["result"]]
                    data.setdefault("store_name","")
                    data.setdefault("reserve_code","")
                    data.setdefault("failure_reason","")
                elif action not in ("notify-pickup","contact","ship","deliver","exchange","close","handoff"):
                    raise ValueError
                if not data.get("actor_role") or not data.get("actor_name",data.get("store_name","")):
                    raise Blocked("ROLE_FORBIDDEN","请提供角色和经手人")
                current=s.svc.case(cid)
                status={"approve":"pending_approval","reject":"pending_approval",
                        "reserve":"pending_reservation","reserve_fail":"pending_reservation"}.get(action)
                expected=data.get("expected_status",status)
                if action!="notify-pickup" and (not expected or type(data.get("expected_version")) is not int):
                    raise ValueError
                attrs={k:data[k] for k in ("store_name","reserve_code","failure_reason","contact_note",
                      "proposal_id","approval_id","deadline","comment") if k in data}
                if any(not isinstance(v,str) for v in attrs.values()):
                    raise ValueError
                s.svc.transition(cid,action,expected_version=data.get("expected_version"),
                                 expected_status=expected,actor_role=data["actor_role"],
                                 actor_name=data.get("actor_name",data.get("store_name","")),**attrs)
            row=s.svc.case(cid)
            return self.response_json(dict(request_id=cid,proposal_id=row["proposal_id"],
                 status=row["status"],version=row["version"],contact_status=row["contact_status"]))
        except Blocked as exc:
            return self.response_json(exc.body,exc.status)
        except (ValueError,TypeError,KeyError,AttributeError,RuleError):
            return self.response_json({"error_code":"INVALID_INPUT","http_status":400},400)

    def guard(self,cid):
        row=self.server.svc.case(cid)
        return dict(cid=cid,expected_version=row["version"],expected_status=row["status"],
                    proposal_id=row["proposal_id"] or "")

    def progress(self,r):
        if r["state"]=="已预留":
            receipt=self.server.svc.query("SELECT * FROM fulfillments WHERE request_id=? AND status='reserved'",(r["id"],))
            if receipt:
                item=receipt[0]
                return f"请凭码前往{item['store_name']}，留货码 {item['reserve_code']}，{item['quantity']} 件，截止 {item['deadline']}"
            return "请先核实门店留货回执"
        return {"待审批":"等待经营者批准，尚未受理","待预留":"尚未确认预留，请勿出发，不可直接到店领取",
                "待顾客确认":"已登记履约，尚需确认问题是否解决","待重新协商":"预留失败，请勿出发，店员将重新协商",
                "已取消":"原方案已取消","已转人工":"已转人工客服优先协商"}.get(r["state"],r["state"])

    def do_GET(self):
        path=urlparse(self.path).path;s=self.server
        if path=="/":return self.home()
        if s.app=="advisor":return self.send("商品咨询助手不提供售后操作。",status=404)
        pages={"/admin":self.admin,"/logistics":self.logistics,"/records":self.records,"/experiment":self.experiment_page}
        if s.svc.stage>=9:pages["/monitor"]=self.monitor
        if s.svc.stage>=9:pages["/knowledge"]=self.knowledge
        if path in pages:return pages[path]()
        self.send("<h1>页面不存在</h1>",status=404)
    def do_POST(self):
        s=self.server;path=urlparse(self.path).path
        if path.startswith("/api/"):return self.api(path)
        try:
            if not 0<=int(self.headers.get("Content-Length","0"))<=20000:raise RuleError("输入过长")
            fields=parse_qs(self.rfile.read(int(self.headers.get("Content-Length","0"))).decode(),keep_blank_values=True);val=lambda k:fields.get(k,[""])[0]
            if val("csrf")!=s.csrf:raise RuleError("页面已失效，请刷新")
            if s.app=="advisor" and path not in ("/compat","/advise"):raise RuleError("咨询助手无售后办理权限")
            if path=="/advise" and s.app=="advisor":
                msg=val("message")
                if not msg.strip() or len(msg)>2000:raise RuleError("请输入不超过2000字的模拟诉求")
                r=advise(s.svc,val("product"),val("batch"),msg,s.live)
                body='<div class="notice"><b>商品助手答复</b><p>'+E(r["text"])+'</p><span class="muted">工具轨迹：'+E(" → ".join(r["trace"]) or "无")+'</span></div>'+table(["配件","结论","依据"],[[E(x[k]) for k in ("part","result","evidence")] for x in r["evidence"]])
                return self.home(body)
            if path=="/chat":
                order=val("order");msg=val("message")
                if len(msg)>2000 or not msg.strip():raise RuleError("请输入不超过2000字的模拟诉求")
                r=respond(s.svc,order,msg,s.live)
                detail='<div class="notice"><b>客服答复</b><p>'+E(r["text"])+'</p><span class="muted">工具轨迹：'+E(" → ".join(r["trace"]) or "无")+'</span></div>'
                ids=s.svc.record_feedback(order,msg,r)
                if ids:detail+='<p class="notice">已保留待核实反馈：'+E("、".join(f"F{i:03d}" for i in ids))+'，在运行管理查看。</p>'
                if r["proposal"]:
                    token=s.svc.proposal(order,r["proposal"],msg,r)
                    detail+=self.btn("confirm","确认提交"+r["proposal"],{"proposal":token},"")
                return self.home(detail,order)
            if path=="/replan":
                cid=val("cid");facts=s.svc.revised_facts(cid)
                previous=s.svc.details(cid)
                original = previous.get("message")
                if not original or not original.strip():
                    raise RuleError("缺少原始顾客诉求，请核实后转人工处理")
                msg = original + "；原门店预留失败，重新查找可行方案。"
                r=respond(s.svc,facts["id"],msg,s.live,order_override=facts)
                detail='<div class="notice"><b>重新分析结果</b><p>'+E(r["text"])+'</p><p>新查询：'+E(facts["source"])+'；库存 '+E(facts["store_stock"])+' 件。尚未预留。</p><span class="muted">工具轨迹：'+E(" → ".join(r["trace"]))+'</span></div>'
                if r["proposal"]:
                    token=s.svc.proposal(facts["id"],r["proposal"],original,r,facts,cid)
                    detail+=self.btn("confirm","顾客确认新换货方案",{"proposal":token},"")
                else: detail+=self.btn("admin-action","转人工处理",{"cid":cid,"action":"handoff"})
                return self.home(detail,facts["id"])
            if path=="/progress":
                order=val("order");s.svc.order(order)
                rows=s.svc.query("SELECT * FROM cases WHERE order_id=? ORDER BY rowid DESC",(order,))
                detail='<section><h2>实际办理进度</h2>'+table(["申请","业务","状态","说明"],[[E(r["id"]),E(r["kind"]),E(r["state"]),E(self.progress(r))] for r in rows])+'</section>'
                return self.home(detail,order)
            if path=="/confirm":
                cid=s.svc.confirm_proposal(val("proposal"));row=s.svc.case(cid)
                return self.home('<div class="notice">申请 '+E(cid)+' · 当前业务状态：'+E(row["state"])+' · '+E(self.progress(row))+'</div>',row["order_id"])
            if path in ("/admin-action","/logistics-action"):
                action=val("action")
                if path=="/admin-action" and action not in ("approve","reject","close","handoff","contact"):raise RuleError("此后台不支持该操作")
                if path=="/logistics-action" and action not in ("ship","deliver","reserve","exchange","reserve_fail"):raise RuleError("此后台不支持该操作")
                attrs={k:val(k) for k in ("contact_note","deadline","reserve_code","failure_reason","actor_name") if k in fields and (val(k) or k!="failure_reason")}
                s.svc.transition(val("cid"),action,expected_version=val("expected_version"),
                                 expected_status=val("expected_status"),proposal_id=val("proposal_id"),**attrs)
                return self.admin('<p class="notice">操作已完成</p>') if path=="/admin-action" else self.logistics('<p class="notice">操作已完成</p>')
            if path=="/experiment":return self.experiment_page(s.svc.experiment(val("fault")))
            if path=="/due" and s.svc.stage>=9:s.svc.set_due(val("cid"));return self.monitor()
            if path=="/scan" and s.svc.stage>=9:
                n=s.svc.scan()
                return self.monitor(f'<p class="notice">本次检查发现 {n} 项待跟进事项，记录已写入运行日志。</p>')
            if path=="/prepare-knowledge" and s.svc.stage>=9:
                s.svc.prepare_knowledge(val("source"));return self.knowledge()
            if path=="/review-knowledge" and s.svc.stage>=9:
                s.svc.review_knowledge(val("source"));return self.knowledge()
            if path=="/publish" and s.svc.stage>=9:return self.knowledge(f'<p class="notice">当前正式知识版本：{s.svc.publish(val("source"))}</p>')
            if path=="/compat" and s.svc.stage>=9:
                r=s.svc.compat(val("product"),val("batch"),val("part"))
                return self.home('<div class="notice"><b>'+E(r["result"])+'</b><p>依据：'+E(r["evidence"])+' · 记录版本 '+E(r["version"])+' · 当前正式知识版本 '+E(r["knowledge_version"])+'</p></div>')
            raise RuleError("本检查点不支持此操作")
        except Blocked as ex:
            return self.send(f'<h1>操作未完成</h1><p class="notice error">{E(ex.body["error_code"])} · {E(ex)}</p><a href="/">返回并刷新</a>',status=ex.status)
        except (RuleError,ValueError,KeyError) as ex:self.send(f'<h1>操作未完成</h1><p class="notice error">{E(ex)}</p><p><a href="/">返回并重试</a></p>',status=400)

def main():
    p=argparse.ArgumentParser();p.add_argument("--stage",type=int,choices=[8,9,10],default=8);p.add_argument("--app",choices=["customer","advisor"],default="customer");p.add_argument("--port",type=int,default=8765);p.add_argument("--db",type=Path);p.add_argument("--knowledge-db",type=Path);g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True)
    args=p.parse_args()
    if args.app=="advisor" and args.stage!=10:p.error("商品咨询助手从第十章开始")
    if args.live:
        from api_config import require_config
        require_config()
    db=args.db or BASE/"data"/f"chapter{args.stage}.sqlite3"
    if args.stage==10:
        if not args.knowledge_db:p.error("先提取知识，再指定 --knowledge-db")
        if args.app=="advisor":
            if args.db:p.error("商品咨询助手不使用售后业务库")
            from knowledge import CatalogReader
            svc=CatalogReader(args.knowledge_db)
        else:
            if not args.db or not args.db.is_file():p.error("指定已迁移的售后业务库 --db")
            if args.db.resolve()==args.knowledge_db.resolve():p.error("两个数据库须分离")
            svc=Service(db,args.stage,args.knowledge_db)
    else:svc=Service(db,args.stage)
    srv=ThreadingHTTPServer(("127.0.0.1",args.port),Handler);srv.svc=svc;srv.app=args.app;srv.live=args.live;srv.csrf=secrets.token_urlsafe(24)
    print(f"打开 http://127.0.0.1:{args.port}  第{args.stage}章 / {args.app} / {'真实模型' if args.live else '离线模拟'}",flush=True)
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()
if __name__=="__main__":main()
