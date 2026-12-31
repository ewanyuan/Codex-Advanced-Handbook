"""本机售后咨询原型。仅可查询，不保存申请或办理记录。"""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import parse_qs
import webbrowser

from agent import respond
from service import ORDERS, RuleError, Service


STYLE = """
* {box-sizing:border-box}
body {margin:0;font:16px/1.65 system-ui,sans-serif;color:#15334a;background:#f3f6f7}
header {background:#15334a;color:white;padding:22px 0}
main,header div {width:min(45rem,92%);margin:auto}
h1,h2,p {margin:0 0 8px} h1 {font-size:24px} h2 {font-size:19px}
section,form {margin:18px 0;background:white;padding:22px;border:1px solid #d8e1e4;border-radius:8px}
label {display:block;margin-bottom:14px}
select,textarea {display:block;margin-top:5px;width:100%;padding:9px;border:1px solid #93a7b1;
border-radius:5px;background:white;color:inherit;font:inherit}
button {background:#09685e;color:white;padding:10px 22px;border:none;font:inherit;
font-weight:bold;border-radius:5px;cursor:pointer}
summary {color:#09685e;cursor:pointer;font-weight:600}
pre, .answer {white-space:pre-wrap;overflow-wrap:anywhere}
pre {font:14px/1.5 monospace;padding:12px;background:#f2f6f7}
aside {margin:15px 0;color:#526879} [role=alert] {color:#953910}
"""


def page(mode, order="A001", message="", result=None, error=""):
    options = "".join(
        f'<option{" selected" if order == key else ""}>{escape(key)}</option>'
        for key in ORDERS
    )
    block = ""
    if error:
        block = f'<section role="alert"><h2>咨询未完成</h2>{escape(error)}</section>'
    elif result is not None:
        calls = result["calls"]
        details = "".join(
            f'<h3>{i}. {escape(call["name"])}</h3>'
            f'<pre>{escape(json.dumps(call, ensure_ascii=False, indent=2))}</pre>'
            for i, call in enumerate(calls, 1)
        )
        source = result["evidence"]
        used = f' · 实际模型 {escape(result["model"])}' if result.get("model") else ""
        block = f"""<section>
<h2>{escape(order)} 咨询建议</h2><p class="answer">{escape(result["text"])}</p>
<aside>依据：{escape(source["source"])} · {escape(source["policy"])}{used}</aside>
<details><summary>查看工具调用轨迹（{len(calls)} 次）</summary>
<p>arguments 为传入参数，result 为本次返回的教学数据。门店库存只表示查询时的数量。</p>
{details}</details></section>"""
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>售后咨询原型</title><style>{STYLE}</style></head>
<body><header><div><h1>售后咨询原型</h1>{escape(mode)}</div></header>
<main><form method="post" action="/">
<label>模拟订单<select name="order">{options}</select></label>
<label>顾客诉求<textarea name="message" required rows="2" maxlength="600"
placeholder="杯盖破了，可以补寄吗？">{escape(message)}</textarea></label>
<button type="submit">向助手咨询</button></form>{block}
<aside>仅供教学，只提供建议，不提交申请、不审批、不登记业务办理。请勿输入真实个人信息。</aside>
</main></body></html>""".encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def send_page(self, **kwargs):
        body = page(self.server.mode_label, **kwargs)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_page()

    def do_POST(self):
        if self.path != "/":
            self.send_error(404)
            return
        # 不接受其他网站代发咨询，避免本机真实 API 模式被意外触发。
        if self.headers.get("Origin") not in (None, self.server.base_url, self.server.base_url.replace("127.0.0.1", "localhost")):
            self.send_error(403)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 10000:
                raise ValueError()
            form = parse_qs(self.rfile.read(size).decode("utf-8"))
            order = form["order"][0].strip()
            message = form["message"][0].strip()
            if order not in ORDERS or not 0 < len(message) <= 600:
                raise ValueError()
        except (ValueError, KeyError):
            self.send_page(error="请选择有效订单并输入 1 至 600 个字符的诉求。")
            return
        try:
            result = respond(Service(), order, message, live=self.server.live)
        except RuleError as exc:
            self.send_page(order=order, message=message, error=str(exc))
        else:
            self.send_page(order=order, message=message, result=result)


def create_server(port, live):
    if live:
        from api_config import load_config, ConfigError
        try:
            model = load_config()[1]
        except ConfigError as exc:
            raise SystemExit(str(exc)) from None
        label = f"真实 API 模式（可能计费） · {model}"
    else:
        label = "规则模拟（不调用模型）"
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.live = live
    server.mode_label = label
    server.base_url = f"http://127.0.0.1:{server.server_port}"
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", dest="live", action="store_true")
    mode.add_argument("--offline", dest="live", action="store_false")
    parser.set_defaults(live=True)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with create_server(args.port, args.live) as server:
        print(f"本地原型 {server.base_url}，Ctrl+C 停止。", flush=True)
        if not args.no_browser:
            webbrowser.open(server.base_url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
