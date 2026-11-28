from pathlib import Path
import struct,zlib,hashlib,json,io,copy
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[3];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(b,m):
 if not b:raise ValueError(m)
def js(p):return json.loads(p.read_text('utf8'))
C=R/'work/disc_error_png_candidate_001';A=R/'workspace/text/translation/disc_error_authored_001.json';OLD=R/'workspace/text/translation/disc_error_bitmap_authored_001.json';FONT=R.parent.parent/'Font/Galmuri11-Bold.ttf'
inputs=list(C.iterdir())+list((R/'work/disc_error_wording_review_001').iterdir())+list((R/'work/disc_error_wording_review_002').iterdir())+[A,OLD,FONT,R/'work/disc_error_context_001/source_load_error_en.png',R/'work/disc_error_font_plan_001/Galmuri_proposal_512x256.png']
before={str(p):H(p.read_bytes()) for p in inputs if p.is_file()}
src=(R/'work/disc_error_context_001/source_load_error_en.png').read_bytes();can=(C/'load_error_en.png').read_bytes()
ck(H(src)=='b70b291fbdb51448501c9e3b440bb24e867df96b932b286089f6aec9c3cd2f45' and len(src)==6121,'source pin')
ck(H(can)=='225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2' and len(can)==1249,'candidate pin')
def parse_png(b):
 ck(b[:8]==b'\x89PNG\r\n\x1a\n','signature');pos=8;parts=[]
 while pos<len(b):
  ck(pos+12<=len(b),'chunk header');n=int.from_bytes(b[pos:pos+4],'big');tag=b[pos+4:pos+8];end=pos+12+n;ck(end<=len(b),'chunk size');data=b[pos+8:pos+8+n]
  ck(int.from_bytes(b[pos+8+n:end],'big')==zlib.crc32(tag+data)&0xffffffff,'CRC');parts.append((tag,data));pos=end
 ck([x[0] for x in parts]==[b'IHDR',b'gAMA',b'cHRM',b'IDAT',b'IEND'] and parts[-1][1]==b'','order/end')
 ck(parts[0][1]==struct.pack('>IIBBBBB',512,256,8,2,0,0,0),'RGB geometry')
 d=zlib.decompressobj();raw=d.decompress(parts[3][1])+d.flush();ck(d.eof and not d.unused_data and not d.unconsumed_tail,'zlib end');ck(len(raw)==256*1537,'scanline length')
 out=bytearray();last=bytearray(1536);filters=[]
 for y in range(256):
  mode=raw[y*1537];ck(mode<=4,'filter');filters.append(mode);row=bytearray(raw[y*1537+1:(y+1)*1537])
  for x in range(1536):
   a=row[x-3] if x>=3 else 0;b=last[x];c=last[x-3] if x>=3 else 0
   if mode==1:v=a
   elif mode==2:v=b
   elif mode==3:v=(a+b)//2
   elif mode==4:
    p=a+b-c;dist=[abs(p-a),abs(p-b),abs(p-c)];v=[a,b,c][dist.index(min(dist))]
   else:v=0
   row[x]=(row[x]+v)&255
  out.extend(row);last=row
 return parts,bytes(out),sorted(set(filters))
sc,sp,sf=parse_png(src);cc,cp,cf=parse_png(can)
ck([p for p in sc if p[0]!=b'IDAT']==[p for p in cc if p[0]!=b'IDAT'],'metadata')
for b,p in [(src,sp),(can,cp)]:ck(Image.open(io.BytesIO(b)).convert('RGB').tobytes()==p,'independent decode/Pillow')
art=Image.open(R/'work/disc_error_font_plan_001/Galmuri_proposal_512x256.png');ck(art.mode=='RGBA' and art.getchannel('A').getextrema()==(255,255),'art opaque');ck(cp==art.convert('RGB').tobytes(),'selected pixels')
text=js(A)['entries'][1]['draft_text'];old=js(OLD)['entries'][0]
ck(js(A)['entries'][0]['draft_text']==text==old['draft_text'],'one wording');ck(all(e['source_text_transcription']==old['source_text_transcription'] for e in js(A)['entries']),'one source meaning')
ck(H(OLD.read_bytes())=='a5882ff196f19a09170beeb889f881bbcd44ee353c8d339d547b394bc302ca09','old authority')
ck(H(A.read_bytes())=='99e0a4d2140dcec85cce9a31aa3c011f1030a4c7456212ba15f94a5059648a01','extended authority')
review=js(R/'work/disc_error_wording_review_002/review.json');ck(review['old_sha256']==H(OLD.read_bytes()) and review['new_sha256']==H(A.read_bytes()) and review['translation_units']==1 and review['physical_representations']==2 and review['new_translation_count']==0,'review binding')
ck(H(FONT.read_bytes())=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af','font')
cm=TTFont(FONT).getBestCmap()
def cmap_gate(cmap):ck(all(ord(c) in cmap for c in text if not c.isspace()),'missing glyph')
cmap_gate(cm);font=ImageFont.truetype(str(FONT),12,layout_engine=ImageFont.Layout.BASIC)
render=Image.new('RGB',(512,256));boxes=[]
for line,mid in zip(text.splitlines(),[119,136]):
 mask=Image.new('L',(640,64));ImageDraw.Draw(mask).text((16,16),line,font=font,fill=255);box=mask.getbbox();ck(box is not None,'empty line');glyph=mask.crop(box);w,h=glyph.size;x=(512-w)//2;y=mid-h//2;render.paste((255,255,255),(x,y),glyph);boxes.append([x,y,x+w,y+h])
ck(render.tobytes()==cp,'font rerender exact')
def pixel_gate(p):
 ck(len(p)==len(cp),'pixels length')
 for y in range(256):
  for x in range(512):
   if not(96<=x<416 and 108<=y<148):ck(p[(y*512+x)*3:(y*512+x+1)*3]==sp[(y*512+x)*3:(y*512+x+1)*3],'protected background')
 ck(p==render.tobytes(),'glyph art identity')
pixel_gate(cp)
def pack(parts):
 return b'\x89PNG\r\n\x1a\n'+b''.join(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff) for t,d in parts)
