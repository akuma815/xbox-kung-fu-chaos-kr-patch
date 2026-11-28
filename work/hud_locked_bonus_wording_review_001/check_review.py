"""Read-only fixed-input verification; negative controls exist in memory only."""
import copy,hashlib,json,runpy,sys,struct
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED_REVIEW='93f7508b1b65d5a43d2c036533244b9572201d148f7d3c64e3171253e9e5257b'
assert sha((O/'review.json').read_bytes())==EXPECTED_REVIEW,'Review artifact changed'
v=json.loads((O/'review.json').read_text(encoding='utf-8'))
for x in v['inputs']:
 assert sha((R/x['path']).read_bytes())==x['sha256'],x['path']
p=R/'workspace/text/translation/hud_locked_bonus_authored_001.json'
assert sha(p.read_bytes())=='567cf42f56d40224fa09b29e848036561ea436a9f2b9b438636b075734c0ea3e'
a=json.loads(p.read_text(encoding='utf-8-sig'))
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
expected=[('LOCKED','\uc7a0\uae40'),('BONUS!!!','\ubcf4\ub108\uc2a4!!!'),('3 EXTRA LIVES!','\ubaa9\uc228 3\uac1c \ucd94\uac00!'),('4 EXTRA LIVES!','\ubaa9\uc228 4\uac1c \ucd94\uac00!'),('5 EXTRA LIVES!','\ubaa9\uc228 5\uac1c \ucd94\uac00!')]
flags=['contextual_semantic_approval','translation_eligible','human_approval','selected_for_build','distribution_eligible','runtime_verified','actual_life_mutation_proven','added_to_27_banner_table']
def validate(rows):
 assert len(rows)==5
 for i,(r,s) in enumerate(zip(rows,a['entries'])):
  for k in ['id','texture_name','source_text_transcription','draft_text','wording_scope','source_png','source_png_sha256','source_asset','texture']:assert r[k]==s[k],k
  assert (r['source_text_transcription'],r['draft_text'])==expected[i],'literal wording'
  assert r['review_result']==('conditional_lock_state_wording_supported' if i==0 else 'faithful_source_expression_only_consumer_held'),'context promotion'
  for k in flags:assert r[k] is False,k
  assert r.get('selection_records',[])==[],'invented banner selection'
validate(v['entries'])
for r in v['entries']:
 t=r['texture'];raw=txd[t['struct_offset']:t['struct_offset']+t['struct_size']]
 assert sha(raw)==t['struct_sha256']
 assert raw[8:40].split(b'\0')[0].decode()==r['texture_name']
 assert struct.unpack_from('<HH',raw,80)==(t['width'],t['height'])
 assert sha(raw[92:])==t['pixel_sha256']
 assert len(raw[92:])==t['pixel_size']
 with Image.open(R/r['source_png']) as im:
  assert im.size==(t['width'],t['height'])
  assert sha(im.convert('RGBA').tobytes())==t['rgba_sha256']
# Source code checker is hash-bound above and runs without --build or subprocesses.
saved=sys.argv;sys.argv=[str(R/'work/locked_bonus_graphics_context_001/check_context.py')]
try:runpy.run_path(sys.argv[0],run_name='__main__')
finally:sys.argv=saved
controls=[]
def reject(label,index,key,value):
 rows=copy.deepcopy(v['entries']);rows[index][key]=value
 try:validate(rows)
 except AssertionError:controls.append(label)
 else:raise AssertionError('Negative control accepted: '+label)
reject('lock polarity',0,'draft_text','UNLOCKED')
reject('bonus exclamation loss',1,'draft_text',expected[1][1][:-1])
reject('quantity substitution',2,'draft_text',expected[3][1])
reject('addition polarity loss',3,'draft_text',expected[3][1].replace('\ucd94\uac00',''))
reject('life exclamation loss',4,'draft_text',expected[4][1][:-1])
reject('source identity drift',2,'source_png_sha256','0'*64)
reject('bonus context promotion',1,'review_result','context_complete')
reject('invented +3 banner selection',2,'selection_records',[{'enum':28}])
for k in flags:reject('forbidden promotion '+k,3,k,True)
reject('lock universal promotion',0,'review_result','all_lock_routes_proven')
print('PASS: 5 rows; native/PNG/input identities; source-byte reproduction; '+str(len(controls))+' negative controls rejected.')
print('No contextual approval, build selection, life mutation, table extension or runtime claim granted.')
