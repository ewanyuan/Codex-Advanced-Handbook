"""离线整理已经核对的公开网页索引快照；不是在线爬虫。"""
import argparse,csv,json
from datetime import date
from pathlib import Path
def select(records, start, end, limit):
    lo, hi = date.fromisoformat(start), date.fromisoformat(end)
    if lo > hi or limit < 1: raise ValueError("日期范围或条数错误")
    by_url = {}
    for r in records:
        day = date.fromisoformat(r["date"])
        if lo <= day <= hi and r["url"].startswith("https://"):
            by_url.setdefault(r["url"], r)
    return sorted(by_url.values(),key=lambda r:r["date"],reverse=True)[:limit]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--from",dest="start",default="2026-12-01")
    p.add_argument("--to",dest="end",default="2026-12-26")
    p.add_argument("--limit",type=int,default=5)
    p.add_argument("--output",type=Path,default=Path("研究成果_快照参考.csv"))
    a=p.parse_args()
    records=json.loads(Path(__file__).with_name("research_snapshot.json").read_text(encoding="utf-8"))["records"]
    rows=select(records,a.start,a.end,a.limit)
    with a.output.open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["原标题","发布日期","主要内容","原文地址"])
        w.writerows((r["title"],r["date"],r["summary"],r["url"]) for r in rows)
    print(f"离线快照：{len(rows)}条，重复链接已去除。输出：{a.output}")
if __name__=="__main__": main()
