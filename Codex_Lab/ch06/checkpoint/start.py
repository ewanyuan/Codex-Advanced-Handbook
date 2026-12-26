import argparse,html,json,webbrowser,os
from urllib.parse import parse_qs
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from agent import respond
from service import Service,RuleError
p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True);p.add_argument("--no-browser",action="store_true");a=p.parse_args()
if a.live and not (os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_MODEL")):raise SystemExit("真实模式需设置API密钥和模型")
def e(x):return html.escape(str(x),quote=True)
class H(BaseHTTPRequestHandler):
    def page(self,result=None):
        mode="真实API模式（可能计费）" if a.live else "规则模拟（不调用模型）"
        block="" if result is None else f'<section><h2>咨询建议</h2><p>{e(result["text"])}</p><p>依据：docs/policy.md · 所选订单查询记录</p><p>工具调用：{e(" → ".join(result.get("trace",[])))}</p></section>'
        s=f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>售后咨询原型</title><style>body{{font-family:system-ui,sans-serif;background:#eef3f7;color:#20354b;margin:0}}header{{background:#1c3854;color:white;padding:22px 10%}}main{{max-width:850px;margin:25px auto;padding:0 20px}}section,form{{background:white;padding:22px;margin:16px 0;border:1px solid #cad7e3;border-radius:8px}}label{{display:block;margin:12px 0}}select,textarea{{width:100%;padding:10px;border:1px solid #aabbcc;box-sizing:border-box}}button{{background:#176d70;color:white;padding:12px;border:0;border-radius:5px;margin-top:12px}}</style><header><h1>售后咨询原型</h1>{mode}</header><main><form method="post"><label>模拟订单</label><select name="order"><option>A001</option><option>B001</option><option>C001</option></select><label>顾客诉求</label><textarea name="message" required placeholder="杯盖破了，可以补寄吗？"></textarea><button>向助手咨询</button></form>{block}<section>当前只提供建议，不提交申请、不审批、不登记业务办理。</section></main></html>'.encode()
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(s)));self.end_headers();self.wfile.write(s)
    def do_GET(self):self.page()
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=10000:raise ValueError()
            x=parse_qs(self.rfile.read(n).decode());r=respond(Service(),x["order"][0],x["message"][0],a.live)
        except RuleError as ex:r={"text":str(ex),"trace":[]}
        except (ValueError,KeyError):r={"text":"无法完成查询，请核实输入。","trace":[]}
        self.page(r)
server=ThreadingHTTPServer(("127.0.0.1",a.port),H)
print(f"本地原型 http://127.0.0.1:{a.port}，Ctrl+C停止。",flush=True)
if not a.no_browser:webbrowser.open(f"http://127.0.0.1:{a.port}")
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()
