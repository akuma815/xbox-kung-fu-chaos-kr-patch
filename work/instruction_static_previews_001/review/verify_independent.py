"""Independent expected math; imports renderer only as the system under test."""
import pathlib,struct,json,hashlib,math,re,sys,itertools
import numpy as np
P=pathlib.Path(__file__).resolve().parents[3]; H=P/'work/instruction_static_previews_001'
sys.path.insert(0,str(H));import render_core as actual
F=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads((P/p).read_text(encoding='utf-8'))
c=read('work/analysis/instruction_text_consumer_001.json')
b=(P/'work/simple_unified_candidate_002/assets/fe_font_simple.abc').read_bytes()
g={r[7]:r for r in [struct.unpack_from('<4f3hH',b,k) for k in range(52,len(b),24)]}
xbe=(P/'extracted/disc/default.xbe').read_bytes();base=struct.unpack_from('<I',xbe,0x104)[0];n,sh=struct.unpack_from('<II',xbe,0x11c)
ss=[struct.unpack_from('<9I',xbe,sh-base+56*i) for i in range(n)]
def va(v,n):
 for s in ss:
  if s[1]<=v<s[1]+s[2]:return xbe[s[3]+v-s[1]:s[3]+v-s[1]+n]
icons=[struct.unpack('<4f3hH',va(0x3607a0+24*i,24)) for i in range(11)]
checks=[]
def check(ok,label):
 checks.append({'check':label,'pass':bool(ok)})
 if not ok: print('FAIL:',label)
def expected(text,m):
 rows=[re.findall(r'\\[ajgs]|[^\\]',s.replace('\n','')) for s in text.split('\\n')]
 rec=lambda t:g[ord(t)] if len(t)==1 else (*icons[m[t]][:4],*(x*23 for x in icons[m[t]][4:7]),icons[m[t]][7])
 widths=[sum(rec(t)[4]+rec(t)[6] for t in row) for row in rows]
 height=23.
 for _ in rows[1:]:height=F(height+23*F(1.2))
 over=max(widths)>640 or height>480;y=F(220.8-height/2);out=[]
 for row,width in zip(rows,widths):
  pen=math.floor(0 if over else 320-width/2);ri=[]
  for t in row:
   r=rec(t);pen=F(pen+r[4]);start=pen;pen=F(pen+r[6]);op=1.
   if over and start>640:op=0.
   if over and pen>640:op*=F(.4)
   ri.append((t,start,y,r[5],23,op))
  out.append((width,math.floor(0 if over else 320-width/2),y,ri));y=F(y+23*F(1.2))
 return height,over,out
count=0;ordinary=set()
for e in c['entries']:
 if e['role']!='instruction':continue
 text=e['draft_text'];ordinary|={ord(t) for t in re.sub(r'\\[najgs]','',text) if t!='\n'}
 ats={a['token']:a for a in c['action_icon_evidence']['actions']};ts=sorted(set(re.findall(r'\\[ajgs]',text)));configs=[]
 for table in c['action_icon_evidence']['tables']:
  for sel in range(3):configs.append({t:next(a['icon_index'] for a in ats[t]['alternatives'] if a['table']==table['va'] and a['configuration_selector']==sel) for t in ts})
 for m in {tuple(d.items()):d for d in configs}.values():
  count+=1;h,o,rr=expected(text,m);a=actual.layout(text,g,icons,m)
  check(a['height']==h and a['overflow']==o and len(a['rows'])==len(rr),e['id']+' height/rows')
  check(all((r['width'],r['start_x'],r['y'])==z[:3] for r,z in zip(a['rows'],rr)),e['id']+' row geometry')
  exp=list(itertools.chain.from_iterable(r[3] for r in rr));got=[(q['token'],q['x'],q['y'],q['width'],q['height'],q['opacity']) for q in a['items']]
  check(got==exp,e['id']+' glyph geometry')
