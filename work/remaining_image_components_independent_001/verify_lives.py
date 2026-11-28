from pathlib import Path
import json,struct,hashlib,copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; R=O.parents[1]; L=R/'work/lives_label_native_001'; D=L/'candidate_002'
H=lambda b:hashlib.sha256(b).hexdigest()
def j(p):return json.loads(p.read_text(encoding='utf8'))
def ck(c,m):
 if not c:raise ValueError(m)
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
# Independent directory-tree walk, not producer parser/import.
def fs(path):
 out={}; seen=set()
 with path.open('rb') as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','volume')
  def tree(sec,size,prefix):
   ck((sec,size) not in seen,'directory cycle');seen.add((sec,size));f.seek(sec*2048);b=f.read(size);pending=[0];visited=set()
   while pending:
    o=pending.pop();ck(o not in visited and o+14<=len(b),'node bounds/cycle');visited.add(o)
    le,ri,s,n,attr,nl=struct.unpack_from('<HHIIBB',b,o);ck(o+14+nl<=len(b),'name bounds');name=b[o+14:o+14+nl].decode('ascii');key=prefix+name;ck(key.lower() not in out,'duplicate');out[key.lower()]={'sector':s,'size':n,'entry':sec*2048+o,'attr':attr};ck(s*2048+n<=path.stat().st_size,'file bounds')
    pending.extend(x*4 for x in (le,ri) if x)
    if attr&16 and n:tree(s,n,key+'/')
  tree(*struct.unpack_from('<II',v,20),'')
 return out
def asset(path,e):
 with path.open('rb') as f:f.seek(e['sector']*2048);return f.read(e['size'])
def rw(b,a=0,z=None):
 z=len(b) if z is None else z;out=[]
 while a<z:
  ck(a+12<=z,'RW header');t,n,v=struct.unpack_from('<III',b,a);ck(a+12+n<=z,'RW span');out.append((t,a+12,a+12+n));a+=12+n
 ck(a==z,'RW tail');return out
def natives(b):
 roots=rw(b);ck(len(roots)==1 and roots[0][0]==22,'TXD');cs=rw(b,*roots[0][1:]);count=struct.unpack_from('<H',b,cs[0][1])[0];ns={}
 for t,a,z in cs:
  if t==21:
   q=rw(b,a,z);ck(q[0][0]==1,'native struct');a,z=q[0][1:];name=b[a+8:a+40].split(b'\0')[0].decode();ck(name not in ns,'native duplicate');ns[name]=(a,z)
 ck(count==len(ns)==73,'native count');return ns
def jam_member(b):
 ck(b[:4]==b'JAM1','JAM');base,length=struct.unpack_from('<II',b,4);ck(base+length==len(b),'JAM length');count=struct.unpack_from('<I',b,544)[0];members={}
 for i in range(count):
  p=556+28*i;v=struct.unpack_from('<7I',b,p);s=p+v[1];ck(556+28*count<=s<base,'name range');e=b.index(0,s,base);name=b[s:e].decode();ck(name not in members,'JAM duplicate');a=v[2]*2048;z=a+v[3];ck(base<=a<=z<=len(b),'JAM span');members[name]=(a,z)
 ranges=sorted(members.values());ck(all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),'JAM overlaps');return members
