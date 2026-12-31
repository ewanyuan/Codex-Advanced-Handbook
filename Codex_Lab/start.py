"""教学启动器：真实模型默认；--offline 为显式离线实验。Python 3.10+。启动各阶段参考项目而非读者自己的项目。"""
import sys,subprocess,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--chapter",type=int,choices=[5,6,7,8,9,10])
p.add_argument("--port",type=int,default=8765);g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True);p.add_argument("--no-browser",action="store_true");p.add_argument("--db",type=Path);p.add_argument("--knowledge-db",type=Path);p.add_argument("--customer-only",action="store_true")
a=p.parse_args()
n=a.chapter
if n is None:
    print("5 咨询命令行 | 6/7 咨询网页原型 | 8 售后业务 | 9 可靠性 | 10 共享知识")
    try:n=int(input("选择章节 5–10：").strip())
    except (ValueError,EOFError):raise SystemExit("请输入章节号")
if n not in range(5,11):raise SystemExit("只可启动第5—10章")
if n==10:
    if not a.db or not a.knowledge_db:
        p.error("先按 10.4.1 提取双库，再同时传入 --db 和 --knowledge-db。参见 ch10/README.md。")
    if not a.db.is_file() or not a.knowledge_db.is_file() or a.db.samefile(a.knowledge_db):
        p.error("第十章需要两个不同的现有文件：售后业务库与共享知识库。请核对路径。")
folder=ROOT/f"ch{n:02}"/"checkpoint"
cmd=[sys.executable,str(folder/"start.py")]
if n!=5:cmd+=["--port",str(a.port)]+(["--no-browser"] if a.no_browser else [])
if a.db:
    if n not in (8,9,10):p.error("--db 用于第8—10章连续实验")
    cmd+=["--db",str(a.db.resolve())]
if a.knowledge_db:
    if n!=10:p.error("--knowledge-db 用于第10章")
    cmd+=["--knowledge-db",str(a.knowledge_db.resolve())]
if a.customer_only:
    if n!=10:p.error("--customer-only 用于第10章")
    cmd+=["--customer-only"]
cmd+=["--live" if a.live else "--offline"]
raise SystemExit(subprocess.call(cmd,cwd=folder))
