from inspect import *
W=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
pins={n:sha((W/n).read_bytes()) for n in ['REPORT.md','evidence_pinned.json','ADDENDUM_002.md','bridge_evidence_002.json','verify_bridge_002.py','inspect.py']}
images={}
for n in ['009','010']:
 p=next((ROOT/('build/poc_integrated_1010_'+n)).glob('*.iso'))
 with p.open('rb') as f:f.seek(91541504);images[n]=f.read(len(b))
ranges=[('controller_create',0x16fe70,0x16ff90),('controller_destroy',0x16ff90,0x16ffd5),('controller_set_pending',0x16ffe0,0x17003a),('controller_update',0x170040,0x170224),('controller_submit',0x170230,0x17032c),('hud_allocate_controller',0x16b023,0x16b044),('hud_destroy_controller',0x16b4f8,0x16b512),('hud_update_controller',0x16b570,0x16b5d9),('hud_submit_controller',0x16c270,0x16c2dc),('training_block_caller',0x199837,0x19984f),('training_count_caller',0x199b89,0x199ba1),('training_wood_caller',0x1d27ac,0x1d27db),('wrapper_id_constructor',0x1a3a20,0x1a3a8d),('wrapper_update',0x1a3b30,0x1a3c2a),('wrapper_unlink_free',0x1a6409,0x1a64ae),('voice_unlink_free',0x1a64ae,0x1a655e),('text_key_factory',0x137fd0,0x138055),('text_raw_factory',0x138060,0x1380d3),('text_string_ownership',0x136af0,0x136bed),('text_destroy',0x136df0,0x136e4b),('text_submit',0x137030,0x137102),('hud_style_binding',0x137b85,0x137ba2)]
e={'scope':'single adventure four-star outro; ownership/removal design; no patch','frozen_prior_sha256':pins,'source_xbe_sha256':sha(b),'image_xbe_sha256':{n:sha(x) for n,x in images.items()},'comparison':'original inventory same XBE extent only, not full ISO verification','ranges':[],'strings':[]}
for name,a,z in ranges:
 raw=b[off(a):off(z)];e['ranges'].append(dict(name=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a),sha256=sha(raw),image_equal={n:raw==x[off(a):off(z)] for n,x in images.items()},hex=raw.hex(),disassembly=dis(a,z)))
for v in [0x303120,0x2dc9f0,0x2d928c,0x2d9274,0x2e4960,0x2ef76c]:
 o=off(v);raw=b[o:b.index(0,o)+1];e['strings'].append(dict(va=hex(v),file_offset=o,text=raw[:-1].decode(),sha256=sha(raw),image_equal={n:raw==x[o:o+len(raw)] for n,x in images.items()}))
assert all(all(r['image_equal'].values()) for r in e['ranges']+e['strings'])
s=json.dumps(e,indent=2)+'\n';out=W/'ownership_evidence_003.json'
if '--check' in sys.argv:assert out.read_text()==s
else:
 with out.open('x') as f:f.write(s)
print('PASS 22 source code ranges and 6 strings identical at pinned ISO009/010 extents; frozen prior artifacts unchanged')
