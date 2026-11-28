from pathlib import Path
import hashlib,json,shutil,struct
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); R=P/'work/isolated_xemu_launch_001'; I=R/'instance'
I.mkdir(); (I/'screenshots').mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(p):
 for a in [p,*p.parents]:
  if a.exists() and a.lstat().st_file_attributes & 0x400:raise ValueError('Reparse '+str(a))
 if p.exists() and p.is_file() and p.stat().st_nlink!=1:raise ValueError('Hardlink '+str(p))
assets=[(Path(r'H:\xemu-win-release\xemu.exe'),'xemu.exe','7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7'),(Path(r'H:\xemu-win-release\bios_retail_4627.bin'),'bios.bin','3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c'),(Path(r'H:\xemu-win-release\mcpx_1.0.bin'),'mcpx.bin','e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335')]
s=json.loads((P/'docs/development_selection_017.json').read_text()); assets.append((P/s['artifact'],'selected017.iso',s['sha256']))
records=[]
for src,name,expected in assets:
 safe(src);safe(I);assert sha(src)==expected
 dst=I/name
 with src.open('rb') as f,dst.open('xb') as o:shutil.copyfileobj(f,o,8*1024*1024)
 safe(dst);assert sha(dst)==expected
 records.append(dict(source=str(src),destination=str(dst),sha256=expected,size=dst.stat().st_size,hardlinks=dst.stat().st_nlink))
# Read-only PE import inspection, never load or run the executable.
b=(I/'xemu.exe').read_bytes();pe=struct.unpack_from('<I',b,60)[0];n=struct.unpack_from('<H',b,pe+6)[0];opt=pe+24;optsize=struct.unpack_from('<H',b,pe+20)[0];dd=opt+(112 if struct.unpack_from('<H',b,opt)[0]==0x20b else 96);sections=[]
for k in range(n):
 o=opt+optsize+40*k;vs,va,sz,raw=struct.unpack_from('<IIII',b,o+8);sections.append((va,max(vs,sz),raw))
def off(rva):
 for va,sz,raw in sections:
  if va<=rva<va+sz:return raw+rva-va
 raise ValueError(rva)
imports=[];rva=struct.unpack_from('<I',b,dd+8)[0];q=off(rva)
while any(b[q:q+20]):
 nr=struct.unpack_from('<I',b,q+12)[0];z=off(nr);imports.append(b[z:b.index(b'\0',z)].decode());q+=20
(R/'PREPARED_ASSETS.json').write_text(json.dumps(records,indent=2));(R/'PE_IMPORTS.json').write_text(json.dumps(imports,indent=2))
print(json.dumps({'assets':records,'imports':imports},indent=2))