def encode(p):
 raw=b''.join(b'\0'+p[y*1536:(y+1)*1536] for y in range(256));return pack([(t,zlib.compress(raw,9) if t==b'IDAT' else d) for t,d in sc])
ck(encode(cp)==can==encode(parse_png(can)[1]),'deterministic bytes')
def validate(b):
 parts,p,_=parse_png(b);ck([q for q in parts if q[0]!=b'IDAT']==[q for q in sc if q[0]!=b'IDAT'],'metadata');pixel_gate(p)
neg={}
def reject(name,fn):
 try:fn()
 except (ValueError,zlib.error,IndexError,struct.error) as e:neg[name]=str(e)
 else:raise ValueError('negative accepted '+name)
reject('CRC corruption',lambda:validate(can[:-1]+bytes([can[-1]^1])))
reject('truncated chunk',lambda:validate(can[:-1]));reject('stale tail',lambda:validate(can+src[1249:]))
for name,tag,data in [('valid CRC wrong gamma',b'gAMA',struct.pack('>I',45455)),('valid CRC dimension',b'IHDR',struct.pack('>IIBBBBB',511,256,8,2,0,0,0)),('valid CRC chromaticity',b'cHRM',b'\0'*32)]:reject(name,lambda tag=tag,data=data:validate(pack([(t,data if t==tag else d) for t,d in cc])))
bad=bytearray(cp);bad[0]=1;reject('valid PNG protected pixel',lambda:validate(encode(bytes(bad))))
bad=bytearray(cp);bad[(119*512+256)*3]^=1;reject('valid PNG interior pixel',lambda:validate(encode(bytes(bad))))
badcm=dict(cm);del badcm[ord(next(c for c in text if not c.isspace()))];reject('missing glyph',lambda:cmap_gate(badcm));reject('source is not candidate',lambda:validate(src))
# Independent full XDVDFS traversal, recursive tree in-order, read-only handles.
def filesystem(path):
 rows={};used=set();ranges=[];size=path.stat().st_size
 with path.open('rb') as f:
  def read(a,n):ck(a>=0 and a+n<=size,'disk bound');f.seek(a);b=f.read(n);ck(len(b)==n,'short read');return b
  head=read(65536,2048);ck(head[:20]==head[-20:]==b'MICROSOFT*XBOX*MEDIA','volume');rs,rn=struct.unpack_from('<II',head,20)
  def directory(prefix,s,n):
   ck((s,n) not in used,'directory alias/cycle');used.add((s,n));b=read(s*2048,n);visited=set();nodes=[];ranges.append((s*2048,s*2048+n))
   def node(off):
    ck(off not in visited,'tree cycle');visited.add(off);ck(off+14<=n,'record bound');left,right,sector,length,attr,nl=struct.unpack_from('<HHIIBB',b,off);ck(nl>0 and off+14+nl<=n,'name bound');name=b[off+14:off+14+nl].decode('ascii');ck(not any(c in name for c in '\\/:\x00') and name not in ['.','..'],'name');nodes.append((off,off+14+nl))
    if left:node(left*4)
    key=(prefix+name).lower();ck(key not in rows and sector*2048+length<=size,'unique bounded file');rows[key]={'sector':sector,'offset':sector*2048,'size':length,'entry':s*2048+off,'attributes':attr};
    if attr&16:
     if length:directory(prefix+name+'/',sector,length)
    elif length:ranges.append((sector*2048,sector*2048+length))
    if right:node(right*4)
   if n:node(0)
   nodes.sort();ck(all(x[1]<=y[0] for x,y in zip(nodes,nodes[1:])),'record overlap')
  directory('',rs,rn)
 ranges.sort();ck(all(x[1]<=y[0] for x,y in zip(ranges,ranges[1:])),'extent overlap');return rows
