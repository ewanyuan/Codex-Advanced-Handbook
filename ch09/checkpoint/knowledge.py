"""售后和售前都调用这一个只读知识查询。发布由专门的教学维护入口执行。"""
def lookup(conn, product, batch, part):
    row=conn.execute("SELECT result,evidence,version FROM knowledge WHERE product=? AND batch=? AND part=?",(product,batch,part)).fetchone()
    version=conn.execute("SELECT value FROM meta WHERE key='knowledge_version'").fetchone()[0]
    if not row:
        return {"product":product,"batch":batch,"part":part,"result":"待核实","evidence":"尚无经过确认的记录","version":int(version)}
    return {"product":product,"batch":batch,"part":part,**dict(row)}

def candidates(conn, product, batch):
    return [lookup(conn,product,batch,p) for p in ("G1","G2")]

def publish_sample(conn):
    """固定教学确认单；真实项目必须经业务专家审阅，不允许模型直接写知识。"""
    existing=conn.execute("SELECT 1 FROM knowledge WHERE evidence='教学配件确认单 K04'").fetchone()
    if existing: return int(conn.execute("SELECT value FROM meta WHERE key='knowledge_version'").fetchone()[0])
    c=int(conn.execute("SELECT value FROM meta WHERE key='knowledge_version'").fetchone()[0])+1
    conn.execute("INSERT INTO knowledge(product,batch,part,result,evidence,version) VALUES(?,?,?,?,?,?) ON CONFLICT(product,batch,part) DO UPDATE SET result=excluded.result,evidence=excluded.evidence,version=excluded.version",("C500","B","G1","适配","教学配件确认单 K04",c))
    conn.execute("UPDATE meta SET value=? WHERE key='knowledge_version'",(str(c),))
    conn.execute("INSERT INTO events(kind,detail) VALUES('knowledge_publish',?)",("K04 已确认；发布版本 "+str(c),))
    return c
