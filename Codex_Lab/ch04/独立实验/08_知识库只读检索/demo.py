"""提示词 3 的单次只读演示。服务和客户端都只访问回环地址。"""
import argparse
import json
import os
import secrets
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlencode, urlsplit


ENTRY = {
    "id": "KB-DEMO-001",
    "title": "账号锁定",
    "text": "教学系统提示账号锁定时，请向课程管理员申请核查。",
}


class SearchHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # 不记录请求头或查询日志。
        pass

    def reply(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/search":
            return self.reply(404, {"error": "路径不存在"})
        header = self.headers.get("Authorization", "")
        if header != "Bearer " + self.server.token:
            return self.reply(401, {"error": "认证失败"})
        keyword = parse_qs(url.query).get("q", [""])[0].strip()
        if not keyword:
            return self.reply(400, {"error": "缺少关键词"})
        found = keyword in ENTRY["title"] or keyword in ENTRY["text"]
        self.reply(200, {"items": [ENTRY] if found else []})


def search(port, keyword):
    params = {"q": keyword}
    client = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        headers = {"Authorization": "Bearer " + os.environ["KB_API_TOKEN"]}
        client.request("GET", "/search?" + urlencode(params), headers=headers)
        response = client.getresponse()
        return {"params": params, "status": response.status, "body": json.load(response)}
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keyword", default="账号锁定")
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", 0), SearchHandler) as server:
        server.token = secrets.token_urlsafe(24)
        os.environ["KB_API_TOKEN"] = server.token
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = search(server.server_port, args.keyword)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        finally:
            server.shutdown()
            thread.join()
            del os.environ["KB_API_TOKEN"]


if __name__ == "__main__":
    main()