paths=[R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',R/'build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'];isos=[]
for p in paths:
 fs=filesystem(p);e=fs['loadfail/load_error_en.png'];ck(e==dict(sector=766582,offset=1569959936,size=6121,entry=1569957888,attributes=32),'named entry')
 with p.open('rb') as f:f.seek(e['offset']);extent=f.read(6144);f.seek(e['entry']);de=f.read(31)
 ck(extent[:6121]==src and de[14:]==b'load_error_en.png','actual file/name');newextent=can+extent[len(can):];newde=de[:8]+struct.pack('<I',len(can))+de[12:];ck(len(newextent)==6144 and newextent[1249:]==extent[1249:] and newde[:8]==de[:8] and newde[12:]==de[12:],'residual/sector preservation');validate(newextent[:struct.unpack_from('<I',newde,8)[0]])
 isos.append({'path':str(p.relative_to(R)),'filesystem_entries':len(fs),'entry':e,'extent_sha256':H(extent),'directory_hex':de.hex(),'residual_sha256':H(extent[1249:]),'simulated_new_extent_sha256':H(newextent)})
ck(isos[0]['entry']==isos[1]['entry'] and isos[0]['extent_sha256']==isos[1]['extent_sha256'] and isos[0]['directory_hex']==isos[1]['directory_hex'],'source/current identity')
plan=js(C/'proposed_iso_writes.json')
def plan_gate(q):
 w=q['writes'];ck(len(w)==2 and w[0]['offset']==1569959936 and w[0]['length']==1249 and w[0]['after_sha256']==H(can) and w[0]['expected_before_sha256']==H(src[:1249]),'payload write');ck(w[1]==dict(offset=1569957896,length=4,expected_before_hex='e9170000',after_hex='e1040000'),'size-only write');ck(q['preserve_residual_range']==[1569961185,1569966080] and q['sector_field_unchanged']==766582,'residual/sector')
plan_gate(plan)
for name,mut in [('payload overrun',lambda q:q['writes'][0].update(length=6121)),('wrong directory offset',lambda q:q['writes'][1].update(offset=1569957892)),('stale logical size',lambda q:q['writes'][1].update(after_hex='e9170000')),('tail zeroing',lambda q:q['preserve_residual_range'].__setitem__(0,1569966080)),('third write',lambda q:q['writes'].append(copy.deepcopy(q['writes'][0])))]:
 q=copy.deepcopy(plan);mut(q);reject(name,lambda q=q:plan_gate(q))
# Actual decoded review sheet, no generated artwork.
sheet=Image.new('RGB',(1024,560),(32,32,32));d=ImageDraw.Draw(sheet);d.text((8,4),'Actual source PNG / independent candidate decode | native 512x256',fill='white');sheet.paste(Image.frombytes('RGB',(512,256),sp),(0,24));sheet.paste(Image.frombytes('RGB',(512,256),cp),(512,24));d.text((8,288),'Candidate exact glyph area, 2x nearest for inspection',fill='white');sheet.paste(Image.frombytes('RGB',(512,256),cp).crop((96,108,416,148)).resize((640,80),Image.Resampling.NEAREST),(8,320));sheet.save(O/'actual_pixel_review.png')
screen=Image.new('RGB',(640,480));screen.paste(Image.frombytes('RGB',(512,256),cp),(64,112));screen.save(O/'actual_fallback_640x480.png');ck(screen.tobytes()==Image.open(C/'candidate_static_640x480.png').convert('RGB').tobytes(),'static screen identity')
after={str(p):H(p.read_bytes()) for p in inputs if p.is_file()};ck(before==after,'frozen inputs changed')
report={'status':'PASS_STATIC_DEVELOPMENT_ONLY','candidate_sha256':H(can),'candidate_bytes':len(can),'source_sha256':H(src),'independent_png_filters_source':sf,'candidate_filters':cf,'metadata':{t.decode():d.hex() for t,d in cc if t!=b'IDAT'},'font':'Galmuri11-Bold.ttf exact pinned 12px BASIC','text':text,'line_boxes':boxes,'independent_decode_matches_pillow':True,'font_rerender_exact':True,'selected_art_exact':True,'protected_background_exact':True,'encode_repeat_exact':True,'isos':isos,'negatives':neg,'negative_count':len(neg),'frozen_before_after':before,'scope':'Only fallback PNG selected. Native load_error active draw unresolved. No ISO writes. No UI/runtime/human approval.'}
(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps({'status':report['status'],'negatives':len(neg),'font_boxes':boxes,'entries':[i['filesystem_entries'] for i in isos]}))
