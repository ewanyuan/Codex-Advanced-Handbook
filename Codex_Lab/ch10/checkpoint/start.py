"""一键启动教学检查点；Python 3.10+，无第三方依赖。"""
import argparse,subprocess,sys,time,webbrowser
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent
def main():
    if sys.version_info<(3,10):raise SystemExit("需要 Python 3.10 或更新版本。")
    p=argparse.ArgumentParser();p.add_argument("--chapter",type=int,choices=[8,9,10]);g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True);p.add_argument("--port",type=int,default=8765);p.add_argument("--no-browser",action="store_true");p.add_argument("--db",type=Path);p.add_argument("--knowledge-db",type=Path);p.add_argument("--customer-only",action="store_true");a=p.parse_args()
    n=a.chapter or 10
    if n is None:
        print("8 — 开发与验收售后客服\n9 — 故障实验及持续运行\n10 — 共享知识与商品咨询助手")
        try:n=int(input("请输入 8、9 或 10：").strip())
        except (ValueError,EOFError):raise SystemExit("请输入 8、9 或 10。")
        if n not in (8,9,10):raise SystemExit("章节号不正确。")
    if a.live:
        from api_config import require_config
        require_config()
    apps=[("customer",a.port)]+([("advisor",a.port+1)] if n==10 and not a.customer_only else [])
    procs=[]
    try:
        for app,port in apps:
            cmd=[sys.executable,str(ROOT/"run.py"),"--stage",str(n),"--app",app,"--port",str(port)]+(["--live"] if a.live else ["--offline"])
            if a.knowledge_db:cmd+=["--knowledge-db",str(a.knowledge_db.resolve())]
            if a.db and app=="customer":cmd+=["--db",str(a.db.resolve())]
            procs.append(subprocess.Popen(cmd,cwd=ROOT))
        for proc,(_,port) in zip(procs,apps):
            for _ in range(80):
                if proc.poll() is not None:raise SystemExit(f"端口 {port} 启动失败。可用 --port 选择另一端口。")
                try:
                    urlopen(f"http://127.0.0.1:{port}",timeout=1).close();break
                except OSError:time.sleep(.1)
            else:raise SystemExit("应用启动超时，请查看终端输出。")
        for app,port in apps:
            url=f"http://127.0.0.1:{port}"
            print(("售后客服" if app=="customer" else "商品咨询助手")+"："+url,flush=True)
            if not a.no_browser:webbrowser.open(url)
        print("关闭：回到此终端按 Ctrl+C。数据库会保留。",flush=True)
        while all(x.poll() is None for x in procs):time.sleep(.4)
    except KeyboardInterrupt:pass
    finally:
        for x in procs:
            if x.poll() is None:x.terminate()
        for x in procs:
            try:x.wait(timeout=5)
            except subprocess.TimeoutExpired:x.kill()
if __name__=="__main__":main()