# Decoder implemented here, no producer or prior-verifier imports.
def bc3(data,w=128,h=32):
 ck(len(data)==w*h and w%4==h%4==0,'BC3 size');out=np.zeros((h,w,4),dtype=np.uint8)
 for i in range(len(data)//16):
  b=data[i*16:i*16+16];a,beta=b[0:2];alpha=[a,beta]
  alpha+=([((7-k)*a+k*beta)//7 for k in range(1,7)] if a>beta else [((5-k)*a+k*beta)//5 for k in range(1,5)]+[0,255])
  ai=int.from_bytes(b[2:8],'little');u,v,indices=struct.unpack_from('<HHI',b,8)
  def rgb(q):return ((q>>11)*255//31,((q>>5)&63)*255//63,(q&31)*255//31)
  # RGB565 GPU bit replication, not normalized floor.
  def rgb(q):
   rr=q>>11;gg=(q>>5)&63;bb=q&31;return (rr*8+rr//4,gg*4+gg//16,bb*8+bb//4)
  c,d=rgb(u),rgb(v);colors=[c,d,tuple((2*x+y)//3 for x,y in zip(c,d)),tuple((x+2*y)//3 for x,y in zip(c,d))]
  for k in range(16):out[(i//(w//4))*4+k//4,(i%(w//4))*4+k%4]=(*colors[(indices>>(2*k))&3],alpha[(ai>>(3*k))&7])
 return out
sel=j(L/'selection.json');spec=j(L/'adopted_spec.json');base=spec['current_baseline'];plan=j(D/'write_plan.json');t=(R/base['txd']).read_bytes();g=(R/base['jam']).read_bytes();nt=(D/'global_en.txd').read_bytes();ng=(D/'global_en.group').read_bytes();ns=natives(t);a,z=ns['hud_lives'];ma,mz=jam_member(g)['global_en.txd']
ck(H(nt)=='7f183c8dcdaa1d4980286a32f94955488799c1b339a5282e6b003398b89f7f76','TXD pin');ck(H(ng)=='4b5da0e95de800ecddd5ee88055ef163cc6c2af59d1db0942841a5ba29094250','JAM pin');ck(H(nt[a:z])=='229acda7db6d5873d1e1d1dc09be6f851275922e516df4a187bfc507f0a4d133','native pin')
ck(H((R/'workspace/text/translation/lives_numeric_suffix_proposal_001.json').read_bytes())=='6d05a86aba3086b938d1d92b8d441018ec4f6ff371adaf92a1661535f2466966','parent wording');ck(sel['format']=='%dl' and sel['assets']['hud_lives']['literal']=='목숨','numeric-first selection')
frozen={str(p):H(p.read_bytes()) for p in L.rglob('*') if p.is_file()};frozen.update({str(R/p):sha for p,sha in sel['pins'].items()})
old=bc3(t[a+92:z]);new=bc3(nt[a+92:z]);art=Image.open(R/sel['assets']['hud_lives']['path']).convert('RGBA');arr=np.array(art);mask=np.zeros((32,128),bool);mask[:,24:112]=True
ck(np.max(np.abs(new.astype(int)-np.array(Image.frombytes('RGBA',(128,32),nt[a+92:z],'bcn',(3,'DXT5'))).astype(int)))<=1,'decoder agreement')
ck(np.array_equal(new[~mask],old[~mask]),'all protected RGBA');ck(not np.any(arr[:,:,:3][arr[:,:,3]==0]),'transparent art RGB');ck(not np.any(arr[:,:,3][~mask]),'art spill');prepared=old.copy();prepared[mask]=arr[mask];clean=old.copy();clean[mask]=0
ck(H(prepared.tobytes())==sel['assets']['hud_lives']['composite_rgba_sha256'],'art composite');ck(H(clean.tobytes())==spec['english'][0]['proposed_edit']['clean_reference_rgba_sha256'],'clean reference');ck(np.array_equal(new[:,:,3],prepared[:,:,3]),'exact alpha');ck(np.max(abs(new[:,:,:3].astype(int)-prepared[:,:,:3].astype(int))[prepared[:,:,3]>0])<=20,'RGB error')
# Reconstruct selected fixed-size font/effects without running renderer.
font_path=Path(sel['font']['path']);ck(H(font_path.read_bytes())==sel['font']['sha256'],'font');cm=TTFont(font_path).getBestCmap();ck(all(cm.get(ord(c))==sel['font']['cmap'][c] for c in '목숨'),'cmap')
f=ImageFont.truetype(str(font_path),24,layout_engine=ImageFont.Layout.BASIC);box=f.getbbox('목숨');fill=Image.new('L',(box[2]-box[0]+16,box[3]-box[1]+16));ImageDraw.Draw(fill).text((8-box[0],8-box[1]),'목숨',font=f,fill=255)
def shift(im,xy):
 out=Image.new('L',im.size);out.paste(im,xy);return out
outline=fill.filter(ImageFilter.MaxFilter(3));shadow=shift(outline,(1,1));crop=ImageChops.lighter(outline,shadow).getbbox();fill,outline,shadow=[x.crop(crop) for x in (fill,outline,shadow)];im=Image.new('RGBA',fill.size)
def layer(rgb,alpha):
 lay=Image.new('RGBA',im.size,(*rgb,0));lay.putalpha(alpha);im.alpha_composite(lay)
layer((0,0,0),shadow.point(lambda v:v*180//255));layer((16,12,16),outline);lay=Image.new('RGBA',im.size);draw=ImageDraw.Draw(lay);bb=fill.getbbox();pal=[(255,255,255),(255,255,239),(255,255,198),(255,255,222)]
for y in range(im.height):
 q=max(0,min(1,(y-bb[1])/max(1,bb[3]-bb[1]-1)))*3;i=min(2,int(q));u=q-i;draw.line((0,y,im.width,y),fill=tuple(round(pal[i][k]*(1-u)+pal[i+1][k]*u) for k in range(3))+(255,))
lay.putalpha(fill);im.alpha_composite(lay);layer(pal[0],ImageChops.subtract(fill,shift(fill,(0,1))).point(lambda v:v*125//255));render=Image.new('RGBA',(128,32));render.paste(im,((24+112-im.width)//2,(32-im.height)//2));ck(render.tobytes()==art.tobytes(),'independent font artwork exact')
# Strict independent write validator, tested without producer functions.
def validate(candidate,archive,wr):
 ck(len(candidate)==len(t) and len(archive)==len(g),'length');ck(natives(candidate)==ns,'structure');ck(jam_member(archive)==jam_member(g),'JAM metadata');ck(candidate[:a+92]==t[:a+92] and candidate[z:]==t[z:],'nonpayload');ck(archive[:ma]==g[:ma] and archive[mz:]==g[mz:] and archive[ma:mz]==candidate,'JAM outside dictionary')
 restore=bytearray(candidate);seen=set()
 for w in wr:
  idx=w['block'];off=w['txd_offset'];ck(0<=idx<256 and 6<=idx%32<28 and off==a+92+16*idx and w['jam_offset']==ma+off and w['size']==16,'write target');ck(off not in seen,'overlap');seen.add(off);before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);ck(len(before)==len(after)==16 and before==t[off:off+16] and after==candidate[off:off+16] and before!=after,'write bytes');restore[off:off+16]=before
 ck(bytes(restore)==t,'inverse');ck(g[:ma]+bytes(restore)+g[mz:]==g,'JAM inverse');ck(np.array_equal(bc3(candidate[a+92:z])[~mask],old[~mask]),'protected pixels');return len(seen)
ck(validate(nt,ng,plan['writes'])==170,'170 blocks');ck(sum(x!=y for x,y in zip(t,nt))==2227,'2227 bytes');siblings={n:H(nt[s:e]) for n,(s,e) in ns.items() if n!='hud_lives'};ck(len(siblings)==72 and all(nt[s:e]==t[s:e] for n,(s,e) in ns.items() if n!='hud_lives'),'72 unchanged')
neg=[]
def reject(name,fun):
 try:fun()
 except (ValueError,AssertionError,IndexError,struct.error):neg.append(name)
 else:raise ValueError('negative accepted '+name)
def mut(k):
 q=bytearray(nt);q[k]^=1;q=bytes(q);return q,g[:ma]+q+g[mz:]
for n,(s,e) in ns.items():reject('header_or_sibling_'+n,lambda s=s,n=n:validate(*mut(s+72 if n=='hud_lives' else s+92),plan['writes']))
reject('protected_block',lambda:validate(*mut(a+92),plan['writes']));reject('missing_write',lambda:validate(nt,ng,plan['writes'][1:]));reject('duplicate_write',lambda:validate(nt,ng,plan['writes']+[plan['writes'][0]]));reject('noop_as_candidate',lambda:validate(t,g,plan['writes']));reject('JAM_tail',lambda:validate(nt,ng[:-1]+bytes([ng[-1]^1]),plan['writes']))
for field,value in [('block',-1),('txd_offset',a),('jam_offset',0),('size',15),('before_hex','00'*16),('after_hex','00'*16)]:
 q=copy.deepcopy(plan['writes']);q[0][field]=value;reject('plan_'+field,lambda q=q:validate(nt,ng,q))
# Fresh source/current named extents and code slices.
paths=[next((R/'original').glob('*.iso')),R/j(R/'work/outcome_hud_native_plan_001/plan.json')['current_ISO']['path'],R/'build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'];extents=[];xbes=[]
for k,path in enumerate(paths):
 tree=fs(path);group=asset(path,tree['global_en.group']);xbe=asset(path,tree['default.xbe']);xbes.append(xbe);expected=(R/'extracted/disc/global_en.group').read_bytes() if k==0 else g
 if k<2:ck(group==expected,'actual named group')
 for n in ['global_de.group','global_fr.group']:ck(asset(path,tree[n])==(R/'extracted/disc'/n).read_bytes(),'locale untouched')
 extents.append({'path':str(path.relative_to(R)),'group':tree['global_en.group'],'group_sha256':H(group),'xbe_sha256':H(xbe),'files':len(tree)})
 if k==0:
  s,e=jam_member(group)['global_en.txd'];ot=group[s:e];oa,oz=natives(ot)['hud_lives'];ck(ot[oa:oz]==t[a:z],'source native baseline identity');ck(group[:s]+ot+group[e:]==group,'source retained noop')
q=j(R/'work/life_hud_native_plan_001/plan.json')
for pin in q['code_pins']:
 s=pin['source_file_offset'];e=s+pin['size'];ck(xbes[0][s:e].hex()==pin['source_raw_hex'],'source code pin');ck(H(xbes[1][s:e])==pin['current009_sha256'],'009 code pin');ck(xbes[2][s:e]==xbes[1][s:e],'010 code unchanged at pins')
ck(all(b'%dl\0' in x for x in xbes),'original numeric-first format')
# Compose actual independently decoded label with pinned source digits.
tokens={};pins=j(R/'work/life_hud_font_001/composition.json')['source_pins'];ctx=j(R/'work/hud_graphics_consumer_context_001/context.json');tab={v['token']:v for v in ctx['alphabet47']};ck(tab['l']['width_units']==4 and all(tab[c]['width_units']==1 for c in '0123456789-'),'descriptor widths')
for c in '0123456789-':
 name='053_110_minus.png' if c=='-' else f'053_{136+int(c):03d}_{c}.png';p=R/'work/graphics_text_population_002/decoded'/name;ck(H(p.read_bytes())==pins[str(p.relative_to(R))],'digit pin');tokens[c]=Image.open(p).convert('RGBA')
tokens['l']=Image.fromarray(new);cases=[];sheet=Image.new('RGB',(1400,27*57+35),(42,42,42));dr=ImageDraw.Draw(sheet)
for unit in (24,32,16):
 for value in (2,9,10,99,100,-1,-10,9999999,-999999):
  text=str(value)+'l';ck(len(text)<=8,'finite specimen only');layers=[];x=8
  for c in text:
   glyph=tokens[c].resize((unit*(4 if c=='l' else 1),unit),Image.Resampling.BILINEAR);ly=Image.new('RGBA',(440,40));ly.paste(glyph,(round(x),2));layers.append(ly);x+=glyph.width*.8
  label=np.array(layers[-1])[:,:,3];collisions={str(th):sum(int(np.sum((label>=th)&(np.array(ly)[:,:,3]>=th))) for ly in layers[:-1]) for th in (1,32)};ck(not any(collisions.values()),'label digit collision');composite=Image.new('RGBA',(440,40))
  for ly in layers[::-1]:composite.alpha_composite(ly)
  row=len(cases);y=30+row*57;dr.text((4,y),f'{value}l / {unit}px',fill='white')
  for col,alpha in enumerate((1,.5,.25)):
   fg=composite.copy();fg.putalpha(fg.getchannel('A').point(lambda v:round(v*alpha)));bg=Image.new('RGBA',fg.size,(24 if col!=1 else 112,)*3+(255,));bg.alpha_composite(fg);sheet.paste(bg.convert('RGB'),(90+col*435,y+12))
  cases.append({'value':value,'unit':unit,'label_collision':collisions,'tokens':text})
sheet.save(O/'lives_independent_compositions.png');vis=Image.new('RGB',(768,288))
for row,bg in enumerate((24,112,235)):
 for col,pix in enumerate((old,prepared,new)):
  im=Image.fromarray(pix).resize((256,64),Image.Resampling.NEAREST);tile=Image.new('RGBA',im.size,(bg,bg,bg,255));tile.alpha_composite(im);vis.paste(tile.convert('RGB'),(256*col,96*row+24))
vis.save(O/'lives_independent_source_art_bc3.png');Image.fromarray(new).save(O/'lives_independent_native.png')
for p,h in frozen.items():ck(H(Path(p).read_bytes())==h,'frozen input drift '+p)
report={'status':'PASS_FILE_ONLY_DEVELOPMENT','native_sha256':H(nt[a:z]),'txd_sha256':H(nt),'jam_sha256':H(ng),'changed_blocks':170,'changed_bytes':2227,'siblings':siblings,'independent_font_rerender_exact':True,'independent_decoder_pillow_agreement_max':int(abs(new.astype(int)-np.array(Image.frombytes('RGBA',(128,32),nt[a+92:z],'bcn',(3,'DXT5'))).astype(int)).max()),'alpha_exact':True,'full_inverse':True,'negatives':neg,'code_slices':len(q['code_pins']),'extents':extents,'compositions':cases,'frozen_inputs_rechecked':len(frozen),'limits':['No ISO writes or runtime/human approval.','Original int32 domain and eight-sprite overflow remain unresolved.','Numeric-first %dl only; no template/code/token changes.','Static integer-rounded diagnostic compositions do not prove GPU/gameplay readability.','Current010 named group differs from009; its hud_lives applicability checked separately below.']}
# Current010 can carry unrelated adopted HUD changes; verify target source native only.
curgroup=asset(paths[2],fs(paths[2])['global_en.group']);s,e=jam_member(curgroup)['global_en.txd'];ct=curgroup[s:e];ca,cz=natives(ct)['hud_lives'];ck(ct[ca:cz]==t[a:z],'current010 target native applicability');report['current010_target_native_identical']=True
save('lives_review.json',report);print(json.dumps({'status':report['status'],'negatives':len(neg),'code_slices':len(q['code_pins']),'frozen':len(frozen)}))
