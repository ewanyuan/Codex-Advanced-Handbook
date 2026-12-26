"""Run a fixed Codex CLI task, capture real process evidence without shell interpolation."""
import os, shutil, signal, subprocess, time
from pathlib import Path

def launch(project, out, prompt, sandbox="read-only", schema=None, model=None, timeout=180, command=None):
    project=Path(project).resolve(); out=Path(out).resolve(); out.mkdir(parents=True,exist_ok=True)
    report=out/"report.json" if schema else out/"report.md"
    # A fresh output directory is required; do not mistake old results for current.
    if report.exists():raise ValueError("输出目录必须是新的")
    if command is None:
        exe=shutil.which("codex")
        if not exe:return {"state":"failed","reason":"未找到 Codex CLI，请安装并登录","returncode":None}
        command=[exe,"-a","never","exec","--ignore-user-config","--ephemeral","--skip-git-repo-check","--sandbox",sandbox,"--json","-o",str(report)]
        if schema:command+=["--output-schema",str(Path(schema).resolve())]
        if model:command+=["--model",model]
        command+=["-"]
    start=time.monotonic()
    try:
        flags={"creationflags":subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=="nt" else {"start_new_session":True}
        with (out/"events.jsonl").open("wb") as stdout, (out/"stderr.log").open("wb") as stderr:
            proc=subprocess.Popen(command,cwd=project,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,**flags)
            try: proc.communicate(prompt.encode("utf-8"),timeout=timeout)
            except subprocess.TimeoutExpired:
                if os.name=="nt":
                    subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,check=False)
                else: os.killpg(proc.pid,signal.SIGKILL)
                proc.communicate(timeout=10)
                return {"state":"timeout","returncode":proc.returncode,"reason":"任务超时，已终止子进程","seconds":round(time.monotonic()-start,2)}
        state="completed" if proc.returncode==0 and report.is_file() and report.stat().st_size else "failed"
        return {"state":state,"returncode":proc.returncode,"reason":"" if state=="completed" else ("Codex退出非零" if proc.returncode else "未返回有效结果文件"),"seconds":round(time.monotonic()-start,2)}
    except (OSError,subprocess.SubprocessError) as e:
        return {"state":"failed","returncode":None,"reason":str(e),"seconds":round(time.monotonic()-start,2)}
