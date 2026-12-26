from pathlib import Path
import subprocess,sys,time,os,signal,json,shutil,tempfile
from urllib.request import urlopen
source=Path(__file__).resolve().parent.parent
# Run on an independent temporary copy; never delete the reader's database.
tmp=tempfile.TemporaryDirectory()
r=Path(tmp.name)/'Codex_Lab'
shutil.copytree(source,r,ignore=shutil.ignore_patterns('__pycache__','*.pyc','data','runs'))
res=[]
for chapter in (6,7,8,9,10):
 p=subprocess.Popen([sys.executable,str(r/'start.py'),'--chapter',str(chapter),'--port','18820','--no-browser','--offline'],cwd=r,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True,text=True)
 try:
  for i in range(100):
   try:
    data=urlopen('http://127.0.0.1:18820',timeout=.3).read().decode();break
   except OSError:time.sleep(.05)
  else:raise RuntimeError('launcher not ready')
  assert ('咨询原型' in data if chapter in (6,7) else 'AI 售后客服' in data)
  if chapter==10:
   for _ in range(100):
    try:
     assert '商品咨询助手' in urlopen('http://127.0.0.1:18821',timeout=1).read().decode();break
    except OSError:time.sleep(.05)
   else:raise RuntimeError('advisor not ready')
  res.append({'chapter':chapter,'result':'根目录启动器通过HTTP检查'})
 finally:
  os.killpg(p.pid,signal.SIGINT)
  try:p.wait(timeout=8)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=5)
  print(chapter,res[-1] if res and res[-1]["chapter"]==chapter else "FAILED",flush=True)
(source/'verification/启动器验证.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
tmp.cleanup()
