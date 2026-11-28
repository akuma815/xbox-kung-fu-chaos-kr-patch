"""Fixed-input evidence checker, not a semantic classifier or runtime approval.
Run: python work/disc_error_wording_review_001/check.py
Writes nothing. Requires Pillow and Capstone. Expectations are a frozen review binding.
"""
import copy, hashlib, io, json
from pathlib import Path
from PIL import Image
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((HERE/'fixed_expectations.json').read_bytes())=='ac062407d2d3cd768722ad2035c471259db32a76fc0d2f03231e0501e553dd5b'
E=json.loads((HERE/'fixed_expectations.json').read_text())
P=ROOT/'workspace/text/translation/disc_error_bitmap_authored_001.json'
D=json.loads(P.read_text(encoding='utf-8-sig'))

def bound_fields(d):
    failures=[]
    if len(d.get('entries',[]))!=1: return ['entry_count']
    for key,value in E['entry'].items():
        if d['entries'][0].get(key)!=value: failures.append('entry.'+key)
    for key,value in E['evidence'].items():
        if d['source_consumer_evidence'].get(key)!=value: failures.append('evidence.'+key)
    return failures

assert sha(P.read_bytes())=='a5882ff196f19a09170beeb889f881bbcd44ee353c8d339d547b394bc302ca09'
assert not bound_fields(D)
for item in E['inputs']:
    assert sha((ROOT/item['path']).read_bytes())==item['sha256']
e=D['entries'][0]; asset=e['source_asset']
inventory=json.loads((ROOT/E['inputs'][0]['path']).read_text(encoding='utf-8-sig'))
assert [v for v in inventory if v['path']==asset['path']]==[asset]
png=(ROOT/e['source_png']).read_bytes()
with (ROOT/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
    f.seek(asset['offset']); payload=f.read(asset['size'])
assert payload==png
assert sha(png)==asset['sha256']==e['source_png_sha256']
im=Image.open(io.BytesIO(payload)); im.load()
assert (im.format,im.mode,im.size)==('PNG','RGB',(512,256))
assert sha(im.tobytes())==e['source_rgb_sha256']
x=(ROOT/'extracted/disc/default.xbe').read_bytes()
assert sha(x)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
f=D['source_consumer_evidence']['format_string']; off=f['file_offset']
raw=x[off:x.index(0,off)+1]
assert raw.hex()==f['raw_hex'] and sha(raw)==f['raw_sha256']
assert raw.count(bytes([92]))==1
md=Cs(CS_ARCH_X86,CS_MODE_32)
for name in ('wrapper','consumer'):
    r=D['source_consumer_evidence'][name]
    b=x[r['file_offset']:r['file_offset']+r['size']]
    assert b.hex()==r['raw_hex'] and sha(b)==r['sha256']
    ins=list(md.disasm(b,int(r['va'],16)))
    assert sum(i.size for i in ins)==r['size']
    assert ins[-1].address+ins[-1].size==int(r['end_exclusive'],16)
    actual=[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]
    assert actual==r['instructions'],name
# Each control exercises structured fields, with no candidate-file SHA gate.
# Semantic controls invalidate the binding to the reviewed fixed prose, not prove mistranslation.
controls=[]
def test(name, mutate, expected):
    d=copy.deepcopy(D); mutate(d); fails=bound_fields(d)
    assert expected in fails,(name,fails)
    controls.append({'name':name,'detected_by':expected})
test('asset_offset_changed',lambda d:d['entries'][0]['source_asset'].__setitem__('offset',1569959937),'entry.source_asset')
test('asset_identity_changed',lambda d:d['entries'][0].__setitem__('id','other'),'entry.id')
test('source_transcription_negated',lambda d:d['entries'][0].__setitem__('source_text_transcription','There is no problem.'),'entry.source_text_transcription')
test('draft_semantic_field_replaced',lambda d:d['entries'][0].__setitem__('draft_text','The disc is certainly damaged. Clean it and restart.'),'entry.draft_text')
test('draft_possibility_removed',lambda d:d['entries'][0].__setitem__('draft_text',d['entries'][0]['draft_text'].replace('\uc744 \uc218 \uc788\uc2b5\ub2c8\ub2e4','')),'entry.draft_text')
test('draft_or_changed_to_and',lambda d:d['entries'][0].__setitem__('draft_text',d['entries'][0]['draft_text'].replace('\uac70\ub098','\uace0')),'entry.draft_text')
test('false_human_approval',lambda d:d['entries'][0].__setitem__('human_approval',True),'entry.human_approval')
test('false_distribution_eligibility',lambda d:d['entries'][0].__setitem__('distribution_eligible',True),'entry.distribution_eligible')
test('raw_format_slash_duplicated',lambda d:d['source_consumer_evidence']['format_string'].__setitem__('raw_hex',raw.hex().replace('5c','5c5c',1)),'evidence.format_string')
test('consumer_guard_changed',lambda d:d['source_consumer_evidence']['consumer'].__setitem__('raw_hex','00'+d['source_consumer_evidence']['consumer']['raw_hex'][2:]),'evidence.consumer')
print(json.dumps({'result':'PASS_fixed_input_evidence_only','mutation_controls':controls,'whole_iso_rehashed':False,'semantic_approval':False,'runtime_verified':False},indent=2))
