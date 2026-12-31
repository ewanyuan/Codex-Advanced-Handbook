"""售后咨询命令行，使用 --offline 可在无 API 的环境中练习。"""
import argparse
import json

from agent import respond
from service import Service, RuleError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order")
    parser.add_argument("--message")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", dest="live", action="store_true")
    mode.add_argument("--offline", dest="live", action="store_false")
    parser.set_defaults(live=True)
    args = parser.parse_args()
    if args.live:
        from api_config import require_config
        require_config()
    print("真实 API 模式（可能计费）" if args.live else "规则模拟（不调用模型）")
    try:
        order = (args.order or input("订单编号（A001/B001/C001）：")).strip().upper()
        message = (args.message or input("顾客诉求：")).strip()
        if not message:
            raise RuleError("请输入顾客诉求。")
        print(json.dumps(respond(Service(), order, message, args.live), ensure_ascii=False, indent=2))
    except RuleError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
