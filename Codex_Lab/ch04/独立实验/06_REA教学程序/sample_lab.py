"""Select a precompiled owned binary. No compiler or custom code needed."""
import argparse, hashlib, json, os, platform, shutil, subprocess
from datetime import datetime
from pathlib import Path
BASE=Path(__file__).resolve().parent
def target():
    systems={"Windows":"windows","Darwin":"mac","Linux":"linux"}
    arches={"amd64":"x64","x86_64":"x64","arm64":"arm64","aarch64":"arm64"}
    system=systems.get(platform.system());arch=arches.get(platform.machine().lower())
    if not system or not arch:raise SystemExit("无对应预编译版本，请反馈系统及架构")
    return BASE/"targets"/("net_amount-"+system+"-"+arch+(".exe" if system=="windows" else ""))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(root):
    root.mkdir(parents=True,exist_ok=False)
    src=target(); dest=root/("net_amount.exe" if os.name=="nt" else "net_amount")
    shutil.copy2(src,dest)
    if os.name!="nt":dest.chmod(0o755)
    print("在 Codex 中打开此目录（不要打开整个配套包）:",root)
    print("目标文件:",dest,"SHA-256:",sha(dest))
    print("任务提示词（复制到新会话）:")
    print("当前目录中有我拥有权利的教学计算程序 "+dest.name+"。只分析该文件，先用已经接入的REA工具取得反汇编或反编译证据，描述输入、输出、主要逻辑及尚未确认之处；不要读取其他目录的源代码，也不要修改目标文件。等我提供独立核验结果后，再和源代码比较。")
    return dest
def verify(root):
    path=root/("net_amount.exe" if os.name=="nt" else "net_amount")
    if sha(path)!=sha(target()):raise SystemExit("目标文件与预编译原件不一致，停止")
    before=sha(path)
    cases=[(["10000","1000"],0,"9000"),(["100","100"],0,"0"),(["0","500"],0,"-500"),
           (["1000","0"],0,"1000"),(["0","0"],0,"0"),(["1000000000","1"],0,"999999999"),
           (["-1","0"],2,None),(["a","1"],2,None),(["1000000001","0"],2,None),([],2,None)]
    results=[]
    for args,code,output in cases:
        p=subprocess.run([str(path.resolve()),*args],capture_output=True,text=True,timeout=10)
        results.append({"输入":args,"实际退出码":p.returncode,"实际输出":p.stdout.strip(),"错误输出":p.stderr.strip(),"通过":p.returncode==code and (output is None or p.stdout.strip()==output)})
    report={"运行平台":platform.platform(),"样本SHA-256":before,"原件未改变":before==sha(path),"测试":results,"对照源代码":str(BASE/"source/net_amount.c")}
    (root/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    for r in results:print(r)
    print("现在可打开真实源代码进行核对:",BASE/"source/net_amount.c")
    print("原件未改变:",report["原件未改变"])
    return all(r["通过"] for r in results) and report["原件未改变"]
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["prepare","verify"]);p.add_argument("--run-dir",type=Path);a=p.parse_args()
    if a.action=="prepare":prepare((a.run_dir or BASE/"runs"/datetime.now().strftime("%Y%m%d-%H%M%S-%f")).resolve())
    else:
        if not a.run_dir:p.error("请指定prepare输出的运行目录 --run-dir")
        raise SystemExit(0 if verify(a.run_dir.resolve()) else 1)
if __name__=="__main__":main()
