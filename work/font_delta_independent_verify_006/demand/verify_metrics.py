import json,math,struct,hashlib,sys
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,s):
 if not x:raise ValueError(s)
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
pins={}
def read(p,h=None):
 b=(ROOT/p).read_bytes();v=sha(b);need(h is None or v==h,'pin '+p);pins[p]=v;return b
def js(p,h=None):return json.loads(read(p,h))
def parse(b):
 header=struct.unpack_from('<5I2HI',b);count=header[-1];need(len(b)==28+24*count,'ABC size')
 rows=[struct.unpack_from('<4f3hH',b,28+i*24)for i in range(count)];g={r[-1]:r for r in rows[1:]}
 need(list(g)==sorted(g)and len(g)==count-1,'ordered unique ABC');return header,g
# Independent alpha-only BC3 decoder. Color QA is performed by parent reviewer.
def alpha(raw):
 need(len(raw)==512*2048,'BC3 size');out=bytearray(512*2048)
 for n in range(len(raw)//16):
  b=raw[n*16:n*16+16];a,z=b[:2];p=[a,z]+([( (7-i)*a+i*z)//7 for i in range(1,7)]if a>z else [((5-i)*a+i*z)//5 for i in range(1,5)]+[0,255]);bits=int.from_bytes(b[2:8],'little');by,bx=divmod(n,128)
  for k in range(16):out[(by*4+k//4)*512+bx*4+k%4]=p[(bits>>(3*k))&7]
 return Image.frombytes('L',(512,2048),bytes(out))
def bounds(r,im,height):
 u,v,U,V,left,width,adv,c=r;x,y,X,Y=u*512,v*2048,U*512,V*2048
 box=(max(0,math.floor(x-.5)),max(0,math.floor(y-.5)),min(512,math.floor(X-.5)+2),min(2048,math.floor(Y-.5)+2))
 b=im.crop(box).getbbox()
 if b is None:return None
 b=(b[0]+box[0],b[1]+box[1],b[2]+box[0],b[3]+box[1])
 return [max(0,(b[0]-.5-x)/(X-x))*width,max(0,(b[1]-.5-y)/(Y-y))*height,min(1,(b[2]+.5-x)/(X-x))*width,min(1,(b[3]+.5-y)/(Y-y))*height]
def measure(text,style,fonts):
 family,scale0=('simple',.8)if style==3 else ('ornate',.7)
 need(style in (3,11,13),'unsupported style');mult=.8 if text.startswith('<0.8>')else 1.;body=text[5:]if mult==.8 else text
 rows=body.split('\\n');need(not any(c in body.replace('\\n','')for c in '<>{}\\\r\n\0'),'unknown control')
 header,g,im=fonts[family];scale=f32(f32(scale0)*f32(mult));results=[]
 for textrow in rows:
  missing=sorted(set(ord(c)for c in textrow)-set(g));need(not missing,'missing glyph '+str(missing));pen=0.;bs=[]
  for c in textrow:
   r=g[ord(c)];pen=f32(pen+f32(r[4]*scale));b=bounds(r,im,header[1]);need(b is not None or c==' ','unexpected blank glyph')
   if b:bs.append([b[0]*scale+pen,b[1]*scale,b[2]*scale+pen,b[3]*scale])
   pen=f32(pen+f32(r[6]*scale))
  union=[min(b[0]for b in bs),min(b[1]for b in bs),max(b[2]for b in bs),max(b[3]for b in bs)]if bs else None
  width=f32(sum(g[ord(c)][4]+g[ord(c)][6]for c in textrow)*scale)
  results.append(dict(text=textrow,measured_width=width,sequential_f32_pen=pen,decoded_alpha_support_bounds=union,missing=[]))
 height=header[1]
 for _ in rows[1:]:height=f32(height+header[1])
 return dict(style=style,family=family,source_scale=scale0,prefix_multiplier=mult,effective_scale=scale,controls=(['<0.8>']if mult==.8 else [])+['\\n']*(len(rows)-1),line_spacing=1.,rows=results,max_width=max(r['measured_width']for r in results),height=f32(height*scale),runtime_or_full_screen_fit=False)
def main():
 review=js('work/sound_title_proposals_review_001/review.json','753f8a5a0e939b88bd3ca429b53bc2f055ddf063c46d3e6c2f36230fdb8814c0');team=js('work/unknown_font_routes_017/team_metrics.json');read('work/unknown_font_routes_017/report.md');audit=js('work/analysis/ui_font_requirements_016.json',team['inputs']['work/analysis/ui_font_requirements_016.json'])
 fonts={}
 for f in ('simple','ornate'):
  p='work/font_delta_candidates_006/assets/'+f+'/';h,g=parse(read(p+'fe_font_'+f+'.abc'));fonts[f]=(h,g,alpha(read(p+'atlas.bc3')))
 entries=[];need(len(review['entries'])==8 and len(team['rows'])==4,'scope')
 for e in review['entries']+team['rows']:
  isteam='PLAYER_TEAM_'in e['id'];t=e['draft_text']
  if isteam:
   a=next(x for x in audit['unknown_route_entries']if x['id']==e['id']);need(a['draft_text']==t and a['wording_id']==e['wording_id'],'team authored binding');need(t.startswith('<0.8>')and t.count('\\n')==1,'team protected controls')
  else:
   a=js(e['authored_path'],e['authored_sha256']);need(next(x for x in a['entries']if x['id']==e['id'])['draft_text']==t,'authored binding');need(sha(t.encode())==e['wording_sha256'],'wording hash')
  styles=[11,13]if isteam or 'IDS_MUSIC_'in e['id']else [3];need([p['style_index']for p in e['profiles']]==styles,'source styles');profiles=[measure(t,s,fonts)for s in styles]
  for old,new in zip(e['profiles'],profiles):
   need(old['source_style_scale']==new['source_scale']and old['prefix_multiplier']==new['prefix_multiplier']and old['protected_controls']==new['controls'],'style/control preservation')
   for oldr,newr in zip(old['rows'],new['rows']):
    need(oldr['text']==newr['text'],'row preservation')
    if oldr['measured_width_range']is not None:need(oldr['measured_width_range']==[newr['measured_width']]*2,'unchanged complete metric')
  units=len(t.encode('utf-16le'))//2;raw=e['id']=='global_en:IDS_MUSIC_KUNG_FU_CHAOS';guard=units<=31 and not any(c in t for c in '\0\r\n');need(not raw or guard,'raw copied soundtrack capacity')
  entries.append(dict(id=e['id'],draft_text=t,utf16_code_units=units,profiles=profiles,raw_soundtrack_copy=dict(applies=raw,units_including_NUL=units+1,conservative_31_plus_NUL_pass=guard)if raw else None,song_copy_diagnostic_only=guard if 'IDS_MUSIC_'in e['id']and not raw else None,human_approved=False,selected_for_build=False))
 tests=[]
 for label,fn in [('missing SIMPLE pp eu',lambda:measure(chr(0xC058),3,dict(fonts,simple=(fonts['simple'][0],{c:r for c,r in fonts['simple'][1].items()if c!=0xC058},fonts['simple'][2])))),('invalid control',lambda:measure('<0.6>x',3,fonts))]:
  try:fn()
  except ValueError as e:tests.append(dict(test=label,rejected=str(e)))
  else:raise ValueError('mutation accepted '+label)
 for p,h in pins.items():need(sha((ROOT/p).read_bytes())==h,'input mutation '+p)
 result=dict(status='PASS_STATIC_METRICS_ONLY',entries=entries,units=12,profile_count=sum(len(e['profiles'])for e in entries),all_missing_glyphs=[],pins=pins,reviewer_sha256=sha(Path(__file__).read_bytes()),mutation_rejections=tests,limits=['No missing glyph substitution. All12 exact authored strings remain unapproved and unselected.','Float32 aggregate metric and sequential pen are both reported; x87 intermediates are not simulated.','Decoded alpha bounds are a static support envelope, not GPU interpolation, shadow, Wonk, selected-state, clipping, safe-area or widget fit.','Short-team routes retain conditional-source limitations and18 unresolved routes. Full team names are not joined.','Raw soundtrack copy31 UTF16 units plus NUL is separate from layout; song guards diagnostic only. No arbitrary user-media or persistence claim.'])
 b=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();out=HERE/'metrics.json'
 if '--check'in sys.argv:need(out.read_bytes()==b,'replay mismatch')
 else:
  with out.open('xb')as f:f.write(b)
 print(json.dumps(dict(status=result['status'],report_sha256=sha(b),profiles=result['profile_count'],summary=[dict(id=e['id'],widths=[p['max_width']for p in e['profiles']],height=e['profiles'][0]['height'])for e in entries])))
if __name__=='__main__':main()
