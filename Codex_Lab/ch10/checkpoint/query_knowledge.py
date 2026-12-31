"""同一已发布数据库的只读 CLI，供 Codex/Skill 核查；不初始化或写入数据库。"""
import argparse,json,sqlite3
from pathlib import Path
from knowledge import lookup,shared_lookup

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True)
    for key in ("product","batch","part"):p.add_argument("--"+key,required=True)
    p.add_argument("--contract",action="store_true",help="按表 10-5 返回英文状态及简短依据编号")
    a=p.parse_args()
    if not a.db.is_file():p.error("没有可用的正式共享知识数据库")
    try:
        with sqlite3.connect(a.db.resolve().as_uri()+"?mode=ro",uri=True) as c:
            c.row_factory=sqlite3.Row
            r=(shared_lookup if a.contract else lookup)(c,a.product,a.batch,a.part)
    except (sqlite3.Error,TypeError,ValueError) as exc:p.error("无法读取正式知识："+str(exc))
    print(json.dumps(r,ensure_ascii=False))
if __name__=="__main__":main()
