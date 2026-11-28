"""Targeted changed-boundary checks, not additional generic lifetime models."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import importlib.util,json,struct,hashlib
from fixed_sprites import build,Reject,F32,F,U,SIZE
W=Path(__file__).resolve().parent;R=W.parents[1]
def rejects(fn):
    try:fn()
    except Reject:return
    raise AssertionError('Expected rejection')
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
old=module('frozen005',R/'work/ending_caption_builder_005/builder.py')
b=json.loads((R/'work/ending_caption_builder_005/asset_bindings.json').read_text(encoding='utf-8'))
a=old.Resource('ABC',0x20000000,7,'ABC',old.ABC_SHA,descriptor_address=0x21000000)
t=old.Resource('texture',0x22000000,11,'texture',old.TEX_SHA)
c=old.OwnedCaption().prepare(b,a,t,(1,1,5,6))
m,r=build(0x10000000,t.address,t.count-1)
for j,s in enumerate(r['sprites']):
    i=j//2;layer=s['layer'];old_s=c.s[f'glyph{i}']+(0x7c if layer=='shadow' else 4)
    old_g=c.s[f'glyph{i}:{layer} geometry'];ns=s['sprite_offset'];ng=s['geometry_offset']
    expected=bytearray(c.mem[old_s:old_s+0x78]);struct.pack_into('<I',expected,0x50,0x10000000+ng)
    assert m[ns:ns+0x78]==expected
    expected=bytearray(c.mem[old_g:old_g+0x68]);struct.pack_into('<3f',expected,0,s['x'],s['y'],0.)
    assert m[ng:ng+0x68]==expected
assert len(m)==2304 and len(r['sprites'])==10 and len(r['relocations'])==21
assert all(U(m,s['sprite_offset']+0x54)==0 for s in r['sprites'])
assert all(U(m,s['sprite_offset']+0x44)==0 for s in r['sprites'])
assert all(U(m,o) not in (a.address,a.descriptor_address) for o in range(0,SIZE,4))
for count in (65534.5,1.5,True,False,0,65535):rejects(lambda:build(0x10000000,0x22000000,count))
_,boundary=build(0x10000000,0x22000000,65534);assert boundary['texture_count_after_proposed_acquire']==65535
right=max(s['right'] for s in r['sprites'])
unrounded=right+0.000001
assert right<unrounded and F32(unrounded)==right
rejects(lambda:build(0x10000000,0x22000000,11,rect=(40,390,unrounded,450)))
assert len(build((1<<32)-SIZE,0x22000000,11)[0])==SIZE
assert len(build(0x10000000,(1<<32)-0x20,11)[0])==SIZE
rejects(lambda:build((1<<32)-SIZE+16,0x22000000,11))
rejects(lambda:build(0x10000000,(1<<32)-0x1c,11))
rejects(lambda:build(0x10000000,0x10000004,11))
rejects(lambda:build(0x10000000,0x22000000,11,text='자막'))
result={'scope':'Fixed data changed-boundary verification only; no native execution',
 'sprite_and_geometry_bytes_compared':2240,
 'comparison':'Frozen005 source-derived field values, with explicit authored XYZ and relocated geometry pointers',
 'fractional_reference_counts':'REJECTED before construction; integer65534 accepted',
 'float32_strict_fit':'Checked after input and geometry storage rounding; double-only fit regression rejected',
 'exclusive_address_end_2_pow_32':'Accepted for arena and texture descriptor; overruns rejected',
 'borrowed_ABC_pointers':0,'native_lookup_or_layout_calls':0,
 'runtime_verified':False,'builder_sha256':hashlib.sha256((W/'fixed_sprites.py').read_bytes()).hexdigest()}
data=json.dumps(result,indent=2)+'\n';p=W/'fixed_sprite_checks.json'
if '--check' in sys.argv:assert p.read_text()==data
else:
    p.write_text(data)
print(json.dumps(result,indent=2))
