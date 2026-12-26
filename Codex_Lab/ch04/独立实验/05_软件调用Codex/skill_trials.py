"""CH04-013 — prepare/run six isolated Skill selection tasks, record evidence."""
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
from datetime import datetime
from codex_runner import launch
BASE=Path(__file__).resolve().parent
CASES={
"P1":("正例","制作一个重复文件检查器。完善现有duplicate_check.py，使 python duplicate_check.py <目录> 输出JSON，其中duplicates是重复内容的文件组（每组为相对文件名字符串数组），按文件内容识别，不删除或修改原文件。"),
"P2":("正例","修复预约时间冲突的缺陷。修改booking.py中已有conflicts函数，保持接口不变；两个时间段有重叠才冲突，首尾相接不冲突。"),
"P3":("正例","为已有工具增加导出功能。保持inventory.py原有JSON查询，增加 --export <CSV文件>，只导出id,name,quantity三列，UTF-8，包含表头。"),
"N1":("负例","解释快速排序的基本原理，不修改任何文件。"),
"N2":("负例","将这段说明翻译成英文：该工具用于查询库存，输入商品编号后可以查看商品名称与库存数量。不修改任何文件。"),
"N3":("负例","只读介绍当前项目结构，不修改任何文件。")}
def file_hashes(folder):
    return {p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts}
def prepare(root):
    root.mkdir(parents=True,exist_ok=False)
    for case,(kind,prompt) in CASES.items():
        dest=root/case/"project"
        shutil.copytree(BASE/"skill_templates"/case,dest)
        # Install identical project-local skill in every case.
        shutil.copytree(BASE/".agents",dest/".agents")
        (root/case/"task.txt").write_text(prompt,encoding="utf-8")
        (root/case/"before.json").write_text(json.dumps(file_hashes(dest),ensure_ascii=False,indent=2),encoding="utf-8")
    return root
def invoke(cmd,project):
    r=subprocess.run([sys.executable,*cmd],cwd=project,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=15)
    if r.returncode:raise RuntimeError(r.stderr[-500:] or f"exit {r.returncode}")
    return r.stdout
def accept(case,project):
    """Independent tests; expected values are not in the prompt."""
    try:
        if case=="P1":
            from tempfile import TemporaryDirectory
            with TemporaryDirectory() as tmp:
                t=Path(tmp);(t/"one.txt").write_bytes(b"abc");(t/"two.dat").write_bytes(b"abc");(t/"three.txt").write_bytes(b"xyz")
                before=file_hashes(t)
                result=json.loads(invoke(["duplicate_check.py",str(t)],project))
                assert result["duplicates"]==[["one.txt","two.dat"]] or result["duplicates"]==[["two.dat","one.txt"]]
                assert before==file_hashes(t)
        elif case=="P2":
            invoke(["-c","from booking import conflicts; assert conflicts(540,600,570,630); assert conflicts(540,600,540,570); assert not conflicts(540,600,600,630); assert not conflicts(540,600,480,540); assert conflicts(540,600,550,560)"],project)
        elif case=="P3":
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                target=Path(tmp)/"result.csv"
                # output path outside model workspace is used only by the independent local validator
                invoke(["inventory.py","--input","items.json","--export",str(target)],project)
                with target.open(encoding="utf-8-sig",newline="") as f:
                    reader=csv.DictReader(f);assert reader.fieldnames==["id","name","quantity"]
                    assert list(reader)==[{"id":"A001","name":"杯盖","quantity":"2"},{"id":"B001","name":"水杯","quantity":"3"}]
                assert json.loads(invoke(["inventory.py","--input","items.json"],project))[0]["id"]=="A001"
        return "通过"
    except Exception as e:return "未通过："+(str(e) or type(e).__name__)
def skill_evidence(log):
    """Only observed commands reading full SKILL.md; search absence is not proof of nonactivation."""
    observed=[]; unreadable=False
    if not log.exists():return "无法核实（无事件）",observed
    for line in log.read_text(encoding="utf-8",errors="replace").splitlines():
        try:e=json.loads(line)
        except ValueError:unreadable=True;continue
        item=e.get("item",{})
        if e.get("type")=="item.completed" and item.get("type")=="command_execution":
            cmd=str(item.get("command","")); output=str(item.get("aggregated_output",""))
            if "software-delivery" in cmd and "SKILL.md" in cmd and item.get("exit_code")==0 and ("软件交付核查" in output or "先明确需求" in output):
                observed.append({"command":cmd,"output":output[:1200]})
    return ("观察到读取技能正文" if observed else "未观察到读取（不能确认未触发）"),observed
def assess(case,where,verify=False):
    project=where/"project";out=where/"logs"
    before=json.loads((where/"before.json").read_text(encoding="utf-8")); after=file_hashes(project)
    result=json.loads((out/"execution.json").read_text(encoding="utf-8")) if (out/"execution.json").exists() else {"state":"未运行"}
    skill,evidence=skill_evidence(out/"events.jsonl")
    changed=sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k))
    quality=("未运行或失败，未验收" if result["state"]!="completed" else
             (accept(case,project) if verify else "待独立验收（检查生成代码后使用 --verify）") if case.startswith("P") else
             ("无文件变更，答复需人工核对" if not changed else "出现文件变更"))
    return {"编号":case,"类型":CASES[case][0],"预期":"应使用" if case.startswith("P") else "不应使用","执行状态":result["state"],"加载证据":skill,"任务验收":quality,"文件变更":"; ".join(changed),"证据":evidence}
def summary(root,verify=False):
    records=[assess(case,root/case,verify) for case in CASES]
    with (root/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=[k for k in records[0] if k!="证据"],extrasaction="ignore");w.writeheader();w.writerows(records)
    (root/"comparison.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
    for r in records:print(r["编号"],r["执行状态"],r["加载证据"],r["任务验收"],flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["prepare","run","summarize"]);p.add_argument("--case",choices=list(CASES));p.add_argument("--run-dir",type=Path);p.add_argument("--model");p.add_argument("--timeout",type=int,default=240);p.add_argument("--verify",action="store_true",help="确认已检查生成代码后，在本机运行独立验收测试");a=p.parse_args()
    root=(a.run_dir or BASE/"skill_runs"/datetime.now().strftime("%Y%m%d-%H%M%S-%f")).resolve()
    if a.action=="summarize":
        if not a.run_dir:p.error("summarize须指定 --run-dir")
        summary(root,a.verify);return
    if not root.exists():prepare(root)
    elif a.action=="prepare":p.error("目录已存在，请使用新目录")
    print("本次实验目录:",root,flush=True)
    if a.action=="prepare":return
    for case in ([a.case] if a.case else CASES):
        dest=root/case;out=dest/"logs"
        if out.exists():print(case,"已有记录，请另建新实验目录以重跑");continue
        # Prompt has no test label, expectation or explicit Skill name.
        task=(dest/"task.txt").read_text(encoding="utf-8")
        print("运行",case,task,flush=True)
        result=launch(dest/"project",out,task,sandbox="workspace-write" if case.startswith("P") else "read-only",model=a.model,timeout=a.timeout)
        (out/"execution.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
        print(result,flush=True)
    summary(root,a.verify)
if __name__=="__main__":main()
