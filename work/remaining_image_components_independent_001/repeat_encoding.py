from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;L=R/'work/lives_label_native_001';sys.path.insert(0,str(L));import pipeline as p
sel=json.loads((L/'selection.json').read_text('utf8'));plan,products=p.prepare(sel);plan2,products2=p.prepare(sel);persist=json.loads((L/'candidate_002/write_plan.json').read_text('utf8'));assert plan==plan2==persist
out,jam=p.apply(plan);assert out==(L/'candidate_002/global_en.txd').read_bytes() and jam==(L/'candidate_002/global_en.group').read_bytes()
report={'producer_repeat_plan_exact':True,'producer_repeat_encoded_payload_exact':all(products[n][0]==products2[n][0] for n in products),'persisted_txd_jam_exact':True,'scope':'Supplementary producer regeneration, not independent validator evidence; no source writes.'}
(O/'lives_repeat_encoding.json').write_text(json.dumps(report,indent=2),encoding='utf8');print('PASS repeated producer encoding, exact persisted002')
