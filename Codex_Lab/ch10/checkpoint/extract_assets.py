"""将第9章既有正式知识提取到独立目录库；保留原始售后数据库不变。"""
import argparse,hashlib,json,sqlite3
from pathlib import Path
from knowledge import connection,init,version,EXPECTED

def extract(source,business,catalog):
    source,business,catalog=map(lambda p:Path(p).resolve(),(source,business,catalog))
    if len({source,business,catalog})!=3 or not source.is_file() or business.exists() or catalog.exists():
        raise ValueError("源库必须存在；两个输出必须独立且尚不存在")
    source_sha=hashlib.sha256(source.read_bytes()).hexdigest()
    created=[]
    try:
        with connection(source,True) as src:
            src.execute("BEGIN")
            records=[tuple(r) for r in src.execute("SELECT * FROM knowledge ORDER BY product,batch,part")]
            batches=[tuple(r) for r in src.execute("SELECT * FROM knowledge_batches WHERE status='已发布'")]
            v=version(src)
            if len(records)!=3 or any(r[5]!=1 for r in records) or v!=1 or {r[4] for r in records}!=EXPECTED["S01"] or len(batches)!=1 or batches[0][0]!="S01" or hashlib.sha256(batches[0][1].encode()).hexdigest()!=batches[0][2] or not batches[0][5] or batches[0][6]!=1:
                raise ValueError("请先在第9章审核发布 S01；正式知识或原始资料不完整")
            candidates=json.loads(batches[0][3])
            if {tuple(r[k] for k in ("product","batch","part","result","evidence")) for r in candidates}!={r[:5] for r in records}:
                raise ValueError("已发布记录与审核材料不一致")
            for p in (business,catalog):
                p.parent.mkdir(parents=True,exist_ok=True)
                p.touch(exist_ok=False);created.append(p)
            with connection(business) as dst:
                src.backup(dst)
                dst.executescript("DROP TABLE knowledge; DROP TABLE knowledge_batches; DELETE FROM meta WHERE key='knowledge_version';")
            with connection(catalog) as dst:
                init(dst)
                dst.executemany("INSERT INTO knowledge VALUES(?,?,?,?,?,?)",records)
                dst.execute("INSERT INTO knowledge_batches VALUES(?,?,?,?,?,?,?)",batches[0])
                dst.execute("UPDATE meta SET value=? WHERE key='knowledge_version'",(str(v),))
                dst.execute("INSERT INTO events(kind,detail) VALUES('knowledge_extract',?)",("提取已审核的 S01，保留版本 "+str(v),))
        if source_sha!=hashlib.sha256(source.read_bytes()).hexdigest():
            raise ValueError("提取期间源库发生变化，请先停止第九章服务再试")
        return {"source_sha256":source_sha,"knowledge_version":v,"records":len(records),"published_batches":len(batches),"business_db":str(business),"knowledge_db":str(catalog)}
    except BaseException:
        for p in created:p.unlink(missing_ok=True)
        raise

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("source","business-db","knowledge-db"):p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args();print(json.dumps(extract(a.source,a.business_db,a.knowledge_db),ensure_ascii=False))
