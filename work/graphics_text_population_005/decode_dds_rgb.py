import json,struct,hashlib,urllib.request
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.cwd();O=R/'work/graphics_text_population_005';H=lambda b:hashlib.sha256(b).hexdigest();rows=json.loads((O/'dds_contracts.json').read_text());new=[]
u='https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-pixelformat';b=urllib.request.urlopen(u).read();(O/'dds_pixelformat.html').write_bytes(b);sources=json.loads((O/'spec_sources.json').read_text());sources.append(dict(url=u,file='dds_pixelformat.html',sha256=H(b)));(O/'spec_sources.json').write_text(json.dumps(sources,indent=2))
with next((R/'original').glob('*.iso')).open('rb') as f:
 for old in rows:
  if old['status']!='unresolved':continue
  x=dict(old);z=x['source_asset'];f.seek(z['iso_offset']);b=f.read(z['size']);assert H(b)==z['sha256'];h,w=struct.unpack_from('<II',b,12);count=struct.unpack_from('<I',b,28)[0] or 1;flags,cc,bits,rm,gm,bm,am=struct.unpack_from('<7I',b,80);assert flags&64 and cc==0;assert (bits,rm,gm,bm,am) in [(32,0xff0000,0xff00,0xff,0xff000000),(16,0xf800,0x7e0,0x1f,0)];assert struct.unpack_from('<I',b,112)[0]==0xfe00;q=128;parts=[]
  for face in ['posX','negX','posY','negY','posZ','negZ']:
   for l in range(count):
    mw=max(1,w>>l);mh=max(1,h>>l);n=mw*mh*(bits//8);raw=b[q:q+n];assert len(raw)==n
    if bits==32:im=Image.frombytes('RGBA',(mw,mh),raw,'raw','BGRA')
    else:
     rgb=bytearray()
     for (v,) in struct.iter_unpack('<H',raw):
      r=(v>>11)&31;g=(v>>5)&63;bb=v&31;rgb.extend(((r<<3)|(r>>2),(g<<2)|(g>>4),(bb<<3)|(bb>>2),255))
     im=Image.frombytes('RGBA',(mw,mh),bytes(rgb))
    p=dict(face=face,level=l,width=mw,height=mh,offset=q,length=n,row_stride=mw*(bits//8),byte_sha256=H(raw),rgba_sha256=H(im.tobytes()));q+=n
    if l==0:p['png']=f'decoded/dds_{x["asset_index"]:03d}_{face}.png';im.save(O/p['png'])
    parts.append(p)
  assert q==len(b);x.update(status='decoded_all_subresources',width=w,height=h,mip_levels=count,bits=bits,masks=[rm,gm,bm,am],parts=parts,end_equal=True);x.pop('error');new.append(x)
(O/'dds_rgb_contracts.json').write_text(json.dumps(new,indent=2));items=[dict(p,asset_index=x['asset_index'],name=x['source_asset']['member']) for x in new for p in x['parts'] if 'png' in p]
for page,start in enumerate(range(0,len(items),20)):
 part=items[start:start+20];im=Image.new('RGB',(1200,250*((len(part)+3)//4)),(60,60,60));d=ImageDraw.Draw(im)
 for i,x in enumerate(part):
  src=Image.open(O/x['png']);src.thumbnail((294,210));px=i%4*300;py=i//4*250;im.paste(src,(px,py),src);d.text((px+1,py+211),f"{x['asset_index']}:{x['face']} {x['name']}\nANALYSIS mip0",fill='white')
 im.save(O/f'dds_rgb_{page:02d}.jpg')
print('RGB files',len(new),'faces',len(items),'all subresources',sum(len(x['parts']) for x in new))
