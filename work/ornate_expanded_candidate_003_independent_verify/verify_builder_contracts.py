"""Separate read-only builder reproduction/negative-fixture harness.
This executes the frozen builder in memory; it is not the independent decoding oracle.
All reports are written beside this harness, never inside the candidate.
"""
from pathlib import Path
import copy, hashlib, importlib.util, json, struct, sys, time
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
BUILDER=ROOT/'work/ornate_expanded_candidate_003/build_candidate.py'
ASSETS=BUILDER.parent/'assets'
assert hashlib.sha256(BUILDER.read_bytes()).hexdigest()=='7e7094b3c39097859e481e33f615bd8db324779c0be066cd4764adc11c3e0f2e'
spec=importlib.util.spec_from_file_location('frozen_candidate_builder',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
tests=[]
def reject(name,call):
    try:call()
    except (ValueError,struct.error,OverflowError):tests.append({'name':name,'outcome':'rejected'});return
    raise AssertionError('Unexpected acceptance: '+name)
started=time.time()
p1,r1=m.build_data();p2,r2=m.build_data()
assert p1==p2
assert set(p1)=={p.name for p in ASSETS.iterdir() if p.is_file()}
for name,data in p1.items():assert data==(ASSETS/name).read_bytes()
tests.append({'name':'Two complete in-memory builds equal frozen10 outputs byte-for-byte','outcome':'pass'})
for i in (-1,756,65536):reject('Out-of-capacity slot '+str(i),lambda i=i:m.slot_xy(i))
assert m.slot_xy(755)==(476,1988)
tests.append({'name':'Last legal slot755 bounded','outcome':'pass'})
source=bytes(512*2048);o=512*512;n=16
w={'offset':o,'length':n,'expected_sha256':m.sha(source[o:o+n]),'data':bytes(n)}
reject('Overlapping cell writers',lambda:m.apply_writes(source,[w,w]))
for name,patch in [('Protected original write',{'offset':0}),('Out of range write',{'offset':len(source)}),('Negative offset',{'offset':-16}),('Zero length',{'length':0}),('Payload length mismatch',{'data':bytes(15)}),('Wrong expected bytes',{'expected_sha256':'0'*64})]:
    bad=w|patch
    reject(name,lambda bad=bad:m.apply_writes(source,[bad]))
records=m.records(p1['fe_font_ornate.abc'])
reject('Required absent U+FFFF must not fallback',lambda:m.strict_lookup(records,65535))
reject('Truncated ABC',lambda:m.records(p1['fe_font_ornate.abc'][:-1]))
corrupt=bytearray(records[1]);struct.pack_into('<f',corrupt,0,float('nan'))
reject('Nonfinite UV',lambda:m.validate_uv(corrupt))
corrupt2=bytearray(records[1]);struct.pack_into('<f',corrupt2,8,0)
reject('Inverted UV',lambda:m.validate_uv(corrupt2))
original=m.records((ROOT/m.ORIGINAL_ABC).read_bytes());base=m.records((ROOT/m.BASE/'ornate/fe_font_ornate.abc').read_bytes())
corrupted=list(records);target=next(i for i,r in enumerate(corrupted[1:],1) if struct.unpack_from('<f',r,4)[0]>0)
mut=bytearray(corrupted[target]);oldv=struct.unpack_from('<f',mut,4)[0]*4
struct.pack_into('<f',mut,4,oldv*511/2047);corrupted[target]=bytes(mut)
reject('Historical H-minus-one preservation mutation',lambda:m.validate_preserved_records(original,base,corrupted))
font=m.ImageFont.truetype(str(m.FONT_DEFAULT),m.FONT_SIZE)
with m.TTFont(m.FONT_DEFAULT) as ft:cmap=ft.getBestCmap()
reject('Missing font glyph surrogate',lambda:m.raster(font,0xD800,cmap))
reject('Empty whitespace raster',lambda:m.raster(font,32,cmap))
oldcap=m.CAPACITY;m.CAPACITY=286
try:reject('Actual demanded287 cells exceed reduced capacity286',lambda:m.build_data())
finally:m.CAPACITY=oldcap
oldheight=m.HEIGHT;m.HEIGHT=512
try:reject('Native expansion inconsistent with capacity',lambda:m.build_data())
finally:m.HEIGHT=oldheight
report={'status':'PASS_READ_ONLY_BUILDER_CONTRACTS','builder_sha256':m.sha(BUILDER.read_bytes()),'manifest_sha256':m.sha((ASSETS/'manifest.json').read_bytes()),'test_count':len(tests),'tests':tests,'reproduced_payload_hashes':{n:m.sha(b) for n,b in p1.items()},'elapsed_seconds':round(time.time()-started,2),'scope':'This harness deliberately executes the frozen generator only in memory. Independent decoder/parser verification remains in verify_ornate003_independent.py; no candidate output or source writes.'}
out=HERE/'builder_contract_verification.json'
if out.exists():raise FileExistsError('Refusing existing report')
out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('PASS',len(tests),'tests; complete build reproduced twice;',out)
