"""给计划任务调用的单次待办检查，不启动模型。默认数据库必须显式给出。"""
import argparse,json
from service import Service
p=argparse.ArgumentParser();p.add_argument("--db",required=True);a=p.parse_args()
from pathlib import Path
if not Path(a.db).is_file():raise SystemExit("数据库不存在；先启动第9章并登记一条申请")
s=Service(a.db,9);print(json.dumps(s.overdue(),ensure_ascii=False,indent=2))
