from pathlib import Path
import json,hashlib,copy
root=Path(__file__).resolve().parents[2]
folder=Path(__file__).resolve().parent
pins=json.loads((folder/'fixed_pins.json').read_text(encoding='utf-8'))['pins']
for p in pins:
    assert hashlib.sha256((root/p['path']).read_bytes()).hexdigest()==p['sha256'], p['path']
a=json.loads((root/pins[0]['path']).read_text(encoding='utf-8-sig'))
r=json.loads((folder/'review.json').read_text(encoding='utf-8'))
expected=['1\uC704','2\uC704','3\uC704','4\uC704','\uBC8C\uCE59 +3\uCD08','\uBC8C\uCE59 +6\uCD08']
sources=['1ST','2ND','3RD','4TH','3 SEC PENALTY','6 SEC PENALTY']
def check(rows):
    assert len(rows)==6
    assert len({e['id'] for e in rows})==6
    for i,(e,src) in enumerate(zip(rows,a['entries'])):
        for k in ['id','texture_name','source_text_transcription','source_asset','texture','source_png','source_png_sha256']:
            assert e[k]==src[k], (i,k)
        assert e['reviewed_draft_text']==expected[i]==src['draft_text']
        assert e['source_text_transcription']==sources[i]
        assert e['human_approval'] is False and e['selected_for_build'] is False and e['distribution_eligible'] is False
check(r['entries'])
negative=[]
for label,index,key,value in [('changed numeric value',4,'reviewed_draft_text','\uBC8C\uCE59 +6\uCD08'),('missing authored plus',5,'reviewed_draft_text','\uBC8C\uCE59 6\uCD08'),('filename invented source word',5,'source_text_transcription','DOUBLE PENALTY')]:
    bad=copy.deepcopy(r['entries']); bad[index][key]=value
    try: check(bad)
    except AssertionError: negative.append({'case':label,'rejected':True})
    else: raise AssertionError('Negative check escaped: '+label)
result={'fixed_pin_checks':len(pins),'per_unit_reviews':6,'identity_and_wording_checks':'pass','negative_checks':negative,'human_approval':False,'selected_for_build':False,'distribution_eligible':False,'claim':'Fixed-artifact review checks only; no runtime or graphics-edit verification.'}
(folder/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
