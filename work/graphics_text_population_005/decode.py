import json,struct,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from collections import Counter
R=Path.cwd();O=R/'work/graphics_text_population_005';(O/'decoded').mkdir(exist_ok=True);H=lambda b:hashlib.sha256(b).hexdigest();a=json.loads((R/'work/graphics_text_population_002/assets.json').read_text());ts=json.loads((R/'work/graphics_text_population_002/textures.json').read_text());results=[];dds=[]
def addresses(w,h):
 mu=mv=0;i=j=1
 while i<w or i<h:
  if i<w:mu|=j;j<<=1
  if i<h:mv|=j;j<<=1
  i<<=1
 out=[];v=0
 for y in range(h):
  u=0
  for x in range(w):out.append(u|v);u=(u-mu)&mu
  v=(v-mv)&mv
 assert sorted(out)==list(range(w*h))
 return out
with next((R/'original').glob('*.iso')).open('rb') as f:
 cache={}
 for t in ts:
  if t['xbox_format'] not in [0,12]:continue
  ai=t['asset_index'];z=a[ai]
  if ai not in cache:f.seek(z['iso_offset']);cache[ai]=f.read(z['size']);assert H(cache[ai])==z['sha256']
  b=cache[ai];off=t['struct_offset'];end=off+t['struct_size'];assert H(b[off:end])==t['struct_sha256'];q=off+88;pal=None;x=dict(t,source_asset=z,header_hex=b[off:off+88].hex());results.append(x)
  try:
   assert t['platform']==5 and t['unknown']==0
   if t['xbox_format']==0:
    assert t['rw_format']&0x2000 and not t['rw_format']&0x4000 and t['depth']==8
    pal=b[q:q+1024];x['palette_offset']=q;x['palette_sha256']=H(pal);q+=1024
   mips=[]
   for l in range(t['mip_levels']):
    w=max(1,t['width']>>l);h=max(1,t['height']>>l);n=struct.unpack_from('<I',b,q)[0];q+=4;raw=b[q:q+n];expected=w*h if pal else ((w+3)//4)*((h+3)//4)*8;assert n==expected and q+n<=end
    if pal:
     idx=addresses(w,h);linear=bytes(raw[i] for i in idx);back=bytearray(n)
     for j,i in enumerate(idx):back[i]=linear[j]
     assert bytes(back)==raw
     rgba=bytes(v for k in linear for v in (pal[k*4+2],pal[k*4+1],pal[k*4],pal[k*4+3]));im=Image.frombytes('RGBA',(w,h),rgba)
    else:im=Image.frombytes('RGBA',(w,h),raw,'bcn',(1,'DXT1'))
    mips.append(dict(level=l,width=w,height=h,offset=q,length=n,byte_sha256=H(raw),rgba_sha256=H(im.tobytes()),index_unswizzle_reswizzle_equal=True if pal else None));q+=n
    if l==0:
     p=f'decoded/{ai:03d}_{t["texture_ordinal"]:03d}_{t["name"]}.png';im.save(O/p);assert Image.open(O/p).tobytes()==im.tobytes();x.update(png=p,rgba_sha256=H(im.tobytes()))
   assert q==end;x.update(decode_status='decoded_complete_region_mip0_png',mips=mips,struct_end_equal=True,review_status='not_viewed')
  except Exception as e:x.update(decode_status='unresolved',error=repr(e))
 for ai,z in enumerate(a):
  if z['extension']!='.dds':continue
  f.seek(z['iso_offset']);b=f.read(z['size']);assert H(b)==z['sha256'];x=dict(asset_index=ai,source_asset=z,header_hex=b[:128].hex());dds.append(x)
  try:
   assert b[:4]==b'DDS ' and struct.unpack_from('<I',b,4)[0]==124 and struct.unpack_from('<I',b,76)[0]==32
   h,w=struct.unpack_from('<II',b,12);count=struct.unpack_from('<I',b,28)[0] or 1;fourcc=b[84:88];caps2=struct.unpack_from('<I',b,112)[0];assert fourcc in [b'DXT1',b'DXT5'];assert not caps2&0x200000
   faces=['2D'] if not caps2&0x200 else [n for bit,n in [(0x400,'posX'),(0x800,'negX'),(0x1000,'posY'),(0x2000,'negY'),(0x4000,'posZ'),(0x8000,'negZ')] if caps2&bit]
   q=128;parts=[]
   for face in faces:
    for l in range(count):
     mw=max(1,w>>l);mh=max(1,h>>l);n=((mw+3)//4)*((mh+3)//4)*(8 if fourcc==b'DXT1' else 16);assert q+n<=len(b);raw=b[q:q+n];im=Image.frombytes('RGBA',(mw,mh),raw,'bcn',(1 if fourcc==b'DXT1' else 3,fourcc.decode()));part=dict(face=face,level=l,width=mw,height=mh,offset=q,length=n,byte_sha256=H(raw),rgba_sha256=H(im.tobytes()));q+=n
     if l==0:p=f'decoded/dds_{ai:03d}_{face}.png';im.save(O/p);part['png']=p
     parts.append(part)
   assert q==len(b);x.update(status='decoded_all_subresources',width=w,height=h,mip_levels=count,fourcc=fourcc.decode(),caps2=caps2,parts=parts,review_status='not_viewed')
  except Exception as e:x.update(status='unresolved',error=repr(e))
for n,v in [('format_contracts.json',results),('dds_contracts.json',dds)]: (O/n).write_text(json.dumps(v,indent=2),encoding='utf8')
# Analysis contact sheets for mip0 only, preserve original aspect ratio.
for kind,items in [('txd',[x for x in results if 'png' in x]),('dds',[dict(p,asset_index=x['asset_index'],name=x['source_asset']['member']+' '+p['face']) for x in dds for p in x.get('parts',[]) if 'png' in p])]:
 for page,start in enumerate(range(0,len(items),20)):
  part=items[start:start+20];sheet=Image.new('RGB',(1200,250*((len(part)+3)//4)),(60,60,60));d=ImageDraw.Draw(sheet)
  for i,x in enumerate(part):
   im=Image.open(O/x['png']);im.thumbnail((294,210));px=i%4*300;py=i//4*250;sheet.paste(im,(px,py),im);d.text((px+1,py+211),f"{x['asset_index']}:{x.get('texture_ordinal',x.get('face'))} {x['name']}\nANALYSIS mip0",fill='white')
  sheet.save(O/f'{kind}_{page:02d}.jpg')
print('TXD',Counter(x['decode_status'] for x in results),'DDS',Counter(x['status'] for x in dds));print('DDS',[(x['source_asset']['member'],len(x.get('parts',[])),x.get('error')) for x in dds])
