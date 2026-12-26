import argparse,json
from agent import respond
from service import Service,RuleError
p=argparse.ArgumentParser();p.add_argument("--order");p.add_argument("--message");g=p.add_mutually_exclusive_group();g.add_argument("--live",dest="live",action="store_true");g.add_argument("--offline",dest="live",action="store_false");p.set_defaults(live=True);a=p.parse_args()
if a.live:
    from api_config import require_config
    require_config()
print("真实API模式（可能计费）" if a.live else "规则模拟（不调用模型）")
try:
    order=a.order or input("订单编号（A001/B001/C001）：").strip()
    msg=a.message or input("顾客诉求：").strip()
    print(json.dumps(respond(Service(),order,msg,a.live),ensure_ascii=False,indent=2))
except RuleError as e:raise SystemExit(str(e))
