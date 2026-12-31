"""只开放三项本地音视频工具。实际调用 FFmpeg、FFprobe；STDIO JSON-RPC。"""
from pathlib import Path
import json,subprocess,sys,uuid,math
BASE=Path(__file__).resolve().parent;SAMPLES=BASE/'samples';OUT=BASE/'outputs'
def safe(name):
 if not isinstance(name,str) or Path(name).is_absolute() or SAMPLES.resolve()!=BASE/'samples':
  raise ValueError('只允许使用 samples 内的相对路径')
 p=(SAMPLES/name).resolve()
 if not p.is_relative_to(SAMPLES.resolve()) or not p.is_file():raise ValueError('文件不存在或越出samples目录')
 return p
def exe(args):
 return subprocess.run(args,capture_output=True,encoding="utf-8",errors="replace",check=True,timeout=90).stdout
def info(file):
 p=safe(file);d=json.loads(exe(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
 return {'duration':float(d['format']['duration']),'streams':[{k:s[k] for k in ('codec_type','codec_name','width','height') if k in s} for s in d['streams']]}
def generate(file,kind,start=None,end=None):
 p=safe(file)
 if OUT.resolve()!=BASE/'outputs':raise ValueError('输出目录不能指向其他位置')
 OUT.mkdir(exist_ok=True)
 if kind=='clip':
  if not all(type(x) in (int,float) and math.isfinite(x) for x in (start,end)) or not 0<=start<end<=info(file)['duration']:raise ValueError('起止时间不在视频范围内')
  dest=OUT/(uuid.uuid4().hex+'.mp4');args=['-ss',str(start),'-i',str(p),'-t',str(end-start),'-c:v','libx264','-c:a','aac',str(dest)]
 else:
  dest=OUT/(uuid.uuid4().hex+'.mp3');args=['-i',str(p),'-vn','-c:a','libmp3lame',str(dest)]
 exe(['ffmpeg','-nostdin','-v','error','-n',*args])
 return {'file':'outputs/'+dest.name,'bytes':dest.stat().st_size,'duration':float(exe(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(dest)]))}
def tool(name,desc,fields):
 return {'name':name,'description':desc,'inputSchema':{'type':'object','properties':{k:{'type':t} for k,t in fields.items()},'required':list(fields),'additionalProperties':False}}
TOOLS=[tool('video_info','获取视频时长、分辨率和音轨',{'file':'string'}),tool('clip_video','截取指定时段并另存',{'file':'string','start':'number','end':'number'}),tool('extract_audio','提取音频为MP3',{'file':'string'})]
BOOK_NAMES={'video_info':'get_video_info','clip_video':'trim_video'}
BOOK_TOOLS=[dict(t,name=BOOK_NAMES.get(t['name'],t['name'])) for t in TOOLS]
def handle(m,tools=TOOLS):
 if 'id' not in m:return
 method=m['method'];p=m.get('params',{});i=m['id']
 try:
  if method=='initialize':res={'protocolVersion':p.get('protocolVersion','2025-06-18'),'capabilities':{'tools':{}},'serverInfo':{'name':'teaching-video','version':'1.0'}}
  elif method=='tools/list':res={'tools':tools}
  elif method=='ping':res={}
  elif method=='tools/call':
   name=p['name'];args=p.get('arguments',{});f=next((x for x in tools if x['name']==name),None)
   if f is None:raise ValueError('不支持的工具')
   if set(args)!=set(f['inputSchema']['required']):raise ValueError('输入字段不匹配')
   data=info(**args) if name in ('video_info','get_video_info') else generate(kind='clip' if name in ('clip_video','trim_video') else 'audio',**args)
   res={'content':[{'type':'text','text':json.dumps(data,ensure_ascii=False)}],'isError':False}
  else:return {'jsonrpc':'2.0','id':i,'error':{'code':-32601,'message':'Method not found'}}
 except (ValueError,TypeError,KeyError,OverflowError,subprocess.SubprocessError,OSError) as e:
  res={'content':[{'type':'text','text':str(e)}],'isError':True}
 return {'jsonrpc':'2.0','id':i,'result':res}

def serve(tools=TOOLS):
 for line in sys.stdin:
  try:
   r=handle(json.loads(line),tools)
   if r is not None:print(json.dumps(r,ensure_ascii=True),flush=True)
  except Exception:print(json.dumps({'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':'Parse error'}}),flush=True)

if __name__=='__main__':
 serve()
