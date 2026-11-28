import sys,struct,json,hashlib,copy,ast
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent; R=O.parents[1]; P=R/'work/movie_grade_native_001'; F=R/'work/movie_grade_font_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p):return json.loads(p.read_text('utf8'))
def save(n,v):
 with (O/n).open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
def check(v,m):
 if not v:raise AssertionError(m)
spec=js(R/'work/movie_grade_native_plan_001/source_and_noop.json'); sel=js(P/'selection.json'); plan=js(P/'candidate_001/write_plan.json'); fv=js(F/'verification.json')
files=set(p for folder in [P,F,R/'work/movie_grade_native_plan_001'] for p in folder.rglob('*') if p.is_file())
files.update(R/spec['current_baseline'][k] for k in ['txd','jam']);files.update(R/s['source_png'] for s in spec['english']);files.add(Path(fv['fonts']['Galmuri']['path']))
files.update(R/p for p in plan['code_sha256']);before={str(p):H(p.read_bytes()) for p in sorted(files)};check(before==js(O/'frozen_before.json'),'inputs unchanged since first pass')
for p,h in js(P/'final_hashes.json').items():check(H((P/p).read_bytes())==h,'Final manifest '+p)
for p,h in sel['pins'].items():check(H((R/p).read_bytes())==h,'Selection pin '+p)
for p,h in fv['input_sha256'].items():check(H((R/p).read_bytes())==h,'Font input '+p)
for p,h in fv['output_sha256'].items():check(H((F/p).read_bytes())==h,'Font output '+p)
for p,h in plan['code_sha256'].items():check(H((R/p).read_bytes())==h,'Code pin '+p)
b=(R/spec['current_baseline']['txd']).read_bytes(); bj=(R/spec['current_baseline']['jam']).read_bytes(); c=(P/'candidate_001/global_en.txd').read_bytes(); cj=(P/'candidate_001/global_en.group').read_bytes()
check(H(b)=='5a3a007d669833c0d3f7ae1dddb4fc6e546b48a24fe003703ec3a69a0c8723d6','baseline TXD');check(H(bj)=='cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8','baseline JAM')
check(H(c)=='529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806','candidate TXD');check(H(cj)=='73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084','candidate JAM')
check((P/'noop_001/global_en.txd').read_bytes()==b and (P/'noop_001/global_en.group').read_bytes()==bj,'no-op');check(not js(P/'noop_001/write_plan.json')['writes'],'no-op writes')
def chunks(data,start,end):
 out=[]
 while start<end:
  check(start+12<=end,'short header');typ,size,ver=struct.unpack_from('<III',data,start);stop=start+12+size;check(stop<=end,'chunk overflow');out.append((typ,start,start+12,stop,ver));start=stop
 check(start==end,'chunk tail');return out
def parse(data):
 root=chunks(data,0,len(data));check(len(root)==1 and root[0][0]==22,'root');children=chunks(data,root[0][2],root[0][3]);check(children[0][0]==1,'dictionary');count=struct.unpack_from('<H',data,children[0][2])[0]; natives={}
 for typ,whole,s,e,ver in children[1:]:
  if typ!=21:continue
  sub=chunks(data,s,e);check(sub[0][0]==1,'native structure');a,z=sub[0][2:4];name=data[a+8:a+40].split(b'\0')[0].decode('ascii');check(name not in natives,'duplicate');natives[name]=(a,z,whole,e)
 check(count==len(natives)==73,'native count');return natives
ns=parse(b);check(parse(c)==ns,'native layout')
def jam(data):
 check(data[:4]==b'JAM1','JAM signature');start,length=struct.unpack_from('<II',data,4);count=struct.unpack_from('<I',data,544)[0];check(start+length==len(data) and start%2048==0,'JAM bounds');end=556+count*28;check(end<=start,'table');rows={}
 for i in range(count):
  pos=556+i*28;v=struct.unpack_from('<7I',data,pos);namepos=pos+v[1];check(end<=namepos<start,'name offset');stop=data.find(b'\0',namepos,start);check(stop>=namepos,'name end');name=data[namepos:stop].decode('ascii');a=v[2]*2048;z=a+v[3];check(start<=a<=z<=len(data) and name not in rows,'member');rows[name]=(a,z,data[pos:pos+28])
 ranges=sorted((a,z) for a,z,_ in rows.values());check(all(ranges[i][1]<=ranges[i+1][0] for i in range(len(ranges)-1)),'overlap');check(count==58,'members');return rows
