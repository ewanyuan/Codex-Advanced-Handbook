"""在临时双库上预演 S02。只读连接原库，不在原库审核或发布。"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from knowledge import connection, CatalogReader, get_batch, version
from service import Service, RuleError


def rehearse(business, catalog):
    business, catalog = Path(business).resolve(), Path(catalog).resolve()
    if business == catalog or not business.is_file() or not catalog.is_file():
        raise ValueError("请提供两份不同的现有数据库")
    with TemporaryDirectory() as folder:
        b = Path(folder)/"business.sqlite3"
        k = Path(folder)/"catalog.sqlite3"
        with connection(catalog, True) as src:
            if version(src)!=1 or get_batch(src,"S02")["status"]!="已审核":
                raise ValueError("请先对照 K04.md 审核 S02，正式库应仍为版本 1")
            with connection(k) as dst:
                src.backup(dst)
        with connection(business, True) as src, connection(b) as dst:
            src.backup(dst)
        svc=Service(b,10,k)
        reader=CatalogReader(k)
        def baseline():
            rows=svc.query("SELECT id,state FROM cases WHERE order_id='B001'")
            records=svc.query("SELECT id FROM records WHERE order_id='B001'")
            if len(rows)!=1 or rows[0]["state"]!="待预留" or len(records)!=1:
                raise ValueError("请核对第九章交接，B001 应为待预留且只有一条受理记录")
            return rows,records
        before=baseline()
        if reader.compat("C500","B","G1")["result"]!="待核实":
            raise ValueError("版本 1 出现了未预期的 B/G1 正式记录")
        if svc.publish("S02")!=2 or svc.publish("S02")!=2:
            raise ValueError("副本发布或重复发布版本异常")
        cases=[]
        for batch,part,result,code in [
                ("A","G1","适配","K01"),("A","G2","不适配","K02"),
                ("B","G2","适配","K03"),("B","G1","适配","K04"),("","G1","待核实",None)]:
            row=reader.compat("C500",batch,part)
            if (row!=svc.compat("C500",batch,part) or row["knowledge_version"]!=2 or
                    (row["result"],row["evidence_id"])!=(result,code)):
                raise ValueError(f"副本回归失败：C500 / {batch} / {part}")
            cases.append([batch,part,result,code])
        if baseline()!=before:
            raise ValueError("业务副本状态异常")
        with connection(catalog,True) as src:
            if version(src)!=1:
                raise ValueError("预演期间正式库已变化，请检查其他操作")
        return {"formal_version":1,"preview_version":2,"checks":cases,"B001":"待预留，受理 1 条"}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db",type=Path,required=True)
    parser.add_argument("--knowledge-db",type=Path,required=True)
    args=parser.parse_args()
    try:
        print(json.dumps(rehearse(args.db,args.knowledge_db),ensure_ascii=False,indent=2))
    except (RuleError,ValueError) as exc:
        parser.error(str(exc))
