from pathlib import Path
O=Path(__file__).resolve().parent
p=O/'pipeline.py';s=p.read_text('utf8');s=s.replace("def cached_block(b):return raw_encode_block(np.frombuffer(b,np.uint8).reshape(16,4))",'''def cached_block(b):
 pix=np.frombuffer(b,np.uint8).reshape(16,4);raw=raw_encode_block(pix)
 from alpha_bc3 import alpha_palette
 ap=alpha_palette(raw[0],raw[1]);indices=int.from_bytes(raw[2:8],'little')
 for k,value in enumerate(pix[:,3]):
  ix=(indices>>(3*k))&7
  if value>0 and ap[ix]==0:
   choices=[i for i,a in enumerate(ap) if a>0];require(bool(choices),'No positive alpha endpoint')
   ix=min(choices,key=lambda i:(abs(ap[i]-int(value)),i));indices=(indices&~(7<<(3*k)))|(ix<<(3*k))
 return raw[:2]+indices.to_bytes(6,'little')+raw[8:]''')
p.write_text(s,'utf8')
for name in ['verify.py','compose.py','alpha_inspect.py']:
 p=O/name;p.write_text(p.read_text('utf8').replace('candidate_001','candidate_002'),'utf8')
(O/'candidate_001_REJECTED.md').write_text('Rejected development encode: ten nonzero source-art fringe alpha pixels quantized to zero. No alpha spill or bbox change. Replaced by candidate_002 with constrained nonzero alpha selectors. Never merge candidate_001. Its code hash records the original producer revision, which has been superseded.\n','utf8')
