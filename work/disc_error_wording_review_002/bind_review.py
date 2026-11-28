from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
old=R/'workspace/text/translation/disc_error_bitmap_authored_001.json';new=R/'workspace/text/translation/disc_error_authored_001.json';a=json.loads(old.read_text('utf8'));b=json.loads(new.read_text('utf8'))
print(json.dumps(a,ensure_ascii=False)[:3000])
assert H(new.read_bytes())=='99e0a4d2140dcec85cce9a31aa3c011f1030a4c7456212ba15f94a5059648a01'
assert all(e['draft_text']==a['entries'][0]['draft_text'] and e['source_text_transcription']==a['entries'][0]['source_text_transcription'] for e in b['entries'])
report={'old_wording_authority':str(old.relative_to(R)),'old_sha256':H(old.read_bytes()),'new_same_wording_scope_extension':str(new.relative_to(R)),'new_sha256':H(new.read_bytes()),'wording_identical':True,'translation_units':1,'physical_representations':2,'new_translation_count':0,'independent_review':'Both actual originals viewed. Current-use disc problem preserved; may-be uncertainty and dirt OR damage preserved. No instruction added. No prose alteration recommended. Formal neutral system voice fits observed source.','prior_png_consumer_review':'work/disc_error_wording_review_001/REPORT.md retained unchanged; current consumer expansion recorded separately','new_native_status':'Source identity and pixel decoding verified; constructed sprite but active consumption unresolved. Does not invalidate shared wording meaning; blocks native runtime equivalence/distribution claim.','human_approval':False,'selected_for_build':False,'distribution_eligible':False}
(O/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