check(not ordinary-set(g),'ABC coverage')
# Wide/height-only overflow and strict-boundary sequential opacity synthetic cases.
for text in ['A'*100,('A\\n'*19)+'A','A'*40+'\\n'+'A'*100]:
 h,o,rr=expected(text,{});a=actual.layout(text,g,icons,{})
 check(a['height']==h and a['overflow']==o and [(q['x'],q['opacity']) for q in a['items']]==[(q[1],q[5]) for r in rr for q in r[3]],'synthetic overflow '+str(len(text)))
# Independent scalar bilinear sampler. Texture-coordinate scale uses W/H, never W-1/H-1.
tex=np.array([[[x*31,y*43,(x+y)*17,(x*53+y*29)%256] for x in range(7)] for y in range(5)],dtype=np.uint8)
def scalar(tex,uv,qx,qy,w,h,px,py):
 H,W=tex.shape[:2];u=W*(uv[0]+(uv[2]-uv[0])*((px+.5-qx)/w))-.5;v=H*(uv[1]+(uv[3]-uv[1])*((py+.5-qy)/h))-.5
 ix,iy=math.floor(u),math.floor(v);fx,fy=u-ix,v-iy
 return [sum(float(tex[min(H-1,max(0,iy+dy)),min(W-1,max(0,ix+dx)),k])*(fx if dx else 1-fx)*(fy if dy else 1-fy) for dx in (0,1) for dy in (0,1)) for k in range(4)]
for uv in [(0,0,1,1),(.12,.17,.79,.88),(0,.1,1,.9)]:
 box,samples=actual.sample_quad(tex,uv,2.2,1.7,9,8)
 errors=[]
 for y in range(box[1],box[3]):
  for x in range(box[0],box[2]):errors.append(max(abs(a-b) for a,b in zip(samples[y-box[1],x-box[0]],scalar(tex,uv,2.2,1.7,9,8,x,y))))
 check(max(errors)<1e-10,'scalar W*U H*V bilinear '+str(uv))
# Independent source-over at every synthetic occupied pixel, including shadow/text overlap and colored icon.
style={'index':23,'text_rgba':[90,60,20,255],'shadow_rgba':[0,0,0,210]}
items=[{'kind':kind,'uv':[0,0,1,1],'x':x,'y':2.2,'width':8.,'height':7.,'opacity':op,'row_1based':1} for kind,x,op in [('font',2.3,1.),('icons',7.1,.4)]]
model={'items':items,'authored_row_count':1};img,_=actual.render_scene(model,style,{'font':tex,'icons':tex});pix=np.asarray(img)
maxerr=0
for py in range(1,13):
 for px in range(1,19):
  dst=[232.,232.,232.]
  for q in items:
   for shadow in (True,False):
    x=q['x']+(1.5 if shadow else 0);y=q['y']+(1.5 if shadow else 0)
    if not (x<=px+.5<x+q['width'] and y<=py+.5<y+q['height']):continue
    color=([0,0,0,255] if shadow else [255]*4) if q['kind']=='icons' else style['shadow_rgba' if shadow else 'text_rgba']
    s=scalar(tex,q['uv'],x,y,q['width'],q['height'],px,py)
    mod=[round(s[k]*color[k]/255*(q['opacity'] if k==3 else 1)) for k in range(4)];alpha=mod[3]/255
    dst=[mod[k]*alpha+dst[k]*(1-alpha) for k in range(3)]
  maxerr=max(maxerr,max(abs(round(dst[k])-int(pix[py,px,k])) for k in range(3)))
check(maxerr==0,'scalar per-glyph shadow/icon tint/source-over pixels')
for path,digest in actual.PINS.items():check(sha((P/path).read_bytes())==digest,'pinned source '+path)
report={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':checks,'unique_layout_variants':count,'ordinary_codepoints':len(ordinary),'core_sha256':sha((H/'render_core.py').read_bytes()),'independent_expected_math':True,'scalar_blend_max_pixel_difference':maxerr,'limits':['CPU diagnostic approximation only; no runtime verification.','Generated-image artifact checks pending output creation.']}
(H/'review/independent_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(report['status'],len(checks),'checks',count,'layouts')
