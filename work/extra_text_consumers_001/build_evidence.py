"""Read-only source audit; write/check only this work directory."""
from pathlib import Path
import sys,json,re,hashlib,struct
P=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'work/analysis/short_ui_consumers_001'))
from inspect_xbe import b,blob,off,dw,dis,va,string,refs
sha=lambda x:hashlib.sha256(x).hexdigest()
R=[('tokenizer',0x174370,0x1743f7),('tokenizer_byte_dispatch',0x174400,0x1744b8),('option_tag',0x14d2dd,0x14d385),('toggle_tag',0x14de90,0x14df4f),('option_factory',0x1501f0,0x15020e),('toggle_factory',0x150290,0x1502ae),('option_constructor',0x149690,0x149769),('toggle_constructor',0x153bf0,0x153cc9),('base_constructor',0x15cce0,0x15cd4b),('option_delegate',0x149900,0x14993a),('toggle_delegate',0x154610,0x15464a),('base_text_attribute',0x15d460,0x15d49a),('base_text_create',0x15cde1,0x15ce29),('toggle_init',0x1556f0,0x155720),('toggle_title_refresh',0x1555d0,0x1556ee),('toggle_style_states',0x155092,0x1550fb),('toggle_state_refresh',0x15524f,0x155266),('key_factory',0x137fd0,0x138055),('key_hash',0x1369e0,0x136a14),('lookup_and_missing',0x136a20,0x136ae2),('inf_key_hashing',0x136805,0x13687a),('text_constructor',0x136af0,0x136bed),('style_loader',0x137b20,0x137d0f),('style_index',0x138150,0x1384f5),('option_complete',0x149e00,0x149e26),('test_session_factory',0x185720,0x1857fd),('test_constructor',0x1676a0,0x167722),('test_iteration_init',0x167c30,0x167c54),('test_result_selector',0x1681a0,0x168212),('normal_loading_call',0x18c5c0,0x18c610),('other_factory_call',0x15c6e4,0x15c747)]
ev=[]
for name,a,z in R:
 ins=dis(a,z);ev.append(dict(name=name,start=hex(a),end=hex(z),file_offset=off(a),hex=blob(a,z-a).hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
units=json.loads((P/'work/remaining_text_population_001/new_prose_source_units.json').read_text('utf-8'))
literals=json.loads((P/'work/remaining_text_population_001/new_fes_literals.json').read_text('utf-8'))
inv=json.loads((P/'work/remaining_text_population_001/content_inventory.json').read_text('utf-8'))
src={}
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for u in units:
  if not u['path'].endswith('.fes'): continue
  f.seek(u['iso_offset']);raw=f.read(u['bytes']);assert sha(raw)==u['sha256'];assert raw==u['source'].encode('ascii');src[u['path']]=u
 for u in inv:
  if u['path']=='global_en.group/testload.fes':
   f.seek(u['iso_offset']);raw=f.read(u['bytes']);assert sha(raw)==u['sha256'];src[u['path']]={**u,'source':raw.decode('ascii')}
cat=json.loads((P/'workspace/text/source/global_en_strings.json').read_text('utf-8'))
inf=(P/cat['source_path']).read_bytes();assert sha(inf)==cat['source_sha256']
# Independently parse exact original UTF16 source keys and compare to catalog.
keys=re.findall(r'^([^\s=]+)\s*=\s*"',inf.decode('utf-16'),re.M)
assert keys==[x['key'] for x in cat['records']]
def h(s):
 n=0
 for c in s.encode('ascii'):n=(n*129+(c if c<128 else c-256))&0xffffffff
 return n
for q in literals:
 raw=src[q['path']]['source'].encode('ascii');v=q['value'];assert raw[q['offset']:q['offset']+len(v)]==v.encode('ascii')
 q.update(key_hash=hex(h(v)),exact_key_matches=[k for k in keys if k==v],hash_matches=[k for k in keys if h(k)==h(v)],missing_text='XXX'+v+'XXX',safe_attribute_payload_bytes=31)
 assert not q['hash_matches']
styles=(P/'extracted/jam/global_en/fontstyle.txt').read_bytes()
styleblocks=[m[0] for m in re.finditer(r'CFontStyleTemplate (\w+)\s*\{[^}]+}',styles.decode('ascii')) if m[1] in ['STYLE_TOGGLE_TITLE','STYLE_TOGGLE_TITLE_SELECT','STYLE_OPTION','STYLE_OPTION_COMPLETE']]
tables=[dict(va=hex(a),hex=blob(a,n).hex(),words=[hex(dw(x)) for x in range(a,a+n,4)]) for a,n in [(0x2e9a18,0x48),(0x2eb7e0,0x28),(0x2e6730,0x20),(0x18585c,24)]]
result=dict(source_xbe_sha256=sha(b),inf_sha256=sha(inf),fontstyle_sha256=sha(styles),source_units=src,literals=literals,styles=styleblocks,code=ev,tables=tables,result_names={hex(a):string(a) for a in [0x2e6ad0,0x2e6afc,0x2e6ae4]},scope='static bounded consumer audit; no runtime, edits, translation, or complete CFG claim')
out=HERE/'evidence.json';payload=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
if '--write' in sys.argv:
 with out.open('x',encoding='utf-8') as f:f.write(payload)
else:assert out.read_text('utf-8')==payload
# Independent instruction invariants, exact original bytes, source hashes, and signed-byte behavior.
assert blob(0x136aa0,5)==bytes.fromhex('660fbe2c19')
assert dw(0x2e9a24)==0x154610 and dw(0x2eb7ec)==0x149900
assert dw(0x2e674c)==0x1681a0 and dw(0x18585c+5*4)==0x1857c7
assert [((c if c<128 else c-256)&65535) for c in bytes.fromhex('eab080')]==[0xffea,0xffb0,0xff80]
assert (P/'extracted/disc/default.xbe').read_bytes()==b
print(json.dumps(dict(ranges=len(ev),literals=len(literals),source_units=len(src),independent_original_inf_keys=len(keys),hash_collisions=0,status='PASS')))
