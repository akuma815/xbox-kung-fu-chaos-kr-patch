import sys
sys.dont_write_bytecode=True
import verify007 as q
import copy,struct,subprocess,math
from pathlib import Path
R=q.ROOT; H=q.HERE; P=q.PROD; A=q.A
base=R/'work/font_delta_independent_verify_006'
acc=q.j(base/'acceptance.json')
for p,h in acc['report_pins'].items():q.req(q.sha((base/p).read_bytes())==h,'Accepted006 report pin')
for p,h in q.j(base/'accepted_pins.json').items():q.req(q.sha((R/p).read_bytes())==h,'Accepted006 source pin')
protected={p:q.sha(p.read_bytes()) for folder in [P,base,R/'work/font_delta_candidates_006',R/'work/remaining_source_wording_review_001'] for p in folder.rglob('*') if p.is_file()}
q.emit('supplemental_protected_before.json',{str(p):h for p,h in protected.items()})
abc=(A/'ornate/fe_font_ornate.abc').read_bytes(); pix=(A/'ornate/atlas.bc3').read_bytes();nat=(A/'ornate/fe_font_ornate.native_texture.bin').read_bytes();rs=q.v.parse_abc(abc)[1]
checks=[]
def rejected(label,fn):
 try:fn()
 except ValueError as e:checks.append(dict(test=label,rejected=str(e)))
 else:raise ValueError('Mutant accepted '+label)
old=(R/'work/font_delta_candidates_006/assets/ornate/atlas.bc3').read_bytes()
for kind in ['overlap','source','final','missing']:
 plan=copy.deepcopy(q.PLAN['ornate']['exact_asset_plans']['atlas.bc3'])
 if kind=='overlap':plan['writes'].insert(1,copy.deepcopy(plan['writes'][0]))
 if kind=='source':plan['writes'][0]['source_hex']='00'
 if kind=='final':plan['writes'][0]['final_hex']='00'
 if kind=='missing':plan['writes'].pop()
 rejected('Final write plan '+kind,lambda:q.validate_plan(old,pix,plan))
