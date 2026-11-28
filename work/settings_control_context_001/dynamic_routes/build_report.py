import sys,re,json,hashlib
from pathlib import Path
ROOT=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/analysis/short_ui_consumers_001'))
import inspect_xbe as x
sha=lambda b:hashlib.sha256(b).hexdigest()
R={'scope':'Static source-only. No UI, emulator, settings, save or user-media access. Bounded ranges are not asserted to be exhaustive functions.','xbe_sha256':sha(x.b),'ranges':[],'tables':[],'sources':[],'records':[]}
for name,a,z in [('action_list_producer',0x13f740,0x13f849),('action_layout',0x13f850,0x13f964),('action_style_lookup',0x13854c,0x138569),('heading_caller',0x14f440,0x14f4a6),('heading_factory',0x15d2f0,0x15d354),('soundtrack_tag',0x14dbf0,0x14dc2d),('song_tag',0x14dcd0,0x14dd0e),('soundtrack_constructor',0x153110,0x1532b9),('soundtrack_value',0x1536b0,0x153759),('soundtrack_commit',0x153760,0x1537ce),('song_constructor',0x1537d0,0x153837),('song_value',0x153980,0x153a92),('toggle_constructor',0x153bf0,0x153dc5),('value_style_lookup',0x138294,0x1382b1),('keyed_factory',0x137fd0,0x138055),('raw_factory',0x138060,0x1380d3),('constructor_flags',0x136b90,0x136be7),('soundtrack_db_open',0x1d6e04,0x1d6e6a),('soundtrack_record',0x1d6e6a,0x1d6ee8),('song_name_return',0x1d7172,0x1d71df),('action_mapping',0xaf630,0xaf687)]:
 ds=list(x.md.disasm(x.blob(a,z-a),a));end=ds[-1].address+ds[-1].size
 assert end==z,(name,hex(end),hex(z))
 R['ranges'].append({'name':name,'start_va':hex(a),'end_va_exclusive':hex(z),'file_offset':x.off(a),'raw_hex':x.blob(a,z-a).hex(),'instructions':[{'va':hex(i.address),'file_offset':x.off(i.address),'bytes':i.bytes.hex(),'instruction':i.mnemonic+' '+i.op_str} for i in ds]})
for name,a,n in [('action_keys',0x360274,40),('button_keys',0x36029c,40),('soundtrack_vtable',0x2eaf60,72),('song_vtable',0x2eafa8,72),('database_path',0x2d3094,56),('mapping_standard',0x369150,120),('mapping_type2',0x3691c8,120)]:
 R['tables'].append({'name':name,'va':hex(a),'file_offset':x.off(a),'raw_hex':x.blob(a,n).hex()})
paths=[ROOT/'extracted/jam/global_en/strings.inf',ROOT/'extracted/jam/global_en/fontstyle.txt']
paths += [p for area in ['front_end_en','global_en'] for p in (ROOT/'extracted/jam'/area).glob('*.fes') if any(v in p.read_bytes() for v in [b'CONTROLLER',b'SOUNDTRACK',b'IDS_ACTION_'])]
for p in paths:
 b=p.read_bytes();R['sources'].append({'path':str(p.relative_to(ROOT)),'sha256':sha(b)})
 text=b.decode('utf-16') if b.startswith(b'\xff\xfe') else b.decode('ascii'); off=2 if b.startswith(b'\xff\xfe') else 0;enc='utf-16le' if off else 'ascii'
 for ln,l in enumerate(text.splitlines(keepends=True),1):
  lb=l.encode(enc)
  if any(t in l for t in ['IDS_ACTION_','IDS_CONTROLLER_','IDS_MUSIC_','CONTROLLER_CONFIG_','SOUNDTRACK','PadOneConfiguration','PadTwoConfiguration','PadThreeConfiguration','PadFourConfiguration']):
   assert b[off:off+len(lb)]==lb
   R['records'].append({'path':str(p.relative_to(ROOT)),'line':ln,'offset':off,'raw_hex':lb.hex(),'text':l.rstrip('\r\n')})
  off+=len(lb)
p=ROOT/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with p.open('rb') as f:f.seek(388517888);b=f.read(298937)
assert sha(b)=='8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406'
R['objects_extent']={'path':str(p.relative_to(ROOT)),'offset':388517888,'size':len(b),'sha256':sha(b)}
m=re.search(rb'CEnum\s+CONTROLLER_CONFIG\s*\{[^}]*\}',b);assert m
R['objects_extent']['controller_enum']={'member_offset':m.start(),'iso_offset':388517888+m.start(),'raw_hex':m.group().hex(),'text':m.group().decode('ascii')}
R['verified_xbe_unchanged']=sha((ROOT/'extracted/disc/default.xbe').read_bytes())==R['xbe_sha256']
(OUT/'report.json').write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf8')
assert json.loads((OUT/'report.json').read_text(encoding='utf8'))==R
print('Saved',len(R['ranges']),'ranges',len(R['records']),'source lines',len(R['sources']),'source hashes; XBE unchanged',R['verified_xbe_unchanged'])

