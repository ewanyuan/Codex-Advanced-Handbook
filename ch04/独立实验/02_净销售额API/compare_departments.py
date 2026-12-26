import csv,json
from pathlib import Path
with Path(__file__).with_name('departments.csv').open() as f:rows=[{'department':r['department'],'previous':int(r['previous']),'current':int(r['current'])} for r in csv.DictReader(f)]
out=[{**r,'decline_percent':100*(r['previous']-r['current'])/r['previous']} for r in rows if r['previous']>0 and 100*(r['previous']-r['current'])>10*r['previous']]
assert [r['department'] for r in out]==['D02','D04','D07','D10','D18']
print(json.dumps({'checked':len(rows),'anomalies':out},ensure_ascii=False,indent=2))
