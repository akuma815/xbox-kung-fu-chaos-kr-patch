from pathlib import Path
import json, hashlib, struct
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/remaining_hud_components_independent_002'; P=R/'work/lifeup_shared_native_001'; C=R/'work/integrated_development_image_011'
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads(p.read_text('utf8'))
def need(x,msg):
 if not x:raise ValueError(msg)
def u(b,o):return struct.unpack_from('<I',b,o)[0]
def chunk(b,o,end):
 need(o+12<=end,'chunk header');typ,n,v=struct.unpack_from('<III',b,o);need(v==0x0c02ffff,'version');need(o+12+n<=end,'chunk bound');return typ,o+12,o+12+n

def txd(b):
 t,s,e=chunk(b,0,len(b));need(t==22 and e==len(b),'TXD root');t,a,z=chunk(b,s,e);need(t==1 and z-a==4,'TXD count'); count=struct.unpack_from('<H',b,a)[0]; out={};pos=z
 for i in range(count):
  start=pos;t,a,pos=chunk(b,pos,e);need(t==21,'native wrapper');t,ns,ne=chunk(b,a,pos);need(t==1,'native struct'); raw=b[ns:ne];need(len(raw)>=92 and u(raw,0)==5,'native platform');name=raw[8:40].split(b'\0')[0].decode('ascii');need(name and name not in out,'duplicate name');w,h=struct.unpack_from('<HH',raw,80);need(w>0 and h>0,'dimensions');need(u(raw,88)==len(raw)-92,'native payload length');t,es,ee=chunk(b,ne,pos);need(t==3 and ee==pos,'native extension');out[name]={'start':start,'end':pos,'ns':ns,'ne':ne,'raw':raw,'chunk':b[start:pos],'w':w,'h':h}
 t,a,z=chunk(b,pos,e);need(t==3 and z==e,'TXD tail');need(len(out)==73,'native population');return out

def jam(b):
 need(b[:4]==b'JAM1' and u(b,4)==4096 and u(b,8)+4096==len(b),'JAM header');n=u(b,544);need(n==58,'JAM count');out={};ranges=[]
 for i in range(n):
  pos=556+28*i;ptr=pos+u(b,pos+4);need(2180<=ptr<4096,'name pointer');end=b.find(b'\0',ptr,4096);need(end>=ptr,'name terminator');name=b[ptr:end].decode('ascii');need(name not in out,'JAM duplicate');off=u(b,pos+8)*2048;size=u(b,pos+12);need(off>=4096 and size>0 and off+size<=len(b),'member bound');ranges.append((off,off+size));out[name]={'offset':off,'size':size,'raw':b[off:off+size],'entry':b[pos:pos+28]}
 ranges.sort();need(all(x[1]<=y[0] for x,y in zip(ranges,ranges[1:])),'overlap');return out