members=jam(bj);check(jam(cj)==members,'member metadata');ja,jz,_=members['global_en.txd'];check(bj[ja:jz]==b and cj[ja:jz]==c,'embedded TXD')
assets={}
for s in spec['english']:
 name=s['name'];a,z,_,_=ns[name];native=b[a:z];w,h=struct.unpack_from('<HH',native,80);check(struct.unpack_from('<IHHHHBBBBI',native,72)==(1280,1,0,w,h,32,1,4,15,w*h),'format');check(len(native)==92+w*h and struct.unpack_from('<I',native)[0]==5,'native size');check(H(native)==s['native_sha256'] and H(native[92:])==s['payload_sha256'],'original identity')
 rect=s['proposed_edit']['rectangle_half_open'];l,t,r,d=rect;check(all(x%4==0 for x in rect) and 0<=l<r<=w and 0<=t<d<=h,'mask rectangle');edit=[yy*(w//4)+xx for yy in range(t//4,d//4) for xx in range(l//4,r//4)];protect=sorted(set(range(w*h//16))-set(edit));check(edit==s['proposed_edit']['editable_native_block_indices'] and protect==s['proposed_edit']['protected_native_block_indices'],'mask block partition');assets[name]=(a,z,w,h,rect,set(edit),protect)
def validate(base,out,jout,writes):
 check(H(base)==H(b),'stale baseline');check(len(out)==len(base) and len(jout)==len(bj),'length');planned=bytearray(base);seen=set()
 for wr in writes:
  check(wr['writer'] in assets,'writer');a,z,w,h,rect,edit,protect=assets[wr['writer']];k=wr['block'];off=a+92+k*16;check(k in edit and off==wr['txd_offset'] and ja+off==wr['jam_offset'] and wr['size']==16,'write boundary');check(off not in seen,'overlap');seen.add(off);old=bytes.fromhex(wr['before_hex']);new=bytes.fromhex(wr['after_hex']);check(len(old)==len(new)==16 and old!=new and old==base[off:off+16],'expected bytes');check(H(old)==wr['before_sha256'] and H(new)==wr['after_sha256'],'write hashes');planned[off:off+16]=new
 check(bytes(planned)==out,'complete TXD differences/complement');check(jout[:ja]==bj[:ja] and jout[jz:]==bj[jz:] and jout[ja:jz]==out,'JAM complement')
validate(b,c,cj,plan['writes']);check(len(plan['writes'])==3070,'block count');check(sum(x!=y for x,y in zip(b,c))==42553,'byte count')
inv=bytearray(c)
for wr in plan['writes']:inv[wr['txd_offset']:wr['txd_offset']+16]=bytes.fromhex(wr['before_hex'])
check(bytes(inv)==b and cj[:ja]+bytes(inv)+cj[jz:]==bj,'inverse')
other={n:H(b[a:z]) for n,(a,z,_,_) in ns.items() if n not in assets};check(len(other)==68,'siblings count');check(all(b[a:z]==c[a:z] for n,(a,z,_,_) in ns.items() if n not in assets),'siblings exact')
def decode(payload,w,h):
 check(len(payload)==w*h,'BC3 length');out=np.zeros((h,w,4),np.uint8)
 for i in range(len(payload)//16):
  block=payload[i*16:(i+1)*16];a0,a1=block[:2];at=[a0,a1]
  at+=([( (7-k)*a0+k*a1)//7 for k in range(1,7)] if a0>a1 else [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255]);ai=int.from_bytes(block[2:8],'little');v0,v1,ci=struct.unpack_from('<HHI',block,8)
  def rgb(v):return np.array([((v>>11)<<3)|((v>>11)>>2),(((v>>5)&63)<<2)|(((v>>5)&63)>>4),((v&31)<<3)|((v&31)>>2)],dtype=int)
  # BC3 always four colors even c0<=c1; bit replication is the frozen source convention.
  q0,q1=rgb(v0),rgb(v1);ct=[q0,q1,(2*q0+q1)//3,(q0+2*q1)//3];x=i%(w//4)*4;y=i//(w//4)*4
  for k in range(16):out[y+k//4,x+k%4]=[*ct[(ci>>(2*k))&3],at[(ai>>(3*k))&7]]
 return out
fixed=['\ucd08\ub300\ubc15','\ub73b\ubc16\uc758 \ud765\ud589\uc791','\ubcf8\uc804','\ub9dd\uc791','\ube44\ub514\uc624 \uc9c1\ud589'];check([sel['assets'][n]['literal'] for n in spec['scope']]==fixed,'literal')
font=Path(fv['fonts']['Galmuri']['path']);check(H(font.read_bytes())=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af','font');cm=TTFont(font).getBestCmap()
for ch in set(''.join(fixed)):check(cm.get(ord(ch))==fv['fonts']['Galmuri']['cmap'][ch],'cmap')
check(H((F/'render.py').read_bytes())==fv['recipe_sha256'],'recipe');tree=ast.parse((F/'render.py').read_text('utf8'));funs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['shift','render']];scope=dict(Image=Image,ImageDraw=ImageDraw,ImageFont=ImageFont,ImageFilter=ImageFilter,ImageChops=ImageChops,fonts={'Galmuri':{'path':str(font)}});exec(compile(ast.Module(body=funs,type_ignores=[]),'fixed_recipe_functions_only','exec'),scope)
metrics={};images={}
for idx,(name,(a,z,w,h,rect,edit,protect)) in enumerate(assets.items()):
 old=decode(b[a+92:z],w,h);new=decode(c[a+92:z],w,h);source=Image.open(R/spec['english'][idx]['source_png']).convert('RGBA');art=Image.open(R/sel['assets'][name]['path']).convert('RGBA');sp=spec['english'][idx];check(H((R/sp['source_png']).read_bytes())==sp['source_png_sha256'],'source png')
 # RGB565 implementations vary by one in expansion; compare exact source hash below after matching bit replication if necessary.
 check(np.array_equal(old,np.array(source)),'independent source RGBA');check(H(old.tobytes())==sp['rgba_sha256_reference_decoder'],'source decoded hash');check(H(b[a+92:z])==sp['payload_sha256'],'source payload')
 l,t,r,d=rect;outside=np.ones((h,w),bool);outside[t:d,l:r]=False;clean=old.copy();clean[t:d,l:r]=0;check(H(clean.tobytes())==sp['proposed_edit']['clean_reference_rgba_sha256'],'clean');prepared=clean.copy();prepared[t:d,l:r]=np.array(art)[t:d,l:r];check(H(prepared.tobytes())==sel['assets'][name]['composite_rgba_sha256'],'prepared');check(np.array_equal(old[outside],new[outside]),'protected RGBA');check(not np.any(np.array(art)[:,:,3][outside]),'art spill');check(np.array_equal(new[:,:,3],prepared[:,:,3]),'alpha exact');check(c[a:a+92]==b[a:a+92],'header exact');check(all(c[a+92+k*16:a+108+k*16]==b[a+92+k*16:a+108+k*16] for k in protect),'protected blocks')
 rr,mask,meta=scope['render'](fixed[idx],'Galmuri',(w,h),rect,'gold' if idx<2 else 'green' if idx==2 else 'red');check(rr.tobytes()==art.tobytes(),'recipe reproduction');check(H(fixed[idx].encode())==fv['literal_utf8_sha256'][fixed[idx]],'literal hash')
 # Independently reconstruct the unstyled fill at selected point size, and compare its bounding crop to the fixed recipe mask.
 ff=ImageFont.truetype(str(font),meta['font_px'],layout_engine=ImageFont.Layout.BASIC);bb=ff.getbbox(fixed[idx]);plain=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(plain).text((4-bb[0],4-bb[1]),fixed[idx],font=ff,fill=255);check(plain.crop(plain.getbbox()).tobytes()==mask.crop(mask.getbbox()).tobytes(),'independent glyph raster')
 pil=np.array(Image.frombytes('RGBA',(w,h),c[a+92:z],'bcn',(3,'DXT5')));check(np.abs(new.astype(int)-pil.astype(int)).max()<=1,'Pillow decode');vis=prepared[:,:,3]>0;delta=np.abs(new[:,:,:3].astype(float)-prepared[:,:,:3]);bbox=Image.fromarray(new).getchannel('A').getbbox();metrics[name]={'protected_blocks':len(protect),'alpha_max_error':0,'visible_rgb_mean':float(delta[vis].mean()),'visible_rgb_max':float(delta[vis].max()),'bbox':bbox,'margins_LTRB':[bbox[0]-l,bbox[1]-t,r-bbox[2],d-bbox[3]],'independent_glyph_fill_exact':True,'recipe_exact':True,'pillow_max_error':int(np.abs(new.astype(int)-pil.astype(int)).max())}
 with (O/(name+'_decoded.png')).open('xb') as f:Image.fromarray(new).save(f,format='PNG')
 images[name]=(source,Image.fromarray(prepared),Image.fromarray(new))
negative=[]
def reject(label,fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,struct.error):negative.append(label);return
 raise AssertionError('Negative accepted: '+label)
def flip(data,i):v=bytearray(data);v[i]^=1;return bytes(v)
reject('stale source',lambda:validate(flip(b,0),c,cj,plan['writes']))
for label,key,val in [('invalid block','block',-1),('stale expected','before_hex','00'*16),('out of mask offset','txd_offset',0)]:
 pp=copy.deepcopy(plan['writes']);pp[0][key]=val;reject(label,lambda pp=pp:validate(b,c,cj,pp))
reject('overlapping writers',lambda:validate(b,c,cj,plan['writes']+[plan['writes'][0]]))
for n,(a,z,w,h,rect,edit,protect) in assets.items():
 off=a+92+protect[0]*16 if protect else a+80;reject(n+' protected payload or header',lambda off=off:validate(b,flip(c,off),cj,plan['writes']))
othername=next(n for n in ns if n not in assets);reject('sibling mutation',lambda:validate(b,flip(c,ns[othername][0]+8),cj,plan['writes']));reject('JAM metadata',lambda:validate(b,c,flip(cj,556),plan['writes']));reject('truncated TXD',lambda:validate(b,c[:-1],cj,plan['writes']))
reject('wrong phrase',lambda:check(sel['assets']['hud_turkey']['literal']==fixed[0],'literal mismatch'));reject('wrong art',lambda:check(images['hud_turkey'][1].tobytes()==images['hud_breakeven'][1].tobytes(),'wrong art'))
for mode,scale in [('consumer',1),('consumer75',.75)]:
 sheet=Image.new('RGB',(900,910),(40,40,40));dr=ImageDraw.Draw(sheet);dr.text((10,8),'Independent decode: SOURCE / SELECTED / ACTUAL BC3 | '+mode+' | NOT GAMEPLAY',fill='white')
 for row,(name,ims) in enumerate(images.items()):
  for col,im in enumerate(ims):
   sz=tuple(round(v*(.5 if row<2 else 1)*scale) for v in im.size);im=im.resize(sz,Image.Resampling.BILINEAR);x=col*300+(300-sz[0])//2;y=40+row*174;dr.text((col*300+8,y),name.replace('hud_',''),fill='white')
   for j,bg in enumerate([24,112,235]):
    bgim=Image.new('RGBA',sz,(bg,bg,bg,255));bgim.alpha_composite(im);sheet.paste(bgim.convert('RGB'),(x,y+24+j*(sz[1]+8)))
 with (O/('comparison_'+mode+'.png')).open('xb') as f:sheet.save(f,format='PNG')
after={p:H(Path(p).read_bytes()) for p in before};check(before==after,'frozen inputs changed');save('frozen_after.json',after)
result={'status':'PASS static; visual review pending','candidate_txd_sha256':H(c),'candidate_jam_sha256':H(cj),'changed_blocks':3070,'changed_bytes':42553,'natives':73,'unchanged_siblings':other,'jam_members':58,'full_inverse_exact':True,'noop_exact':True,'frozen_files':len(before),'negative_controls':negative,'metrics':metrics,'runtime':'NOT RUN','human_approval':False,'independence':'Own container parsers, plan/diff verifier and BC3 decoder; fixed recipe functions extracted via AST only, no producer main imported; independent glyph fill reconstruction.'};save('verification.json',result);print(json.dumps({'status':'PASS','metrics':metrics,'negative_controls':len(negative),'frozen_files':len(before)}))
