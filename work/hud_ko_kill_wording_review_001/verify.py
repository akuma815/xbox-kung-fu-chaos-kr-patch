"""Read-only fixed-baseline review checks. No write mode and no runtime claim."""
import json,hashlib,copy,struct,runpy,sys
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
A=R/'workspace/text/translation/hud_ko_kill_authored_001.json'
assert H(A.read_bytes())=='1383ed674ce4cc839d907f7d2bbffe2dc305add731d3312ddfeac16d820c0511'
a=json.loads(A.read_text(encoding='utf-8'))
for i in a['inputs']:assert H((R/i['path']).read_bytes())==i['sha256'],i['path']
c=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_text(encoding='utf-8'))
x=(R/'extracted/disc/default.xbe').read_bytes();assert H(x)==c['xbe_sha256']
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
expected=[('hud_ko','KO','KO',False,'k',2.0),('hud_kill','KILL','킬',True,'K',4.0),('hud_super_kill','SUPER KILL!!!','슈퍼 킬!!!',True,'S',8.0)]
def entry_check(e,ex):
 n,source,target,changed,token,width=ex
 assert (e['texture_name'],e['source_text_transcription'],e['draft_text'],e['text_changed'])==(n,source,target,changed)
 assert all(e[k] is False for k in ['human_approval','selected_for_build','distribution_eligible'])
 orig=next(z for z in c['assets'] if z['texture']['name']==n)
 assert e['texture']==orig['texture'] and e['source_asset']==orig['asset']
 t=e['texture'];assert H(txd)==e['source_asset']['sha256']
 raw=txd[t['struct_offset']:t['struct_offset']+t['struct_size']]
 assert H(raw)==t['struct_sha256']
 assert H(raw[-t['pixel_size']:])==t['pixel_sha256']
 png=R/e['source_png'];assert H(png.read_bytes())==e['source_png_sha256']
 im=Image.open(png).convert('RGBA');assert im.size==(t['width'],t['height']);assert H(im.tobytes())==t['rgba_sha256']
 assert (t['platform'],t['xbox_format'],t['mip_levels'])==(5,15,1)
 assert len(e['selection_records'])==(2 if n=='hud_super_kill' else 1)
 for sel in e['selection_records']:
  rec=sel['record'];assert rec in c[sel['table']]
  ev=rec['evidence'];b=x[ev['file_offset']:ev['file_offset']+ev['size']]
  assert b.hex()==ev['raw_hex'] and H(b)==ev['sha256']
 alpha=e['selection_records'][0]['record'];assert (alpha['token'],alpha['width_units'])==(token,width)
assert len(a['entries'])==3
for e,ex in zip(a['entries'],expected):entry_check(e,ex)
for f in c['format_strings']:
 ev=f['evidence'];b=x[ev['file_offset']:ev['file_offset']+ev['size']]
 assert b.hex()==ev['raw_hex'] and H(b)==ev['sha256']
 assert b==f['text'].encode('ascii')+b'\0'
required={'d k\n%dp','D k\n%dp','%d k C\n%dp','d K\n%dp','D K\n%dp','%d K C\n%dp','S\n%dp','K\n%dp'}
assert required <= {f['text'] for f in c['format_strings']}
cat=json.loads((R/'workspace/text/reports/draft_worklist_017.json').read_text(encoding='utf-8'))
for k,v in {'STAT_NUM_KNOCKDOWN_POINTS':'K.O. 점수','STAT_NUM_KILLS_POINTS':'처치 점수','STAT_LIVES_TAKEN':'죽인 수','COMBAT_RULE_SCORE':'죽인 수'}.items():
 assert next(e for e in cat['records'] if e['id']=='global_en:'+k)['draft_text']==v
# Reproduce latest bounded semantic evidence from raw original XBE; no --freeze.
v=runpy.run_path(str(R/'work/ko_kill_semantics_context_001/verify.py'),run_name='review_import')
assert v['make']()==(R/'work/ko_kill_semantics_context_001/evidence.json').read_bytes()
# Meaningful in-memory failure tests: category collapse, lost emphasis, false approval,
# selector substitution, native geometry change, missing second shared consumer.
mutations=[(0,'draft_text','킬'),(2,'draft_text','슈퍼 킬'),(1,'human_approval',True),(0,'text_changed',True)]
rejected=0
for i,k,value in mutations:
 e=copy.deepcopy(a['entries'][i]);e[k]=value
 try:entry_check(e,expected[i])
 except AssertionError:rejected+=1
 else:raise AssertionError('negative test accepted '+k)
for kind in ['selector','geometry','shared_consumer']:
 i=2;e=copy.deepcopy(a['entries'][i])
 if kind=='selector':e['selection_records'][0]['record']['token']='K'
 elif kind=='geometry':e['texture']['width']=128
 else:e['selection_records'].pop()
 try:entry_check(e,expected[i])
 except AssertionError:rejected+=1
 else:raise AssertionError('negative test accepted '+kind)
# Boundary fixtures are models of reviewed source rules, NOT new execution evidence.
category=lambda n:'none' if n<2 else 'DOUBLE' if n==2 else 'TRIPLE'
assert [category(n) for n in (0,1,2,3,4,99)]==['none','none','DOUBLE','TRIPLE','TRIPLE','TRIPLE']
assert [5*(n//5) for n in (4,5,9,10)]==[0,5,5,10]
event=lambda f1,f2:10 if f1 else 11 if f2 else 12
assert [event(a,b) for a,b in [(False,False),(False,True),(True,False),(True,True)]]==[12,11,10,10]
print('PASS: 7 pinned inputs; original XBE/TXD; 3 native structs, pixel/RGBA/PNG hashes; 4 selectors; protected source templates; current stats wording; regenerated semantic evidence; 7 rejected mutations; count and flag-priority boundaries. Read-only, not approval or runtime verification.')
