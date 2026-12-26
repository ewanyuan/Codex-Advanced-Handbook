"""Interactive API setup. The reader, not Codex, enters the secret in a local terminal."""
import argparse
import getpass
import sys
import warnings
from api_config import APIHTTPError, ConfigError, _native_backend, load_config, model_ids, probe, save_config


def main():
    p = argparse.ArgumentParser(description="Codex进阶手册：一次性配置本机API（不显示或记录密钥）")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--status", action="store_true", help="仅检查本机配置，不联网、不输出密钥")
    g.add_argument("--check", action="store_true", help="用保存的配置进行两次真实API请求（可能计费）")
    a = p.parse_args()
    try:
        if a.status or a.check:
            key, model, source = load_config()
            print(f"已配置：{source}；模型：{model}（不显示密钥）")
            if a.check:
                probe(key, model)
                print("验证通过：Responses API工具调用及文本答复。")
            return 0
        # Check storage and interactive input before sending or accepting credentials.
        _native_backend()
        if not sys.stdin.isatty():
            raise ConfigError("请在本机可交互的终端中运行配置程序，不要在Codex对话或自动化终端输入密钥。")
        print("密钥仅写入操作系统凭据管理器。模型ID保存在本用户的本机配置；不会写入学习项目。")
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                key = getpass.getpass("粘贴 API 密钥后回车（不回显）：").strip()
            except getpass.GetPassWarning:
                raise ConfigError("终端无法隐藏输入，请改用本机系统终端。") from None
        if not key:
            raise ConfigError("没有输入密钥。")
        ids = model_ids(key)
        print("本账号可见的模型ID（并非每个模型都支持文本/工具调用）：")
        for i, model in enumerate(ids, 1):
            print(f"{i:3}. {model}")
        while True:
            value = input("输入支持文本和函数工具调用的模型编号，或输入 q 退出：").strip()
            if value.lower() == "q":
                print("已取消，原有配置不变。")
                return 1
            if value.isdigit() and 1 <= int(value) <= len(ids):
                model = ids[int(value)-1]
            else:
                print("请输入列表中的有效编号。")
                continue
            if input(f"验证 {model}（两次真实API请求，可能计费），输入 y 确认：").strip().lower() != "y":
                continue
            try:
                probe(key, model)
            except ConfigError as exc:
                print(exc)
                if isinstance(exc, APIHTTPError) and exc.status == 429:
                    print("本次验证已停止。请按提示处理后重新运行配置程序，原有配置不变。")
                    return 1
                continue
            save_config(key, model)
            print(f"配置成功：{model}。已验证Responses API工具调用及文本答复。")
            print("现在可关闭终端，由本机同一用户的Codex启动各章程序。")
            return 0
    except (KeyboardInterrupt, EOFError):
        print("\n已取消。"); return 1
    except ConfigError as exc:
        print(exc, file=sys.stderr); return 1


if __name__ == "__main__":
    raise SystemExit(main())