im=q.v.decode_bc3(pix,512,2048);found=False
for r in rs[:200]:
 box,_=q.v.sample_support(r)
 for y in range(box[1],box[3]):
  for x in range(box[0],box[2]):
   if im.getpixel((x,y))[3]==0:
    off=((y//4)*128+x//4)*16;b=bytearray(pix);b[off+8:off+12]=bytes.fromhex('ffff0000');block=q.v.decode_block(bytes(b[off:off+16]));idx=((y%4)*4+x%4)*4
    if block[idx:idx+3]!=bytes(im.getpixel((x,y))[:3]):found=True;break
  if found:break
 if found:break
q.req(found,'Transparent RGB fixture')
rejected('Inherited transparent RGB with alpha unchanged',lambda:q.family('ornate',{'atlas.bc3':bytes(b),'fe_font_ornate.native_texture.bin':nat[:116]+bytes(b)+nat[-12:]}))
# Code mutant replaces real half-texel support by nearest integer UV rectangle.
source=(P/'helpers.py').read_text();ns={};exec(compile(source,str(P/'helpers.py'),'exec'),ns)
mut=source.replace('math.floor(u*512-.5)','math.floor(u*512)').replace('math.floor(v*2048-.5)','math.floor(v*2048)').replace('math.floor(U*512-.5)+2','math.floor(U*512)+1').replace('math.floor(V*2048-.5)+2','math.floor(V*2048)+1')
mn={};exec(compile(mut,'<mutant-nearest-support>','exec'),mn)
q.req(all(ns['support'](r)==q.v.sample_support(r)[0] for r in rs),'Actual support agreement')
changed=sum(mn['support'](r)!=q.v.sample_support(r)[0] for r in rs);q.req(changed>0,'Sampling code mutant survives');checks.append(dict(test='Nearest support code mutant',rejected_by_records=changed))
# Code mutant swaps successful exact lookup with sentinel fallback, caught for absent code.
mut=source.replace("raise ValueError('Missing required glyph U+%04X; fallback forbidden'%c)",'return rs[0]');mn={};exec(compile(mut,'<mutant-fallback>','exec'),mn)
q.req(mn['lookup'](rs,0)!=None,'Lookup mutant fixture');rejected('Missing-glyph fallback code mutant',lambda:q.req(mn['lookup'](rs,0) is None,'Forbidden fallback'))
for slot in [-1,756,1.5]:rejected('Cell boundary '+str(slot),lambda slot=slot:q.v.cell_box(slot,28,36,512))
q.req(q.v.cell_box(755,28,36,512)==(476,1988,504,2024),'Last cell geometry')
# Independently derive the reviewed demand and float32 aggregate widths.
a=q.j(R/'workspace/text/translation/remaining_source_wording_authored_001.json');review=q.j(R/'work/remaining_source_wording_review_001/review.json');actual=q.j(A/'demand_metrics.json');styles=q.j(R/'work/analysis/ui_font_requirements_017.json')['style_evidence']
q.req(q.sha((R/'workspace/text/translation/remaining_source_wording_authored_001.json').read_bytes())=='b60f10b639f83c097016c64b9ea55554491f078b3908c868ab6766da4f422171','Authored source pin')
q.req(q.sha((R/'work/remaining_source_wording_review_001/review.json').read_bytes())=='64ef88fac6a2eec1e81c4c34fd0d0d0a6f470674065993082bdf442241f0ec20','Review pin')
fonts={'FONT_ORNATE':{q.v.record_cp(r):r for r in rs[1:]},'FONT_SIMPLE':{q.v.record_cp(r):r for r in q.v.parse_abc((R/'work/font_delta_candidates_006/assets/simple/fe_font_simple.abc').read_bytes())[1][1:]}}
before={q.v.record_cp(r) for r in q.v.parse_abc((R/'work/font_delta_candidates_006/assets/ornate/fe_font_ornate.abc').read_bytes())[1][1:]}
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
for k in (3,28,29):
 st=styles[str(k)];raw=bytes.fromhex(st['raw_hex']);src=(R/st['source_path']).read_bytes();off=st['byte_offset'];q.req(src[off:off+len(raw)]==raw and q.sha(raw)==st['sha256'],'Original fontstyle source bytes');q.req(st['scale']=={3:.8,28:.6,29:.85}[k] and st['font']==('FONT_ORNATE' if k==28 else 'FONT_SIMPLE'),'Source style binding')
metrics=[];missing=set();unknown=0
q.req(len(a['entries'])==len(review['entries'])==len(actual['rows'])==7,'Seven exact rows')
for authored,r,out in zip(a['entries'],review['entries'],actual['rows']):
 q.req(authored['id']==r['id']==out['id'] and authored['draft_text']==r['draft_text']==out['draft_text'] and r['styles']==out['styles'],'Exact wording styles join')
 if r['styles'] is None:
  unknown+=1;q.req(out['profiles'] is None and out['unknown_route_actual_width'] is None,'Unjoined font/width invented');continue
 for style,pr in zip(r['styles'],out['profiles']):
  family=pr['family'];scale={28:.6,29:.85,3:.8}[style];font=fonts[family];text=r['draft_text'];q.req(all(ord(c) in font for c in text),'Missing glyph')
  total=sum(sum(struct.unpack_from('<3h',font[ord(c)],16)[::2]) for c in text)
  width=f32(total*f32(scale));q.req(pr['max_width_range']==[width,width],'Independent ABC aggregate width')
  metrics.append(dict(id=r['id'],style=style,width=width,abc_aggregate=total,conditional=True))
  if style==28:missing.update(ord(c) for c in text if ord(c) not in before)
q.req(unknown==4 and sorted(missing)==[46108,50688],'Exact missing demand')
# Full producer replay is complementary; it only hashes older containers, never modifies them.
replay=subprocess.run([sys.executable,'-B',str(P/'build.py'),'--replay'],capture_output=True,text=True);q.req(replay.returncode==0,'Replay '+replay.stderr)
q.emit('supplemental_checks.json',dict(mutations=checks,metrics=metrics,unknown_font_routes=unknown,producer_replay=replay.stdout.strip(),baseline_acceptance_sha256=q.sha((base/'acceptance.json').read_bytes())))
after={p:q.sha(p.read_bytes()) for p in protected};q.req(protected==after,'Protected change');q.emit('supplemental_protected_after.json',{str(p):h for p,h in after.items()})
print('PASS supplemental',flush=True)
