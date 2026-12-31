import hashlib,json,subprocess,sys
from pathlib import Path
B=Path(__file__).resolve().parent;sample=B/'samples/test.mp4'
sample.parent.mkdir(exist_ok=True)
if not sample.exists():subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-f','lavfi','-i','testsrc2=size=320x180:rate=15','-f','lavfi','-i','sine=frequency=440:sample_rate=22050','-t','30','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(sample)],check=True)
digest=lambda:hashlib.sha256(sample.read_bytes()).hexdigest()
before=digest()
p=subprocess.Popen([sys.executable,str(B/'video_server.py')],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
logs=[]
def q(method,params):
 msg={'jsonrpc':'2.0','id':len(logs)+1,'method':method,'params':params}
 p.stdin.write(json.dumps(msg)+'\n');p.stdin.flush();reply=json.loads(p.stdout.readline());logs.append({'request':msg,'response':reply});return reply['result']
def call(name,args):
 return q('tools/call',{'name':name,'arguments':args})
try:
 q('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'本地协议测试客户端','version':'1.0'}})
 p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');p.stdin.flush()
 assert {t['name'] for t in q('tools/list',{})['tools']}=={'get_video_info','trim_video','extract_audio'}
 i=call('get_video_info',{'file':'test.mp4'});assert abs(json.loads(i['content'][0]['text'])['duration']-30)<.2
 for name,args,length in [('trim_video',{'file':'test.mp4','start':5,'end':15},10),('extract_audio',{'file':'test.mp4'},30)]:
  r=call(name,args);d=json.loads(r['content'][0]['text']);assert not r['isError'] and abs(d['duration']-length)<.5 and (B/d['file']).stat().st_size>0
  streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name','-of','json',str(B/d['file'])]))['streams']
  tracks={s['codec_type']:s['codec_name'] for s in streams}
  if name=='trim_video':assert 'video' in tracks and 'audio' in tracks
  else:assert tracks=={'audio':'mp3'}
  logs[-1]['verified_tracks']=tracks
 for start,end in ((15,5),(0,31),(-1,10),(True,5)):
  assert call('trim_video',{'file':'test.mp4','start':start,'end':end})['isError']
 for file in ('missing.mp4','../server.py'):assert call('get_video_info',{'file':file})['isError']
 assert digest()==before
 print(json.dumps({'mode':'真实本地MCP协议测试，非Codex客户端','original_sha256':before,'original_unchanged':True,'logs':logs},ensure_ascii=False,indent=2))
finally:p.stdin.close();p.wait(timeout=10)
