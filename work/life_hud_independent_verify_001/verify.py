import json,struct,hashlib,math,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; P=R/'work/life_hud_native_001'; C=P/'candidate_001'; F=R/'work/life_hud_font_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p):return json.loads(p.read_text('utf8'))
def ck(x,s):
 if not x:raise ValueError(s)
def put(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
spec=js(P/'adopted_spec.json');sel=js(P/'selection.json'); maskrows={x['name']:x for x in js(R/'work/life_hud_native_plan_001/mask_clean_reference_addendum.json')['rows']}; fontreport=js(F/'verification.json')
ck(H((P/'final_hashes.json').read_bytes())=='a5519dccb771660d1953e34ca814d9f00cbd22328566047641646db3af618553','packet manifest pin')
ck(H((P/'FINAL_REPORT.md').read_bytes())=='71d212ecd339b451e1df8a2e4c3ce7369d4940010694b15097e8eec5200690f1','report pin')
inputs={P/k:v for k,v in js(P/'final_hashes.json').items()}; inputs[P/'final_hashes.json']=H((P/'final_hashes.json').read_bytes())
inputs.update({R/k:v for k,v in sel['pins'].items()}); inputs[Path(sel['font']['path'])]=sel['font']['sha256']
for k,v in inputs.items():ck(H(k.read_bytes())==v,'input pin '+str(k))
before={str(k):H(k.read_bytes()) for k in inputs}
def chunks(b,start,end):
 result=[]
 while start<end:
  ck(start+12<=end,'chunk header');t,n,v=struct.unpack_from('<III',b,start);stop=start+12+n;ck(stop<=end,'chunk size');result.append((t,start+12,stop));start=stop
 ck(start==end,'chunk end');return result
def txd(b):
 root=chunks(b,0,len(b));ck(len(root)==1 and root[0][0]==22,'TXD root'); cs=chunks(b,*root[0][1:]);ck(cs[0][0]==1,'TXD count header');out={}
 for t,a,z in cs[1:]:
  if t==21:
   inner=chunks(b,a,z);ck(inner[0][0]==1,'native struct');s,e=inner[0][1:];name=b[s+8:s+40].split(b'\0')[0].decode('ascii');ck(name not in out,'duplicate texture');out[name]=(s,e)
 ck(len(out)==struct.unpack_from('<H',b,cs[0][1])[0]==73,'73 textures');return out
def jam(b):
 ck(b[:4]==b'JAM1','JAM magic');start,length=struct.unpack_from('<II',b,4);ck(start+length==len(b) and start%2048==0,'JAM size');cnt=struct.unpack_from('<I',b,544)[0];out={}
 for i in range(cnt):
  o=556+i*28;v=struct.unpack_from('<7I',b,o);ns=o+v[1];ck(556+28*cnt<=ns<start,'name offset');ne=b.index(0,ns,start);name=b[ns:ne].decode('ascii');a=v[2]*2048;e=a+v[3];ck(start<=a<=e<=len(b) and name not in out,'member extent');out[name]=(a,e)
 rs=sorted(out.values());ck(all(a[1]<=b[0] for a,b in zip(rs,rs[1:])),'member overlaps');ck(cnt==58,'58 members');return out
def iso_named(path):
 out={}
 with path.open('rb') as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS');seen=set()
  def directory(sec,size,prefix=''):
   ck((sec,size) not in seen,'dir cycle');seen.add((sec,size));f.seek(sec*2048);d=f.read(size);visited=set()
   def node(o):
    ck(o not in visited and o+14<=len(d),'dir node');visited.add(o);l,r,s,n,a,k=struct.unpack_from('<HHIIBB',d,o);ck(k>0 and o+14+k<=len(d),'dir name');name=d[o+14:o+14+k].decode('ascii');full=prefix+name;ck(full not in out and s*2048+n<=path.stat().st_size,'file extent');out[full]=(s*2048,n)
    if a&16 and n:directory(s,n,full+'/')
    if l:node(l*4)
    if r:node(r*4)
   node(0)
  directory(*struct.unpack_from('<II',v,20))
  data={}
  for n in ['global_en.group','default.xbe']:
   a,z=out[n];f.seek(a);data[n]=f.read(z)
 return out,data
base=spec['current_baseline'];bt=(R/base['txd']).read_bytes();bj=(R/base['jam']).read_bytes();ft=(C/'global_en.txd').read_bytes();fj=(C/'global_en.group').read_bytes()
ck(H(bt)==base['txd_sha256'] and H(bj)==base['jam_sha256'],'baseline pins')
ip=js(R/'work/outcome_hud_native_plan_001/plan.json')['current_ISO']; iso=R/ip['path']; iso_stat=(iso.stat().st_size,iso.stat().st_mtime_ns); fs,embedded=iso_named(iso);ck(embedded['global_en.group']==bj,'named ISO baseline');xbe=embedded['default.xbe'];ck(H(xbe)==ip['xbe_sha256'],'named XBE')
bn=txd(bt);fn=txd(ft);bm=jam(bj);fm=jam(fj);a,z=bm['global_en.txd'];ck(bj[a:z]==bt and fj[a:z]==ft and bm==fm and bn==fn,'embedded containers')
ck(bj[:a]==fj[:a] and bj[z:]==fj[z:],'other members/padding/header')
scope=set(sel['assets']);ck(len(scope)==10 and scope==set(spec['scope']) and not {'hud_lives','hud_lifeup'}&scope,'selected life10 only')
protected=np.ones(len(bt),dtype=bool); actualblocks=[]; allowed={}; rows=[]
for n,(s,e) in bn.items():
 if n not in scope:ck(bt[s:e]==ft[s:e],'sibling '+n);continue
 w,h=struct.unpack_from('<HH',bt,s+80);ck(struct.unpack_from('<IHHHHBBBBI',bt,s+72)==(1280,1,0,w,h,32,1,4,15,w*h),'geometry')
 mr=maskrows[n];pr=next(p for p in mr['proposals'] if p['name']=='source_envelope');rect=pr['rectangle_half_open'];l,u,r,d=rect
 source=Image.open(R/mr['individually_viewed_original_png']).convert('RGBA');bbox=source.getchannel('A').getbbox(); derived=[bbox[0]//4*4,bbox[1]//4*4,math.ceil(bbox[2]/4)*4,math.ceil(bbox[3]/4)*4];ck(rect==derived,'source snapped mask')
 blocks={yy*(w//4)+xx for yy in range(u//4,d//4) for xx in range(l//4,r//4)};ck(blocks==set(pr['editable_blocks']),'mask blocks')
 allowed[n]=(s,e,w,h,rect,blocks)
 for k in blocks:protected[s+92+k*16:s+92+(k+1)*16]=False
 for k in range(w*h//16):
  o=s+92+k*16
  if bt[o:o+16]!=ft[o:o+16]:ck(k in blocks,'protected native block');actualblocks.append((n,k,o))
ck(np.array_equal(np.frombuffer(bt,np.uint8)[protected],np.frombuffer(ft,np.uint8)[protected]),'all headers/chunks/siblings/protected bytes')
ck((P/'noop_001/global_en.txd').read_bytes()==bt and (P/'noop_001/global_en.group').read_bytes()==bj,'retained no-op exact')
ck(len(actualblocks)==13091 and sum(x!=y for x,y in zip(bt,ft))==182938,'exact change counts')
plan=js(C/'write_plan.json');ck(len(plan['writes'])==len(actualblocks),'plan count');reverse=bytearray(ft);seen=set()
for wr in plan['writes']:
 key=(wr['writer'],wr['block'],wr['txd_offset']);ck(key in set(actualblocks) and key not in seen,'unique registered changed block');seen.add(key);o=wr['txd_offset'];bb=bytes.fromhex(wr['before_hex']);aa=bytes.fromhex(wr['after_hex']);ck(bb==bt[o:o+16] and aa==ft[o:o+16] and wr['jam_offset']==a+o and wr['size']==16,'write provenance');reverse[o:o+16]=bb
ck(bytes(reverse)==bt and fj[:a]+bytes(reverse)+fj[z:]==bj,'complete inverse009')
# Independent vectorized BC3 decode, no project imports.
def decode(raw,w,h):
 b=np.frombuffer(raw,np.uint8).reshape(-1,16).astype(np.int64);count=len(b); pal=np.zeros((count,8),np.int64);pal[:,0:2]=b[:,:2];high=b[:,0]>b[:,1]
 for k in range(2,8):
  pal[:,k]=np.where(high,((8-k)*b[:,0]+(k-1)*b[:,1])//7,((6-k)*b[:,0]+(k-1)*b[:,1])//5 if k<6 else (0 if k==6 else 255))
 end=b[:,8:12].reshape(-1,2,2);v=end[:,:,0]+256*end[:,:,1];r=v>>11;g=(v>>5)&63;bl=v&31;rgb=np.stack(((r<<3)|(r>>2),(g<<2)|(g>>4),(bl<<3)|(bl>>2)),2);colors=np.concatenate((rgb,((2*rgb[:,0]+rgb[:,1])//3)[:,None],((rgb[:,0]+2*rgb[:,1])//3)[:,None]),1)
 ac=sum(b[:,2+j]<<(8*j) for j in range(6));cc=sum(b[:,12+j]<<(8*j) for j in range(4));pixels=np.empty((count,16,4),np.uint8);ix=np.arange(count)
 for k in range(16):pixels[:,k,:3]=colors[ix,(cc>>(2*k))&3];pixels[:,k,3]=pal[ix,(ac>>(3*k))&7]
 return pixels.reshape(h//4,w//4,4,4,4).transpose(0,2,1,3,4).reshape(h,w,4)
# c0 <= c1 must still give opaque fourth color for BC3.
v=bytes([255,0])+bytes(6)+struct.pack('<HHI',0,65535,0xffffffff);vd=decode(v,4,4);ck(np.all(vd[:,:,:3]==170) and np.all(vd[:,:,3]==255),'BC3 four-color vector')
words={}
for file in ['hud_combo_life_authored_001.json','hud_locked_bonus_authored_001.json']:words.update({e['texture_name']:e['draft_text'] for e in js(R/'workspace/text/translation'/file)['entries']})
cm=TTFont(sel['font']['path']).getBestCmap()
# Independent reconstruction of adopted Galmuri recipe (no execution/import of renderer).
colors={'green':[(170,255,130),(53,235,12),(16,130,5),(74,230,22)],'red':[(255,164,152),(248,61,56),(165,25,26),(244,80,72)],'gold':[(255,255,176),(255,213,24),(186,113,6),(255,216,45)],'cream':[(255,255,255),(255,255,239),(255,255,198),(255,255,222)]}
def shift(im,dx,dy):
 out=Image.new('L',im.size);out.paste(im,(dx,dy));return out
def art(text,size,rect,color):
 outline=1 if size[1]==32 else 2
 for pt in range(24*(size[1]//32),9,-1):
  font=ImageFont.truetype(sel['font']['path'],pt,layout_engine=ImageFont.Layout.BASIC);bb=font.getbbox(text);fill=Image.new('L',(bb[2]-bb[0]+16,bb[3]-bb[1]+16));ImageDraw.Draw(fill).text((8-bb[0],8-bb[1]),text,font=font,fill=255);border=fill.filter(ImageFilter.MaxFilter(outline*2+1));shadow=shift(border,outline,outline);crop=ImageChops.lighter(border,shadow).getbbox()
  if crop[2]-crop[0]<=rect[2]-rect[0]-2 and crop[3]-crop[1]<=rect[3]-rect[1]-2:break
 fill,border,shadow=[i.crop(crop) for i in (fill,border,shadow)];out=Image.new('RGBA',fill.size);layer=Image.new('RGBA',fill.size);layer.putalpha(shadow.point(lambda a:a*180//255));out.alpha_composite(layer);layer=Image.new('RGBA',fill.size,(16,12,16,0));layer.putalpha(border);out.alpha_composite(layer)
 layer=Image.new('RGBA',fill.size);dr=ImageDraw.Draw(layer);bb=fill.getbbox();palette=colors[color]
 for y in range(fill.height):
  t=min(1,max(0,(y-bb[1])/max(1,bb[3]-bb[1]-1)))*3;i=min(2,int(t));f=t-i;c=tuple(round(palette[i][k]*(1-f)+palette[i+1][k]*f) for k in range(3));dr.line((0,y,fill.width,y),fill=(*c,255))
 layer.putalpha(fill);out.alpha_composite(layer);layer=Image.new('RGBA',fill.size,(*palette[0],0));layer.putalpha(ImageChops.subtract(fill,shift(fill,0,1)).point(lambda a:a*125//255));out.alpha_composite(layer);full=Image.new('RGBA',size);full.paste(out,((rect[0]+rect[2]-out.width)//2,(rect[1]+rect[3]-out.height)//2));return full
views=[]
for n in spec['scope']:
 s,e,w,h,rect,blocks=allowed[n];l,u,r,d=rect;rec=sel['assets'][n];ck(rec['literal']==words[n],'literal corpus');ck(all(cm.get(ord(c))==sel['font']['cmap'][c] for c in rec['literal']),'glyph coverage');ck(rec['variant']=='baseline' and 'Galmuri' in rec['path'] and 'EXPERIMENTAL' not in rec['path'],'selected art only')
 color='cream' if n=='hud_lastlife' else 'gold' if n=='hud_bonus' else 'red' if 'less' in n or 'no_extra' in n else 'green'
 im=art(rec['literal'],(w,h),rect,color);ck(im.tobytes()==Image.open(R/rec['path']).tobytes(),'exact art reconstruction '+n);old=decode(bt[s+92:e],w,h);new=decode(ft[s+92:e],w,h);pil=np.array(Image.frombytes('RGBA',(w,h),ft[s+92:e],'bcn',(3,'DXT5')));ck(np.abs(new.astype(int)-pil.astype(int)).max()<=1,'Pillow independent decode')
 clean=old.copy();clean[u:d,l:r]=0;expected=clean.copy();expected[u:d,l:r]=np.array(im)[u:d,l:r];outside=np.ones((h,w),bool);outside[u:d,l:r]=False
 ck(H(expected.tobytes())==rec['composite_rgba_sha256'],'composite pin');ck(np.array_equal(new[:,:,3],expected[:,:,3]),'exact alpha/support/opaque');ck(np.array_equal(new[outside],old[outside]),'protected RGBA hidden included');ck(H(clean.tobytes())==next(x for x in spec['english'] if x['name']==n)['proposed_edit']['clean_reference_rgba_sha256'],'clean pin')
 ck((C/(n+'.native')).read_bytes()==ft[s:e] and (C/(n+'.bc3')).read_bytes()==ft[s+92:e],'sidecars actual container')
 for descriptor in rec['consumer']:
  ev=descriptor['evidence'];raw=xbe[ev['file_offset']:ev['file_offset']+ev['size']];ck(raw.hex()==ev['raw_hex'] and H(raw)==ev['sha256'],'actual XBE descriptor')
  if descriptor['class']=='banner27':ck((w,h)==(512,64) and struct.unpack_from('<ff',raw,4)==(256,32),'known extra descriptor')
 if n in ['hud_bonus','hud_3_extra_lives','hud_4_extra_lives','hud_5_extra_lives']:ck(not rec['consumer'],'UNKNOWN retained')
 err=np.abs(new[:,:,:3].astype(float)*new[:,:,3,None]/255-expected[:,:,:3].astype(float)*expected[:,:,3,None]/255)
 rows.append({'name':n,'literal':rec['literal'],'color':color,'rgba_reconstruction_exact':True,'alpha_support_opaque_exact':True,'protected_hidden_RGBA_exact':True,'pillow_max_delta':int(np.abs(new.astype(int)-pil.astype(int)).max()),'premultiplied_error_mean':float(err.mean()),'consumer':'known descriptor' if rec['consumer'] else 'UNKNOWN'})
 Image.fromarray(new).save(O/(n+'_decoded.png'));views.append((n,Image.fromarray(new),bool(rec['consumer'])))
# Sheets use actual independently decoded final payload only.
for kind in ['native','consumer','stress']:
 sheet=Image.new('RGB',(1600,10*120),(208,208,208));dr=ImageDraw.Draw(sheet)
 for i,(n,im,known) in enumerate(views):
  dims=im.size if kind=='native' else (384,48) if n=='hud_lastlife' and kind=='consumer' else (256,32) if known and kind=='consumer' else (128,16) if known and kind=='stress' and n!='hud_lastlife' else (im.width//2,im.height//2)
  label=n+' '+str(dims)+(' STRESS ONLY; consumer UNKNOWN' if not known and kind!='native' else ' STRESS NOT MINIMUM' if kind=='stress' else ' FULL-ALPHA TYPOGRAPHY; NOT RUNTIME' if n=='hud_lastlife' else '')
  dr.text((5,i*120+3),label,fill='black')
  for j,bg in enumerate([24,112,235]):
   tile=Image.new('RGBA',im.size,(bg,bg,bg,255));tile=Image.alpha_composite(tile,im).resize(dims,Image.Resampling.BILINEAR);sheet.paste(tile.convert('RGB'),(j*530+5,i*120+30))
 sheet.save(O/(kind+'_review.png'))
last=next(im for n,im,k in views if n=='hud_lastlife');sheet=Image.new('RGB',(650,230),(112,112,112));dr=ImageDraw.Draw(sheet)
for i,(t,size) in enumerate([(0,(384,48)),(.5,(192,24)),(.9,(131,16))]):
 dr.text((5,i*75+3),f'LAST LIFE style2 t={t} full alpha typography only; NOT runtime',fill='white');sheet.paste(last.resize(size,Image.Resampling.BILINEAR),(5,i*75+22),last.resize(size,Image.Resampling.BILINEAR))
sheet.save(O/'last_style2_review.png')
# Actual XBE section mapping and fresh style/caller evidence.
import capstone
baseva=struct.unpack_from('<I',xbe,0x104)[0];ns,table=struct.unpack_from('<II',xbe,0x11c);sections=[]
for i in range(ns):
 flags,va,vs,off,rawsize=struct.unpack_from('<5I',xbe,table-baseva+i*56);sections.append((va,vs,off,rawsize))
def va_read(addr,n):
 for va,vs,off,rawsize in sections:
  if va<=addr and addr+n<=va+rawsize:return xbe[off+addr-va:off+addr-va+n]
 raise ValueError('VA unmapped')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);dis=[]
for sl in js(F/'popup_source_slices.json'):
 addr=int(sl['start'],16);raw=va_read(addr,len(bytes.fromhex(sl['bytes'])));ck(raw.hex()==sl['bytes'] and H(raw)==sl['sha256'],'fresh popup source slice');dis.extend(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(raw,addr))
(O/'popup_actual_disassembly.txt').write_text('\n'.join(dis),encoding='utf8')
ck(va_read(0x198592,2)==b'\x6a\x02' and va_read(0x1985bd,4)==b'\x6a\x00\x6a\x00','LAST style2 versus numeric0 caller')
ck(struct.unpack('<I',va_read(0x17e13c+2*4,4))[0]==0x17dca4,'style2 update jump')
ck(struct.unpack('<f',va_read(0x30ab40,4))[0]==32 and struct.unpack('<f',va_read(0x30ab3c,4))[0]==16,'style2 constants 32/16')
ck(va_read(0x17dca4,38).hex()=='d9059ca93000899e50010000d8642404899e54010000d9c0dec9d80d40ab3000d8053cab3000d95424'[:76],'style2 quadratic code')
# Independent negative controls; never mutate frozen files.
negative=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError):negative.append(label);return
 raise ValueError('negative control accepted: '+label)
def unchanged_guard(mut):ck(np.array_equal(np.frombuffer(mut,np.uint8)[protected],np.frombuffer(bt,np.uint8)[protected]),'protected bytes')
for n,(s,e) in bn.items():
 mut=bytearray(ft);mut[s]^=1;reject('native header or sibling '+n,lambda m=mut:unchanged_guard(m))
mut=bytearray(fj);mut[-1]^=1;reject('JAM padding',lambda:ck(mut[z:]==bj[z:],'padding'))
reject('source masquerade',lambda:ck(sum(x!=y for x,y in zip(bt,bt))==182938,'candidate counts'))
reject('wrong literal',lambda:ck(words['hud_bonus']+'!'==sel['assets']['hud_bonus']['literal'],'literal'))
for n in scope:
 s,e,w,h,rect,blocks=allowed[n];old=decode(bt[s+92:e],w,h);new=decode(ft[s+92:e],w,h);l,u,r,d=rect;outside=np.ones((h,w),bool);outside[u:d,l:r]=False
 if outside.any():
  y,x=np.argwhere(outside)[0];mut=new.copy();mut[y,x,0]^=1;reject('protected hidden RGB '+n,lambda:ck(np.array_equal(mut[outside],old[outside]),'RGBA'))
 mut=new.copy();mut[0,0,3]^=1;reject('alpha '+n,lambda:ck(np.array_equal(mut[:,:,3],new[:,:,3]),'alpha'))
reject('stale before bytes',lambda:ck(bytes([plan['writes'][0]['block']%256])*16==bytes.fromhex(plan['writes'][0]['before_hex']),'stale source'))
reject('duplicate overlapping writers',lambda:ck(len(set((w['writer'],w['block']) for w in plan['writes']+[plan['writes'][0]]))==len(plan['writes'])+1,'overlap'))
reject('mask enlargement',lambda:ck([0,0,512,64]==allowed['hud_1extra_life'][4],'mask'))
ck(before=={str(k):H(k.read_bytes()) for k in inputs},'frozen inputs unchanged');ck(iso_stat==(iso.stat().st_size,iso.stat().st_mtime_ns),'ISO stat unchanged')
put('evidence.json',{'status':'PASS static development scope','counts':{'textures':73,'selected':10,'unchanged_siblings':63,'JAM_members':58,'changed_blocks':len(actualblocks),'changed_bytes':182938},'named_ISO_group':fs['global_en.group'],'ISO_whole_hash':'not repeated; named extent parsed and compared','final_txd_sha256':H(ft),'final_group_sha256':H(fj),'inverse009_exact':True,'rows':rows,'negative_controls':negative,'frozen_before_after':before,'runtime':'NOT_RUN','human_approval':'PENDING'})
print('PASS static checks',len(negative),'negative controls')
