import sys,json,hashlib,struct
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/integrated_image_independent_verify_007'))
import verify as v
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
plan=J('work/movie_grade_native_plan_001/source_and_noop.json'); N=[e['name'] for e in plan['english']]
manifest_path='build/poc_integrated_1010_008/manifest.json';m=J(manifest_path)
assert H((R/manifest_path).read_bytes())=='e49eca7f687accd5a04e1657a5b75808861c2cbc4ffb8f2db15d4b8a62657aa5'
iso=R/'build/poc_integrated_1010_008'/m['artifact'];assert iso.stat().st_size==m['bytes']==3482644480
assert m['sha256']=='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56'
rep='work/integrated_image_independent_verify_008/FINAL_REPORT.md';assert H((R/rep).read_bytes())=='285cad606e1902139935ab52f79453b92367d2fa6c44212afc691934d09055db'
files,_=v.filesystem(iso)
def extent(name):
 e=files[name]
 with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
 assert len(b)==e['size'];return b
jam=extent('global_en.group');txd=(R/'work/integrated_development_image_008/global_en.txd').read_bytes()
assert jam==(R/'work/integrated_development_image_008/global_en.group').read_bytes()
a,z=v.member(jam);assert jam[a:z]==txd
xbe=extent('default.xbe');original=(R/'extracted/disc/default.xbe').read_bytes();c=J('work/hud_graphics_consumer_context_001/context.json')
assert H(original)==c['xbe_sha256']
checks=[]
def evcheck(label,ev):
 a=ev['file_offset'];raw=bytes.fromhex(ev['raw_hex']);assert original[a:a+len(raw)]==xbe[a:a+len(raw)]==raw
 if 'sha256' in ev:assert H(raw)==ev['sha256']
 checks.append(dict(label=label,file_offset=a,size=len(raw),sha256=H(raw),same_original_and_ISO008=True))
for label,e in c['evidence'].items():evcheck(label,e)
for label,e in c['jump_tables'].items():evcheck(label,e)
for row in c['banner27']:evcheck('banner enum '+str(row['enum']),row['evidence'])
for i,e in enumerate(J('work/film_banner_native_plan_001/additional_consumer_evidence.json')):evcheck('sprite supplement '+str(i),e)
u=lambda o:struct.unpack_from('<I',original,o)[0]
ss=[struct.unpack_from('<9I',original,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(va):
 for s in ss:
  if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
 raise ValueError(hex(va))
wp='workspace/text/reports/graphics_wording_worklist_008.json';assert H((R/wp).read_bytes())=='934294a5cd1ba98411e31dfbb4b020a137513d282ead389e4c511da6e6d37790'
wording=J(wp); authored=J('workspace/text/translation/hud_banner_authored_001.json');cat=J(authored['catalog_path'])
assert H((R/authored['catalog_path']).read_bytes())==authored['catalog_sha256']
def walk(x):
 if isinstance(x,dict):
  if x.get('source_key','').startswith('IDS_STORY_SCORE_'):yield x
  else:
   for y in x.values():yield from walk(y)
 elif isinstance(x,list):
  for y in x:yield from walk(y)
gs={e['source_key']:e for e in walk(cat)};terms=[];sem=J('work/hud_banner_wording_review_001/semantic_review.json')
for i,asset in enumerate(plan['english']):
 name=asset['name'];entry=next(e for e in wording['entries'] if e['id'].endswith(':'+name)); review=next(e for e in sem['entries'] if e['texture_name']==name)
 key='IDS_STORY_SCORE_'+['FIVE','FOUR','THREE','TWO','ONE'][i];assert gs[key]['draft_text']==entry['draft_text']==review['draft_text_reviewed_unchanged']
 for pk,hk in [('source_png','source_png_sha256'),('proposal_path','proposal_sha256'),('review_path','review_sha256')]:assert H((R/entry[pk]).read_bytes())==entry[hk]
 row=c['banner27'][15+i];assert row['texture']==name;ptr,w,h,anim=struct.unpack('<IffI',bytes.fromhex(row['evidence']['raw_hex']));p=off(ptr);raw=original[p:original.index(0,p)+1];assert raw[:-1].decode('ascii')==name and xbe[p:p+len(raw)]==raw
 s=asset['current']['native_txd_offset'];size=92+asset['format']['payload_bytes'];assert H(txd[s:s+size])==asset['native_sha256']
 # All animation programs are bounded by the next known program start; preserve exact data, not guessed timing.
 starts=sorted(set(struct.unpack('<IffI',bytes.fromhex(r['evidence']['raw_hex']))[3] for r in c['banner27']))
 end=next(n for n in starts if n>anim);q=off(anim);rawanim=original[q:q+end-anim];assert rawanim==xbe[q:q+len(rawanim)]
 terms.append(dict(name=name,wording=entry['draft_text'],grade=5-i,enum=15+i,catalog_key=key,catalog_id=gs[key]['id'],human_approval=False,source_record=row,lookup_name=dict(va=hex(ptr),file_offset=p,raw_hex=raw.hex(),sha256=H(raw)),native_dimensions=[asset['format']['width'],asset['format']['height']],consumer_base_dimensions=[w,h],base_scale_from_native=[w/asset['format']['width'],h/asset['format']['height']],animation=dict(va=hex(anim),end_exclusive_va=hex(end),file_offset=q,bytes=len(rawanim),sha256=H(rawanim),raw_hex=rawanim.hex(),interpretation='bounded program data only; includes potential inter-program padding, not a proven record count or runtime duration'),current_payload_iso_offset=files['global_en.group']['sector']*2048+asset['current']['payload_jam_offset']))
ins={int(i['va'],16):i for i in c['evidence']['banner_dispatch']['instructions']}
for addr,value in [(0x16bb64,19),(0x16bb55,18),(0x16bb41,17),(0x16b9a1,16),(0x16bb28,15)]:assert ins[addr]['operands']==f'eax, {hex(value)}'
out=dict(current_ISO=dict(path=str(iso.relative_to(R)),sha256_inherited_independent=m['sha256'],whole_iso_rehashed=False,manifest_sha256=H((R/manifest_path).read_bytes()),independent_report_sha256=H((R/rep).read_bytes()),named_group=files['global_en.group'],named_xbe=files['default.xbe'],group_sha256=H(jam),txd_sha256=H(txd),xbe_sha256=H(xbe),exact_combined_group_embedded=True),terms=terms,source_and_current_code_checks=checks,source_evidence_paths=['work/hud_graphics_consumer_context_001/context.json','work/film_banner_native_plan_001/additional_consumer_evidence.json','work/hud_banner_wording_review_001/semantic_review.json',authored['catalog_path']],limits=['Static asset/lookup/queue only; locale loading, residency, GPU blend/filter/tint, animation readability and normal-play reachability NOT_RUN.','All five working terms remain unchanged and not human-approved; unrelated lights approval does not apply.'])
if (O/'current008_and_consumer.json').exists():assert json.loads((O/'current008_and_consumer.json').read_text('utf8'))==json.loads(json.dumps(out)), 'frozen consumer mismatch'
else:
 with (O/'current008_and_consumer.json').open('x',encoding='utf8')as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(json.dumps({'current_group':files['global_en.group'],'checked_code_slices':len(checks),'terms':[{k:t[k] for k in ['name','grade','native_dimensions','consumer_base_dimensions','base_scale_from_native','current_payload_iso_offset']} for t in terms]},indent=2))
