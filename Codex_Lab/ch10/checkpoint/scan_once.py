"""只读巡检。标准输出仅含 JSON 数组，诊断信息发往标准错误。"""
import argparse
import json
import sqlite3
import sys
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path


def scan(path):
    path=Path(path).resolve()
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as c:
        c.row_factory=sqlite3.Row
        c.execute("PRAGMA query_only=ON")
        has_ledger=c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='after_sales_requests'").fetchone()
        extra=",a.status AS business_status,a.version,a.contact_status" if has_ledger else ""
        join=" LEFT JOIN after_sales_requests a ON a.request_id=c.id " if has_ledger else " "
        rows=c.execute("SELECT c.*"+extra+" FROM cases c"+join+
                       "WHERE c.due<=? AND c.state NOT IN ('已办结','已拒绝','已取消','已转人工') ORDER BY c.due,c.id",
                       (time.time(),))
        result=[]
        for row in rows:
            item=dict(row)
            item.update(todo_id="TD-"+row["id"],request_id=row["id"],owner="网店值班客服",
                        next_check_at=datetime.fromtimestamp(row["due"]).astimezone().isoformat(timespec="seconds"),
                        next_action="核实门店回执，请勿提前通知顾客出发" if row["state"]=="待预留" else "核对当前办理进度",
                        promised=False)
            result.append(item)
        print(f"{datetime.now().astimezone().isoformat(timespec='seconds')} MODE=READ_ONLY DB={path} COUNT={len(result)} WRITES={c.total_changes}",file=sys.stderr)
        return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True)
    args=p.parse_args()
    if not args.db.is_file():
        p.error("数据库不存在，请先在售后服务登记申请")
    try:
        print(json.dumps(scan(args.db),ensure_ascii=False,indent=2))
    except sqlite3.Error as exc:
        p.error("无法读取业务库，请检查路径及表结构："+str(exc))
