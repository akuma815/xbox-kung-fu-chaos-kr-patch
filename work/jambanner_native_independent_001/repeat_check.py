from pathlib import Path
import sys,json,hashlib
O=Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
C=P/'work/jambanner_native_wmv_candidate_001';r=json.loads((O/'result.json').read_text());m=json.loads((O/'media_details.json').read_text())
def repeat(q):
 bits='1'+format(q,'05b')+'10'+'1'*30+'10010100';bits+='0'*(-len(bits)%8);return int(bits,2).to_bytes(len(bits)//8,'big')
rows={}
for label,path in [('source',P/'work/remaining_banner_classification_001/jambanner/source.wmv'),('candidate',C/'jambanner_all_positions_explicit_padding.wmv')]:
 c=av.open(str(path));c.streams.video[0].codec_context.thread_count=2
 ps=[(str(p.pts*p.time_base),bytes(p)) for p in c.demux(video=0) if p.size];c.close();zeros=set(m[label]['zeros']);selected=[(pts,b.hex()) for pts,b in ps if pts in zeros];rows[label]=selected
 if label=='candidate':assert len(selected)==23 and all(bytes.fromhex(h)==repeat(3) for pts,h in selected)
 else:assert all(bytes.fromhex(h)==repeat(2) for pts,h in selected[-6:])
assert repeat(2).hex()=='8afffffffe50' and repeat(3).hex()=='8efffffffe50'
(O/'repeat_syntax_independent.json').write_text(json.dumps(dict(rows=30,columns=40,quantizer2=repeat(2).hex(),quantizer3=repeat(3).hex(),objects=rows),indent=2))
print('Repeat derivation and every inserted payload verified')
