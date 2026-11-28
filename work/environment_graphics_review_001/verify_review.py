import json, hashlib, copy, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
pins=json.loads((HERE/'fixed_input_pins.json').read_text('utf-8'))
source='workspace/text/translation/environment_graphics_authored_001.json'
snapshot=(HERE/'authored_input_snapshot.json').read_bytes()
assert hashlib.sha256(snapshot).hexdigest()==pins[source]
base=json.loads(snapshot.decode('utf-8-sig'))
checks=[]
def checked(name, condition):
    checks.append({'check':name,'pass':bool(condition)})
    assert condition, name
for name,sha in pins.items():
    checked('unchanged pinned input: '+name,hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha)
def violations(candidate):
    errors=[]
    if len(candidate['entries'])!=10: errors.append('denominator')
    for original,current in zip(base['entries'],candidate['entries']):
        # Identity/context and source fields are frozen; only proposed wording could change.
        for key in original:
            if key!='draft_text' and current.get(key)!=original[key]: errors.append('protected field: '+key)
        if re.findall(r'[0-9]+',current['draft_text'])!=re.findall(r'[0-9]+',original['source_text_transcription']): errors.append('numeric content')
        if current['draft_text'].count('&')!=original['source_text_transcription'].count('&'): errors.append('ampersand')
    return errors
checked('authored baseline mechanically valid',not violations(base))
tests=[('source transcription altered',0,'source_text_transcription','A Different Film','protected field: source_text_transcription'),('source PNG path altered',0,'source_png','other.png','protected field: source_png'),('source PNG hash altered',0,'source_png_sha256','0'*64,'protected field: source_png_sha256'),('protection numeral 15 changed to 50',9,'draft_text','차단지수 50','numeric content'),('protection numeral omitted',9,'draft_text','차단지수','numeric content'),('ampersand omitted',2,'draft_text','촙 스틱스','ampersand'),('source identity changed',1,'id','other','protected field: id')]
for name,index,key,value,error in tests:
    mutant=copy.deepcopy(base);mutant['entries'][index][key]=value
    checked('reject mutation: '+name,error in violations(mutant))
report=json.loads((HERE/'review.json').read_text('utf-8'))
checked('ten independent findings',len(report['entries'])==10)
for orig,review in zip(base['entries'],report['entries']):
    checked('review preserves authored text: '+orig['id'],orig['draft_text']==review['draft_text_unchanged'])
    checked('no approval promotion: '+orig['id'],not any(review[k] for k in ['human_approved','wording_selected','release_eligible','build_input_eligible']))
result={'checks':checks,'passed':len(checks),'failed':0,'limitations':'Mutation tests cover fixed source fields, numeric digit runs and ampersand. They do not judge language, pixel masks, rendering, or runtime. No mutation was written to an input.'}
(HERE/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':len(checks),'failed':0}))
