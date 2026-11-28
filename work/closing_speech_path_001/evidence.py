from inspect import *
W=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
e=json.loads((ROOT/'work/non_title_subtitle_plan_001/evidence.json').read_bytes());sample=next(x for x in e['speech'] if x['path']=='adventure_closing_scene_en.streams')
inv=json.loads((ROOT/'work/analysis/disc_inventory.json').read_bytes())
def find(x):
 if isinstance(x,dict):
  if x.get('path')=='default.xbe' and 'size' in x:return x
  for v in x.values():
   r=find(v)
   if r:return r
 if isinstance(x,list):
  for v in x:
   r=find(v)
   if r:return r
entry=find(inv);print('entry',entry)
orig=next((ROOT/'original').glob('*.iso'));cur=next((ROOT/'build/poc_integrated_1010_009').glob('*.iso'))
# Original inventory supplies exact extents; current comparison is same-extent only, not a new disc-tree audit.
comparisons=[]
for path,o,n in [('adventure_closing_scene_en.streams',22917120,391168),('default.xbe',entry.get('offset',entry.get('sector',0)*2048),entry['size'])]:
 with orig.open('rb') as f:f.seek(o);a=f.read(n)
 with cur.open('rb') as f:f.seek(o);c=f.read(n)
 comparisons.append(dict(path=path,iso_offset=o,size=n,source_sha256=sha(a),iso009_sha256=sha(c),equal=a==c))
 if path.endswith('streams'):
  assert sha(a)==sample['sha256']
  for m in sample['members']:assert sha(a[m['offset']:m['offset']+m['size']])==m['sha256']
ranges=[('outro_caller',0x12d0c0,0x12d25c),('outro_selection',0xb6070,0xb647d),('scene_suffix',0xb5da0,0xb5dd9),('request_start',0xb4b60,0xb4c65),('interrupt',0xb4db0,0xb4df9),('handle_presence',0xb4e50,0xb4e8c),('stream_request',0x1a6b50,0x1a6d21),('resident_lookup',0x1a7ca0,0x1a7cde),('name_hash',0x19e7b0,0x19e7e7),('start_and_completion',0x1a3a90,0x1a3b77),('hud_subtitle_update',0x170040,0x170224),('load_name_queue',0x1944f0,0x1945a5),('adventure_dispatch',0x7241e,0x72456),('speech_registration',0x225900,0x22595c)]
out={'scope':'static-only; no product modification or runtime verification','original_xbe_sha256':sha(b),'sections':secs,'comparisons_same_inventory_extents':comparisons,'sample_archive':sample,'ranges':[],'tables':[]}
for name,a,z in ranges:
 raw=b[off(a):off(z)];out['ranges'].append(dict(name=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a),size=len(raw),sha256=sha(raw),iso009_equal=raw==c[off(a):off(z)],hex=raw.hex(),disassembly=dis(a,z)))
for name,a,n in [('adventure_closing_variants',0x364cc8,40),('adventure_closing_suffix',0x364834,12),('load_formats',0x34f924,24)]:
 raw=b[off(a):off(a)+n];out['tables'].append(dict(name=name,va=hex(a),file_offset=off(a),iso009_equal=raw==c[off(a):off(a)+n],hex=raw.hex(),words=list(struct.unpack('<'+'I'*(n//4),raw))))
s=json.dumps(out,indent=2)+'\n';dest=W/'evidence_pinned.json'
if '--check' in sys.argv:assert dest.read_text()==s;print('PASS reproducible evidence')
else:
 with dest.open('x') as f:f.write(s)
print(json.dumps(comparisons,indent=2))