def decode(raw):
 w,h=struct.unpack_from('<HH',raw,80);need(raw[87]==15 and len(raw)==92+w*h,'BC3 layout');pix=bytearray(w*h*4)
 for by in range(h//4):
  for bx in range(w//4):
   q=raw[92+(by*(w//4)+bx)*16:][:16];a,b=q[:2];ap=[a,b]+([( (7-i)*a+i*b)//7 for i in range(1,7)] if a>b else [((5-i)*a+i*b)//5 for i in range(1,5)]+[0,255]);ai=int.from_bytes(q[2:8],'little'); c0,c1=struct.unpack_from('<HH',q,8)
   def rgb(c):
    r=(c>>11)&31;g=(c>>5)&63;b=c&31;return ((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2))
   c,d=rgb(c0),rgb(c1);cp=[c,d,tuple((2*c[k]+d[k])//3 for k in range(3)),tuple((c[k]+2*d[k])//3 for k in range(3))];ci=int.from_bytes(q[12:16],'little')
   for k in range(16):
    x=bx*4+k%4;y=by*4+k//4;off=(y*w+x)*4;pix[off:off+4]=bytes((*cp[(ci>>(2*k))&3],ap[(ai>>(3*k))&7]))
 return Image.frombytes('RGBA',(w,h),bytes(pix))

def check_rgba(a,b):
 for y in range(32):
  for x in list(range(8))+list(range(124,128)):need(a.getpixel((x,y))==b.getpixel((x,y)),'protected RGBA')

def reconstruct_txd(src,repls):
 d=txd(src);body=b''.join(repls.get(n,v['chunk']) for n,v in d.items());r=bytearray(src[:28]+body+src[-12:]);struct.pack_into('<I',r,4,len(r)-12);return bytes(r)

def reconstruct_jam(src,target):
 sd=jam(src);td=jam(target);r=bytearray(src[:4096]);struct.pack_into('<I',r,8,len(target)-4096)
 for i,(name,s) in enumerate(sd.items()):
  t=td[name];off=(len(r)+2047)//2048*2048;r.extend(bytes(off-len(r)));struct.pack_into('<II',r,556+28*i+8,off//2048,len(t['raw']));r.extend(t['raw'])
 r.extend(bytes((-len(r))%2048));return bytes(r)

freeze=J(P/'PACKAGE_FREEZE.json');need(H((P/'PACKAGE_FREEZE.json').read_bytes())=='89996a3c31951fb9d99ac2c944f7156346036fa534f7b712579033435a50116e','freeze pin')
for name,sha in freeze['files'].items():need(H((P/name).read_bytes())==sha,'frozen file '+name)
pins=J(P/'input_pins.json')
for path,sha in pins.items():need(H(Path(path).read_bytes())==sha,'input pin '+path)
auth=J(R/'workspace/text/translation/lifeup_shared_fallback_authored_001.json');need(auth['target_exact']=='생명 증가','wording')
src=(R/'extracted/jam/global_en/global_en.txd').read_bytes();cur=(C/'global_en.txd').read_bytes();new=(P/'global_en.txd').read_bytes();st,ct,nt=map(txd,[src,cur,new]);need(list(st)==list(ct)==list(nt),'native order');changes=[n for n in ct if ct[n]['chunk']!=nt[n]['chunk']];need(changes==['hud_lifeup'],'only LIFE UP')
nat=(P/'hud_lifeup.native').read_bytes();old=st['hud_lifeup']['raw'];need(nat==nt['hud_lifeup']['raw'],'native membership');need(nat[:92]==old[:92]==ct['hud_lifeup']['raw'][:92],'header unchanged');need((nt['hud_lifeup']['w'],nt['hud_lifeup']['h'])==(128,32),'dimensions');need(nat[92:]==(P/'hud_lifeup.bc3').read_bytes(),'payload membership');
for n in ct:need((ct[n]['start'],ct[n]['end'])==(nt[n]['start'],nt[n]['end']),'native offset length')
need(reconstruct_txd(cur,{})==cur,'TXD noop');need(reconstruct_txd(new,{'hud_lifeup':ct['hud_lifeup']['chunk']})==cur,'TXD inverse');need(reconstruct_txd(src,{n:v['chunk'] for n,v in nt.items() if v['chunk']!=st[n]['chunk']})==new,'TXD source first')
sg=(R/'extracted/disc/global_en.group').read_bytes();cg=(C/'global_en.group').read_bytes();ng=(P/'global_en.group').read_bytes();sj,cj,nj=map(jam,[sg,cg,ng]);need([n for n in cj if cj[n]['raw']!=nj[n]['raw']]==['global_en.txd'],'only JAM texture member');need(nj['global_en.txd']['raw']==new,'TXD membership');need(cg[:4096]==ng[:4096],'JAM header nonchange')
for n in cj:need((cj[n]['offset'],cj[n]['size'])==(nj[n]['offset'],nj[n]['size']),'JAM offsets sizes')
need(reconstruct_jam(sg,ng)==ng,'JAM source first');need(reconstruct_jam(sg,sg)==sg and reconstruct_jam(cg,cg)==cg,'JAM noop');need(reconstruct_jam(ng,cg)==cg and reconstruct_jam(ng,sg)==sg,'JAM inverse')
# Entire archive diff confined to the native BC3 payload: metadata/descriptors/UV/code cannot be changed by this component.
off=nj['global_en.txd']['offset']+nt['hud_lifeup']['ns']+92;need(cg[:off]==ng[:off] and cg[off+4096:]==ng[off+4096:],'exact archive changed region')
sourceimg=decode(old);decoded=decode(nat);decoded.save(O/'lifeup_independent_decode.png');selected=Image.open(P/'selected.png').convert('RGBA');check_rgba(sourceimg,decoded);check_rgba(sourceimg,selected);need(decoded.getchannel('A').tobytes()==selected.getchannel('A').tobytes(),'alpha exact');need(decoded.tobytes()==Image.open(P/'candidate_decode.png').convert('RGBA').tobytes(),'independent BC3 agrees')
protected=[by*32+bx for by in range(8) for bx in (0,1,31)]
for b in protected:need(nat[92+16*b:108+16*b]==old[92+16*b:108+16*b],'protected block')
# Independently derive phrase glyph fill from pinned font; no producer import/execution.
f=ImageFont.truetype(str(R.parent.parent/'Font/Galmuri11-Bold.ttf'),24,layout_engine=ImageFont.Layout.BASIC);text=auth['target_exact'];box=f.getbbox(text);mask=Image.new('L',(box[2]-box[0]+16,box[3]-box[1]+16));ImageDraw.Draw(mask).text((8-box[0],8-box[1]),text,font=f,fill=255);outline=mask.filter(ImageFilter.MaxFilter(3));shadow=Image.new('L',mask.size);shadow.paste(outline,(1,1));bounds=ImageChops.lighter(outline,shadow).getbbox();mask=mask.crop(bounds);fill=Image.new('L',(128,32));fill.paste(mask,((8+124-mask.width)//2,(32-mask.height)//2));need(fill.tobytes()==Image.open(P/'fill.png').convert('L').tobytes(),'exact phrase glyph artwork')
# Recipe records are checked as data against fresh parsing, never treated as authority.
plan=J(P/'source_first_txd_plan.json');need(len(plan)==73,'recipe coverage')
for row in plan:
 n=row['name'];need(row['source_offset']==st[n]['start'] and row['source_bytes']==len(st[n]['chunk']) and row['source_sha256']==H(st[n]['chunk']) and row['new_bytes']==len(nt[n]['chunk']) and row['new_sha256']==H(nt[n]['chunk']),'TXD recipe row')
p=J(P/'source_first_plan.json');need(p['source_sha256']==H(sg) and p['current_sha256']==H(cg) and p['output_sha256']==H(ng),'JAM recipe pins');header=bytearray(sg[:4096]);used=set()
for wr in p['writes']:
 i=wr['offset'];a=bytes.fromhex(wr['before']);b=bytes.fromhex(wr['after']);need(len(a)==len(b) and header[i:i+len(a)]==a and not used.intersection(range(i,i+len(a))),'recipe overlap/before');header[i:i+len(b)]=b;used.update(range(i,i+len(a)))
need(header==ng[:4096],'recipe header');pos=4096
for row in p['body']:
 need(row['offset']==pos,'recipe complete contiguous');raw=ng[pos:pos+row['size']];need(H(raw)==row['sha256'],'recipe body hash');need(row['kind']!='zero_padding' or not any(raw),'padding');pos+=row['size']
need(pos==len(ng),'recipe end')
neg=[]
def reject(name,fn):
 try:fn()
 except (ValueError,struct.error,UnicodeError,IndexError):neg.append(name);return
 raise AssertionError('accepted '+name)
def mutate(b,o,v):r=bytearray(b);r[o:o+len(v)]=v;return bytes(r)
reject('TXD truncated',lambda:txd(new[:-1]));reject('TXD root type',lambda:txd(mutate(new,0,b'\x17')));reject('TXD version',lambda:txd(mutate(new,8,b'\0')));reject('TXD count',lambda:txd(mutate(new,24,b'\xff\xff')));reject('native payload size',lambda:txd(mutate(new,nt['hud_lifeup']['ns']+88,b'\xff'*4)));reject('native zero dimension',lambda:txd(mutate(new,nt['hud_lifeup']['ns']+80,b'\0\0')));reject('JAM signature',lambda:jam(mutate(ng,0,b'FAIL')));reject('JAM truncated',lambda:jam(ng[:-1]));reject('JAM name pointer',lambda:jam(mutate(ng,560,b'\xff'*4)));reject('JAM overlap',lambda:jam(mutate(ng,592,ng[564:568])));reject('JAM oversized member',lambda:jam(mutate(ng,568,b'\xff'*4)));reject('input pin drift',lambda:need(H(mutate(nat,100,b'\xff'))==H(nat),'pin drift'))
bad=decoded.copy();r,g,b,a=bad.getpixel((0,0));need(a==0,'hidden RGB test alpha');bad.putpixel((0,0),((r+1)%256,g,b,a));reject('protected hidden RGB with alpha zero',lambda:check_rgba(sourceimg,bad));bad=selected.copy();bad.putpixel((40,4),(0,0,0,17));reject('authored alpha modification',lambda:need(decoded.getchannel('A').tobytes()==bad.getchannel('A').tobytes(),'alpha mismatch'))
# Read-only archive identity at original/current ISO extents, without whole-ISO claims.
for path,offset,expected in [(R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',230103040,sg),(R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso',3478323200,cg)]:
 with path.open('rb') as f:
  f.seek(offset);need(f.read(len(expected))==expected,'ISO archive slice')
report={'status':'PASS_STATIC_DEVELOPMENT_ONLY','runtime':'NOT_RUN','human_art_approval':False,'distribution_ready':False,'phrase':text,'dimensions':[128,32],'freeze_sha256':H((P/'PACKAGE_FREEZE.json').read_bytes()),'native_sha256':H(nat),'txd_sha256':H(new),'jam_sha256':H(ng),'pin_files_verified':len(pins),'frozen_files_verified':len(freeze['files']),'other_native_bodies_unchanged':72,'sibling_jam_members_unchanged':57,'protected_BC3_blocks':24,'protected_RGBA_pixels':384,'alpha_exact':True,'glyph_fill_exact_independent_font_render':True,'independent_BC3_RGBA_sha256':H(decoded.tobytes()),'archive_edit_extent':[off,4096],'recipe_source_first_noop_inverse':'PASS','negative_controls_rejected':neg,'no_new_code_UV_descriptor_writes':True,'limitations':['No ISO or executable was written or runtime launched. Whole ISO SHA is inherited from provided frozen context, not rehashed in this pass.','Source/current ISO archive slices checked separately; no whole-disc runtime or route coverage claim.','Font fill identity and independent native decode establish exact phrase artwork, not human art approval.']}
(O/'lifeup_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');print(json.dumps(report,ensure_ascii=True,indent=2))
