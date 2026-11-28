import verify as q
import math,struct,json
import numpy as np
from PIL import Image,ImageDraw
R=q.R;W=q.W;ck=q.ck;H=q.H
fs,_=q.v.filesystem(q.F);g=q.v.asset(q.F,fs['global_en.group']);a,z,_=q.jam(g)['global_en.txd'];tx=g[a:z];ns=q.parse(tx)
common=q.v.asset(q.F,fs['global_common.group']);members={}
for i in range(struct.unpack_from('<I',common,544)[0]):
 p=556+28*i;v=struct.unpack_from('<7I',common,p);a=v[2]*2048;z=a+v[3];np_=p+v[1];n=common[np_:common.index(b'\0',np_)].decode('ascii');members[n]=common[a:z]
cb=members['global_common.txd'];ck(H(cb)=='fd1c91d4f4918776d8e8a305eec1d4a4b4f65fe57cfb21940f50fce8f8abcff7','actual common dictionary pin')
chunks=q.q.q.scope['chunks'];root=chunks(cb,0,len(cb))[0];cn={}
for typ,whole,a,z,ver in chunks(cb,root[2],root[3]):
 if typ!=21:continue
 _,_,s,e,_=chunks(cb,a,z)[0];name=cb[s+8:s+40].split(b'\0')[0].decode('ascii');cn[name]=(s,e)
alphabet={}
for entry in q.J('work/hud_graphics_consumer_context_001/context.json')['alphabet47']:alphabet.setdefault(entry['token'],entry)
imgs={};bindings=[]
for name in {x['texture'] for x in alphabet.values()}-{None}:
 data=tx if name in ns else cb;s,e=ns[name][:2] if name in ns else cn[name];width,height=struct.unpack_from('<HH',data,s+80);ck(data[s+87]==15,'BC3 token');imgs[name]=Image.fromarray(q.decode(data[s+92:s+92+width*height],width,height));bindings.append(dict(name=name,native_sha256=H(data[s:e])))
import io,zlib
# Actual final PNG decoded by independent chunk and scanline implementation.
pn=next(n for n in fs if n.endswith('load_error_en.png'));png=q.v.asset(q.F,fs[pn]);sf,_=q.v.filesystem(q.S);source=q.v.asset(q.S,sf[pn])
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
pc,pixels,filters=parse_png(png);sc,sp,_=parse_png(source)
ck([p for p in pc if p[0]!=b'IDAT']==[p for p in sc if p[0]!=b'IDAT'],'all PNG metadata preserved')
ck(Image.open(io.BytesIO(png)).convert('RGB').tobytes()==pixels,'PNG decoder Pillow agreement')
ck(Image.open(R/'work/disc_error_font_plan_001/Galmuri_proposal_512x256.png').convert('RGB').tobytes()==pixels,'actual PNG selected artwork')
Image.frombytes('RGB',(512,256),pixels).save(W/'actual_fallback_decoded.png')
# Actual final numeric-first sprites; fixed small diagnostic sample, not full int32 claim.
cases=[];sheet=Image.new('RGB',(1400,27*57+35),(42,42,42));dr=ImageDraw.Draw(sheet)
for unit in (24,32,16):
 for value in (2,9,10,99,100,-1,-10,9999999,-999999):
  text=str(value)+'l';ck(len(text)<=8,'finite specimen only');layers=[];x=8
  for c in text:
   en=alphabet[c];glyph=imgs[en['texture']].resize((round(unit*en['width_units']),round(unit*en['height_units'])),Image.Resampling.BILINEAR);ly=Image.new('RGBA',(440,40));ly.paste(glyph,(round(x),2));layers.append(ly);x+=glyph.width*.8
  label=np.array(layers[-1])[:,:,3];collisions={str(th):sum(int(np.sum((label>=th)&(np.array(ly)[:,:,3]>=th))) for ly in layers[:-1]) for th in (1,32)};ck(not any(collisions.values()),'label digit collision');composite=Image.new('RGBA',(440,40))
  for ly in layers[::-1]:composite.alpha_composite(ly)
  row=len(cases);y=30+row*57;dr.text((4,y),f'{value}l / {unit}px',fill='white')
  for col,alpha in enumerate((1,.5,.25)):
   fg=composite.copy();fg.putalpha(fg.getchannel('A').point(lambda v:round(v*alpha)));bg=Image.new('RGBA',fg.size,(24 if col!=1 else 112,)*3+(255,));bg.alpha_composite(fg);sheet.paste(bg.convert('RGB'),(90+col*435,y+12))
  cases.append({'value':value,'unit':unit,'label_collision':collisions,'tokens':text})
