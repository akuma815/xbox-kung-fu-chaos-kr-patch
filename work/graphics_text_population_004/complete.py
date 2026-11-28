import json,hashlib,struct
from pathlib import Path
from collections import Counter
R=Path.cwd();O=R/'work/graphics_text_population_004';P=R/'work/graphics_text_population_003';H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((O/'inventory.json').read_text(encoding='utf8'))
notes={
(1,26):('candidate','Camera calligraphic microtext unresolved'),(1,33):('text_partial','CREW; small badge unresolved'),
(4,3):('candidate','Camera calligraphic microtext unresolved'),(4,9):('text','\u547d'),(4,10):('text','\u5927\u5200'),(4,11):('text','\u5927\u5200'),(4,12):('text','\u547d'),(4,23):('candidate','Costume small medallion marking unresolved'),(4,25):('text_partial','CREW; small badge unresolved'),
(24,16):('text','4'),(24,24):('text','4'),(32,2):('candidate','Toilet signs are pictograms; newspaper-like microtext remains illegible at native resolution'),(32,9):('text_partial','#14; other slate fields blank/faint'),(32,13):('candidate','Small clothing/emblem marks unresolved'),(37,17):('text_partial','CREW; badge unresolved'),
(70,10):('text_partial','FRAGILE / HANDLE WITH CARE / CREW; camera and badge microtext unresolved'),(70,11):('text_partial','Repeated \u732a and \u86c7 in posters; smaller characters and bottle label unresolved'),(70,19):('candidate','Newspaper lining in birdcage; small printed words not reliably transcribed'),
(76,0):('candidate','Camera calligraphic microtext unresolved'),(76,13):('candidate','Newspaper lining in birdcage; small printed words not reliably transcribed'),(76,19):('text_partial','FRAGILE / HANDLE WITH CARE; playing card ranks and suits; camera and small labels unresolved'),
(76,21):('text_partial','Lucy Cannon / Chop & Styx / A Shao Ting Film / A FILM WITH NO NAME AND NO PLOT / No Script.No Budget.No Problem / 18 [rating] / "Utter Crap"...Umpire / "2 Fingers Up"...Gaskel & Herbert [surname spelling provisional] / "Fantastic"...Shao Ting / KFC / ACT #6 / TAKE / 18:10:02 [small slate digits provisional] / #14; fine-print credits unresolved'),
(90,27):('candidate','Helicopter door tiny label-like marks unresolved'),(95,19):('text_partial','CREW; badge unresolved')}
native={(76,21),(70,19),(32,2),(70,11),(70,10),(24,16),(32,9)}
rv=[]
for x in a:
 if x['status_004']!='new_distinct_pixels_pending_view':continue
 k=x['asset_index'],x['texture_ordinal'];c,t=notes.get(k,('no_obvious_text_at_sheet_scale',None))
 rv.append(dict(asset_index=k[0],texture_ordinal=k[1],name=x['name'],source_asset=x['source_asset'],width=x['width'],height=x['height'],xbox_format=x['xbox_format'],struct_sha256=x['struct_sha256'],rgba_sha256=x['rgba_sha256'],png_relative_to_003=x['png'],sheet=x['sheet_004'],visual_class=c,transcription=t,inspection='Actual mip0 contact sheet viewed'+('; native-resolution PNG also viewed' if k in native else ''),limits='Lower mips not visually reviewed; static texture evidence, not confirmed runtime display'))
 x['status_004']='visually_reviewed_mip0_004';x['review_status']='visually_reviewed_mip0_004'
# Reuse only the structural reader definition; never execute previous artifact-writing script.
s=(P/'review_and_bind.py').read_text(encoding='utf8');part=s[s.index('containers={'):s.index('with next(')];exec(part)
sur=json.loads((R/'work/analysis/text_population_survey_001.json').read_text(encoding='utf8'));targets={x['name'] for x in a if (x['asset_index'],x['texture_ordinal']) in notes};refs=[];checks=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 for c in sur['containers']:
  for m in c['members']:
   if not m['name'].endswith('.dff'):continue
   f.seek(m['iso_offset']);b=f.read(m['size']);out=[]
   try:
    walk(b,0,len(b),[],out);checks.append(dict(container=c['container'],member=m['name'],status='parsed'))
    for x in out:
     if x['name'] in targets:refs.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_iso_offset=m['iso_offset'],member_sha256=H(b),**x))
   except Exception as e:checks.append(dict(container=c['container'],member=m['name'],status='unresolved',reason=str(e)))
for n,v in [('reviewed_inventory.json',a),('visual_reviews.json',rv),('dff_texture_refs.json',refs),('dff_scan_status.json',checks)]: (O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
print('reviews',len(rv),Counter(x['visual_class'] for x in rv));print('refs',len(refs),Counter(x['name'] for x in refs));print('formats',Counter(x['xbox_format'] for x in a if x['status_004']=='unresolved_format'))
