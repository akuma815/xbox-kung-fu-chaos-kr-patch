"""Decode source Xbox DXT5 font atlases only. No editing, encoding, or patch build."""
import io,json,struct,urllib.request,hashlib
from pathlib import Path
from PIL import Image
from analyze_jam import ROOT,sha,save
REV='18532c2e13efbc1aa43f0b00b4459831f9414de0'
def main():
 sources=[]
 for file in ['src/d3d/xbox.cpp','src/d3d/rwxbox.h']:
  url=f'https://raw.githubusercontent.com/aap/librw/{REV}/{file}'
  raw=urllib.request.urlopen(url).read();sources.append(dict(url=url,sha256=sha(raw)))
 a=json.loads((ROOT/'work/analysis/jam_assets.json').read_text(encoding='utf-8'))['assets']
 item=next(x for x in a if x['container']=='global_en.group' and 'txd' in x)
 b=(ROOT/'extracted/jam/global_en/global_en.txd').read_bytes();assert sha(b)==item['sha256']
 results=[]
 for t in item['txd']['textures']:
  if t['name'] not in ['fe_font_system','fe_font_simple','fe_font_ornate','fe_font_numbers']:continue
  off=t['struct_offset'];fmt,alpha,unknown,w,h,depth,levels,typ,compression,size=struct.unpack_from('<IHHHHBBBBI',b,off+72)
  assert t['platform']==5 and compression==15 and levels==1 and unknown==0
  assert size==((w+3)//4)*((h+3)//4)*16 and t['struct_size']==92+size
  raw=b[off+92:off+92+size];im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'))
  out=io.BytesIO();im.save(out,format='PNG');dest=ROOT/'extracted/font_previews'/(t['name']+'.png');save(dest,out.getvalue())
  reread=Image.open(dest);assert reread.tobytes()==im.tobytes()
  results.append(dict(name=t['name'],width=w,height=h,rw_format=fmt,has_alpha=alpha,depth=depth,mip_levels=levels,type=typ,xbox_format=compression,pixel_data_offset_in_txd=off+92,pixel_data_size=size,pixel_data_sha256=sha(raw),png=str(dest.relative_to(ROOT)),png_sha256=sha(out.getvalue()),rgba_sha256=sha(im.tobytes()),decoded_png_readback_equal=True,decoder='Pillow BCN variant 3 (BC3/DXT5), direct block stream, no swizzle'))
 report=dict(scope='Four original English font textures; source decoding only',runtime_verified=False,primary_implementation_sources=sources,evidence='librw readNativeTexture header fields; rwxbox.h maps 0x0f to DXT5; rasterToImage compressed branch calls setPixelsDXT(5) directly without unswizzle. All source header and size checks passed.',textures=results)
 (ROOT/'work/analysis/jam_font_previews.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(results,indent=2))
if __name__=='__main__':main()
