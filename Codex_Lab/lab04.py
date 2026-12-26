"""One entry point for four chapter-4 supplemental experiments."""
from pathlib import Path
import sys,subprocess
BASE=Path(__file__).resolve().parent/"ch04"/"独立实验"
TASKS={"05":("02_净销售额API","compare_modes.py"),"07":("06_REA教学程序","sample_lab.py"),"14":("05_软件调用Codex","skill_trials.py"),"15":("05_软件调用Codex","project_manager.py")}
if len(sys.argv)<2 or sys.argv[1] not in TASKS:
    print("用法：\n  python lab04.py 05 [--live]\n  python lab04.py 07 prepare | verify --run-dir <目录>\n  python lab04.py 14 prepare | run | summarize --run-dir <目录>\n  python lab04.py 15 [--port 8768]")
    raise SystemExit(0 if len(sys.argv)<2 or sys.argv[1] in ("--help","-h") else 2)
directory,script=TASKS[sys.argv[1]]
raise SystemExit(subprocess.run([sys.executable,str(BASE/directory/script),*sys.argv[2:]],cwd=BASE/directory).returncode)