ck(cases==q.J('work/remaining_image_components_independent_001/lives_review.json')['compositions'],'final27 exact reviewed compositions')
sheet.save(W/'actual_numeric_compositions.png')
xbe=q.v.asset(q.F,fs['default.xbe']);ck(b'%dl\0' in xbe,'numeric-first template remains')
consumer=q.J('work/feedback_hud_native_plan_001/consumer.json');slices=[]
for x in consumer['code']+consumer['constants']+[x['evidence'] for x in consumer['table']]:
 off=x['file_offset'];raw=bytes.fromhex(x['raw_hex']);ck(xbe[off:off+len(raw)]==raw,'actual feedback consumer');slices.append(dict(offset=off,size=len(raw)))
for pin in q.J('work/life_hud_native_plan_001/plan.json')['code_pins']:
 off=pin['source_file_offset'];ck(H(xbe[off:off+pin['size']])==pin['current009_sha256'],'actual lives consumer pin')
feedback=[]
for name in ['hud_good','hud_amazing','hud_so_boring','hud_you_cool']:
 s,e=ns[name][:2];width,height=struct.unpack_from('<HH',tx,s+80);arr=q.decode(tx[s+92:e],width,height);ck(np.max(abs(arr.astype(int)-np.asarray(Image.frombytes('RGBA',(width,height),tx[s+92:e],'bcn',(3,'DXT5'))).astype(int)))<=1,'feedback dual decoder')
 for scale in (1,.75):
  im=Image.fromarray(arr).resize((round(width*scale),round(height*scale)),Image.Resampling.BILINEAR)
  for fade in (1,.5):
   im2=im.copy();im2.putalpha(im2.getchannel('A').point(lambda v:round(v*fade)));feedback.append((name,scale,fade,im2))
board=Image.new('RGB',(900,len(feedback)*65+35),(42,42,42));draw=ImageDraw.Draw(board);draw.text((8,8),'ACTUAL ISO011 / STATIC CPU DIAGNOSTIC / NOT GAMEPLAY',fill='white')
for row,(name,scale,fade,im) in enumerate(feedback):
 y=35+row*65;draw.text((8,y),f'{name} {scale} {fade}',fill='white')
 for col,b in enumerate((24,112,235)):
  bg=Image.new('RGBA',im.size,(b,b,b,255));bg.alpha_composite(im);board.paste(bg.convert('RGB'),(8+col*300,y+15))
board.save(W/'actual_feedback_compositions.png')
negative_png={}
def png_gate(b):
 parts,pix,_=parse_png(b);ck([p for p in parts if p[0]!=b'IDAT']==[p for p in sc if p[0]!=b'IDAT'],'PNG metadata');ck(pix==pixels,'PNG selected pixels')
def pack(parts):return b'\x89PNG\r\n\x1a\n'+b''.join(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff) for t,d in parts)
def reject(label,b):
 try:png_gate(b)
 except (ValueError,IndexError,struct.error,zlib.error) as e:negative_png[label]=str(e);return
 raise ValueError('PNG negative accepted '+label)
png_gate(png)
reject('CRC corruption',png[:-1]+bytes([png[-1]^1]));reject('truncated',png[:-1]);reject('source is not selected',source);reject('residual exposed as file',png+source[len(png):])
for label,tag,data in [('valid CRC changed gamma',b'gAMA',struct.pack('>I',45455)),('valid CRC changed chromaticity',b'cHRM',bytes(32)),('valid CRC changed width',b'IHDR',struct.pack('>IIBBBBB',511,256,8,2,0,0,0))]:reject(label,pack([(t,data if t==tag else d) for t,d in pc]))
bad=bytearray(pixels);bad[0]^=1;raw=b''.join(b'\0'+bad[y*1536:(y+1)*1536] for y in range(256));reject('valid PNG altered protected pixel',pack([(t,zlib.compress(raw,9) if t==b'IDAT' else d) for t,d in pc]))
q.put('supplement.json',dict(status='PASS_STATIC',PNG_negative_controls=negative_png,PNG_rgb_sha256=H(pixels),PNG_chunks=[t.decode() for t,d in pc],PNG_filters=filters,PNG_independent_decoder=True,actual_final_numeric_cases=cases,actual_final_token_bindings=bindings,feedback_consumer_slices=slices,feedback_diagnostic_cases=len(feedback),runtime='NOT_RUN',human_approval='PENDING',limits=['Original int32/eight-sprite capacity unresolved. Finite CPU composition tests only.','No GPU blending, filtering, dispatch, timing or gameplay claim.']))
print('PASS PNG, actual27 numeric cases and16 feedback diagnostics')
