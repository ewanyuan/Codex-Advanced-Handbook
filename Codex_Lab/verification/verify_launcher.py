"""在临时副本验证附录 D 的统一启动命令。仅监听本机，不调用模型。"""
import contextlib
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

from prepare_s01 import prepare

SOURCE = Path(__file__).resolve().parents[1]


def ports():
    for _ in range(100):
        with socket.socket() as a, socket.socket() as b:
            a.bind(("127.0.0.1", 0))
            port = a.getsockname()[1]
            if port == 65535:
                continue
            try:
                b.bind(("127.0.0.1", port + 1))
                return port
            except OSError:
                continue
    raise RuntimeError("没有找到可用的连续本机端口")


@contextlib.contextmanager
def running(cmd, folder):
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
               if os.name == "nt" else {"start_new_session": True})
    with tempfile.TemporaryFile() as log:
        proc = subprocess.Popen(cmd, cwd=folder, stdout=log, stderr=subprocess.STDOUT, **options)
        try:
            yield proc
        except Exception:
            log.seek(0)
            print(log.read().decode("utf-8", "replace")[-1500:], file=sys.stderr)
            raise
        finally:
            if proc.poll() is None:
                if os.name == "nt":
                    # Stop only this isolated test launcher's process tree.
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                                   stdout=subprocess.DEVNULL, check=False)
                else:
                    os.killpg(proc.pid, signal.SIGINT)
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    if os.name == "nt":
                        proc.kill()
                    else:
                        os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=5)


def page(proc, port):
    for _ in range(120):
        if proc.poll() is not None:
            raise RuntimeError(f"启动器提前结束，状态 {proc.returncode}")
        try:
            with urlopen(f"http://127.0.0.1:{port}/", timeout=1) as response:
                return response.read().decode("utf-8")
        except OSError:
            time.sleep(0.08)
    raise RuntimeError(f"本机端口 {port} 未就绪")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "Codex_Lab"
        shutil.copytree(SOURCE, folder, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", "data", "runs", "*.db", "*.sqlite*", ".git", "my-project"))
        prepare(Path(tmp))
        for n in (6, 7, 8, 9, 10):
            port = ports()
            cmd = [sys.executable, "start.py", "--chapter", str(n), "--port", str(port),
                   "--no-browser", "--offline"]
            if n == 10:
                cmd.extend(["--db", str(Path(tmp)/"business.db"),
                            "--knowledge-db", str(Path(tmp)/"catalog.db")])
            elif n >= 8:
                cmd.extend(["--db", str(Path(tmp)/f"ch{n}.db")])
            with running(cmd, folder) as proc:
                expected = "咨询原型" if n < 8 else "AI 售后客服"
                if expected not in page(proc, port):
                    raise AssertionError(f"第 {n} 章首页缺少 {expected}")
                if n == 10 and "商品咨询助手" not in page(proc, port+1):
                    raise AssertionError("售前端口未返回商品咨询助手")
            print(f"第 {n} 章启动器和本机网页通过", flush=True)


if __name__ == "__main__":
    main()
