"""教学启动器：真实模型默认；--offline 为显式离线实验。Python 3.10+。启动各阶段参考项目而非读者自己的项目。"""
import sys,subprocess,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--chapter",type=int,choices=[5,6,7,8,9,10])
p.add_argument("--port",type=int,default=8765);g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True);p.add_argument("--no-browser",action="store_true")
a=p.parse_args()
n=a.chapter
if n is None:
    print("5 咨询命令行 | 6/7 咨询网页原型 | 8 售后业务 | 9 可靠性 | 10 共享知识")
    try:n=int(input("选择章节 5–10：").strip())
    except (ValueError,EOFError):raise SystemExit("请输入章节号")
if n not in range(5,11):raise SystemExit("只可启动第5—10章")
folder=ROOT/f"ch{n:02}"/"checkpoint"
cmd=[sys.executable,str(folder/"start.py")]
if n!=5:cmd+=["--port",str(a.port)]+(["--no-browser"] if a.no_browser else [])
cmd+=["--live" if a.live else "--offline"]
raise SystemExit(subprocess.call(cmd,cwd=folder))
