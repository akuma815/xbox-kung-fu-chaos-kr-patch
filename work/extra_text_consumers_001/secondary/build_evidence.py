import sys,runpy,json,hashlib,struct
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
h=runpy.run_path(str(D/'inspect_secondary.py'));globals().update({k:v for k,v in h.items() if not k.startswith('__')})
regions=[('load_status',0x175020,0x1750e0),('load_error_producer',0x1a14a0,0x1a154d),('load_error_wrapper',0x177e20,0x177e5e),('load_error_render',0x177e60,0x17800f),('surface_description',0x2bed90,0x2bee38),('file_to_surface',0x232bd4,0x232c24),('file_read',0x2374af,0x237574),('image_decode_and_blit',0x232b1e,0x232bd4),('movie_loader',0x1d0140,0x1d025c),('movie_callsite',0x139e60,0x139eeb),('language_select',0x174ac0,0x174b88),('language_api',0x1d7c8d,0x1d7cc7),('region_api',0x1d7b93,0x1d7bbb),('frontend_queue',0x1487c0,0x148834),('archive_name_queue',0x1944f0,0x1945f9)]
regions += [('video_factory',0x14d42d,0x14d4ec),('video_constructor',0x139cb0,0x139d30),('video_filename_handler',0x13a140,0x13a1a5),('video_filename_init',0x139e54,0x139eb3)]
assert dw(0x2eeba8+12)==0x13a140
assert string(0x2eeda8)=='filename'
assert string(0x2eb5b8)=='VIDEO'
records=[];out=[]
for name,a,z in regions:
 data=blob(a,z-a);ins=list(md.disasm(data,a));end=ins[-1].address+ins[-1].size
 assert end==z,(name,hex(end),hex(z))
 rec={'name':name,'va':hex(a),'end_va_exclusive':hex(z),'file_offset':off(a,len(data)),'sha256':hashlib.sha256(data).hexdigest(),'original_hex':data.hex()};records.append(rec)
 out.append('\n## '+name+'\n')
 for i in ins:out.append(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic:8} {i.op_str}')
strings={hex(v):string(v) for v in [0x2e46d0,0x2e4824,0x2e4828,0x2e482c,0x2e4830,0x2e4844,0x2d9560,0x2dcadc,0x2dcad0,0x2dcac4]}
table=[{'slot':hex(v),'target':hex(dw(v)),'string':string(dw(v)) if dw(v) else None} for v in range(0x34f924,0x34f93c,4)]
checks=[]
def rel(a,target):
 raw=blob(a,5);assert raw[0]==0xe8;actual=a+5+struct.unpack('<i',raw[1:])[0];assert actual==target;checks.append({'call':hex(a),'target':hex(target),'bytes':raw.hex(),'independent_rel32_check':True})
for a,v in [(0x1a14e2,0x208428),(0x1a14f5,0x177e60),(0x177f4f,0x232bd4),(0x232bea,0x2374af),(0x232c0e,0x232b1e),(0x139eae,0x1d0140),(0x148825,0x1944f0)]:rel(a,v)
assert struct.unpack('<I',blob(0x1a14dd,4))[0]==0x2e46d0
assert struct.unpack('<I',blob(0x1d01a6,4))[0]==0x2e482c
assert blob(0x1d0173,5)==bytes.fromhex('83f8ff7554')
assert strings['0x2d9560']=='%s%s_%s.wmv'
assert [dw(v) for v in range(0x174db8,0x174dc8,4)]==[0x174b30,0x174b42,0x174b34,0x174b3b]
scope_path=D.parents[1]/'remaining_text_population_001/disc_scope.json'
scope_bytes=scope_path.read_bytes()
assert hashlib.sha256(scope_bytes).hexdigest()=='e5732b9fc538828b32bb72e1360bf3c9fb0e358ab214bb2b0decef8bb07d7262'
paths={r['path'] for r in json.loads(scope_bytes)}
assert 'global_ja.group' not in paths
assert {'global_en.group','global_de.group','global_fr.group','front_end_ja.group','video/warning_en.wmv'} <= paths
assert {x for x in paths if x.startswith('loadfail/') and x.endswith('.png')}=={'loadfail/load_error_en.png','loadfail/load_error_de.png','loadfail/load_error_fr.png'}
expected={
 'machine_evidence.json':json.dumps({'source_xbe_sha256':hashlib.sha256(b).hexdigest(),'regions':records,'strings':strings,'archive_templates':table,'independent_checks':checks},indent=2),
 'disassembly.txt':'\n'.join(out)
}
assert sys.argv[1:] in ([],['--write']), 'usage: build_evidence.py [--write]'
if '--write' in sys.argv:
 for name in expected:
  assert not (D/name).exists(), f'Refusing to overwrite existing artifact: {name}'
 for name,content in expected.items():
  with (D/name).open('x',encoding='utf8',newline='') as f:f.write(content)
else:
 for name,content in expected.items():
  assert (D/name).read_text(encoding='utf8')==content, f'Artifact mismatch: {name}'
print(f'PASS: {len(records)} contiguous instruction regions, source hash, {len(checks)} independent rel32 calls, original-byte branch/string/table checks, pinned disc membership; mode={"create-only" if "--write" in sys.argv else "read-only verification"}')
