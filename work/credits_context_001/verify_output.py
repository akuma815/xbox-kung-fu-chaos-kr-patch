"""Readback cross-check using independently authored source parser; no source writes."""
from pathlib import Path
import importlib.util,json,hashlib,struct,copy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('independent_credits',HERE/'independent/verify_sources.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(c):
 for lang,digest in m.EXPECTED.items():
  raw=(ROOT/f'extracted/jam/front_end_{lang}/credits.inf').read_bytes();ind=m.parse(raw,digest);a=c['languages'][lang]
  assert (HERE/f'credits_{lang}.source.bin').read_bytes()==raw
  assert a['sha256']==digest and a['size']==len(raw)
  assert a['physical_rows']==ind['physical_rows'] and a['display_slots']==ind['display_rows']
  assert a['total_extent']==ind['extent'] and a['max_scroll']==ind['max_scroll']
  assert len(a['rows'])==len(ind['rows'])
  offset=2;display={r['row']:r for r in ind['display']}
  for n,(row,text) in enumerate(zip(a['rows'],ind['rows']),1):
   expected=(text+'\r\n').encode('utf-16le')
   assert row['line']==n and row['offset']==offset and row['source_text']==text
   assert row['size']==len(expected) and bytes.fromhex(row['raw_hex'])==expected
   assert row['line_ending']=='\r\n' and row['emitted']==(n in display)
   assert row['id']==f'front_end_{lang}/credits.inf@{offset:08x}'
   if n in display:
    d=display[n];assert row['body']==d['text'] and row['utf16_units']==d['units'] and row['style']['font']==d['font'] and row['style']['scale']==d['scale'] and row['y_before']==d['y']
    name={0:'ornate',2:'simple'}[d['font']];abc=(ROOT/f'extracted/jam/global_en/fe_font_{name}.abc').read_bytes();count=struct.unpack_from('<I',abc,24)[0]
    metrics={}
    for i in range(1,count):
     bearing,w,advance,code=struct.unpack_from('<hhhH',abc,44+i*24);metrics[code]=bearing+advance
    width=sum(metrics[ord(ch)] for ch in d['text'])*d['scale']
    assert row['metric_width']==width and row['within_width_490']==(width<=490)
   offset+=len(expected)
  assert offset==len(raw)
 for rel,digest in c['protected_inputs'].items():assert sha((ROOT/rel).read_bytes())==digest
 assert c['consumer']['width']==490 and c['consumer']['timing_constant_0x30aa04']==60
 assert c['distribution_eligible'] is False and c['runtime_verified'] is False
c=json.loads((HERE/'context.json').read_bytes());check(c)
mutations=[]
for label,edit in [('offset',lambda c:c['languages']['en']['rows'][0].update(offset=4)),('legal_text',lambda c:c['languages']['en']['rows'][25].update(source_text='changed')),('raw_hex',lambda c:c['languages']['en']['rows'][1].update(raw_hex='')),('display_slot_count',lambda c:c['languages']['en'].update(display_slots=365)),('style_font',lambda c:c['languages']['en']['rows'][21]['style'].update(font=2)),('width',lambda c:c['languages']['de']['rows'][160].update(metric_width=490)),('trailing_space',lambda c:c['languages']['en']['rows'][5].update(body='')),('source_digest',lambda c:c['languages']['fr'].update(sha256='0'*64))]:
 d=copy.deepcopy(c);edit(d)
 try:check(d)
 except AssertionError:mutations.append(label)
 else:raise AssertionError('Mutation not detected '+label)
r={'status':'PASS','scope':'Generated context cross-checked with independently authored source parser and separately calculated ABC widths; coordinated by context author, not a second editorial review.','context_sha256':sha((HERE/'context.json').read_bytes()),'rejected_metadata_mutations':mutations,'all_three_raw_copies_equal':True,'all_rows_and_metrics_equal':True,'limits':'No runtime or Korean-layout proof; no target authoring validator.'}
b=(json.dumps(r,indent=2)+'\n').encode();out=HERE/'output_verification.json'
if out.exists():assert out.read_bytes()==b
else:
 with out.open('xb') as f:f.write(b)
print(b.decode())
