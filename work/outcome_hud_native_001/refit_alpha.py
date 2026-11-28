from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'pipeline.py';s=p.read_text('utf8');a=s.index(' from alpha_bc3 import alpha_palette');b=s.index('\ndef encode_block(p)',a)
s=s[:a]+''' from alpha_bc3 import alpha_palette,AP,PAIRS
 ap=alpha_palette(raw[0],raw[1]);indices=int.from_bytes(raw[2:8],'little');values=pix[:,3].astype(np.int64)
 if any(value>0 and ap[(indices>>(3*k))&7]==0 for k,value in enumerate(values)):
  unique,counts=np.unique(values,return_counts=True);cost=np.zeros(65536,dtype=np.int64)
  for value,count in zip(unique,counts):
   errors=(AP-int(value))**2
   if value>0:errors=np.where(AP>0,errors,10**12)
   errors=errors.min(axis=1)
   if value in (0,255):cost+=np.where(errors==0,0,10**12)
   cost+=errors*int(count)
  ix=int(cost.argmin());a,b=map(int,PAIRS[ix]);errors=(values[:,None]-AP[ix])**2;errors=np.where((values[:,None]>0)&(AP[ix]==0),10**12,errors);selectors=errors.argmin(axis=1)
  raw=bytes([a,b])+sum(int(x)<<(3*k) for k,x in enumerate(selectors)).to_bytes(6,'little')+raw[8:]
 return raw
'''+s[b:];p.write_text(s,'utf8')
for name in ['verify.py','compose.py','alpha_inspect.py','review_sheet.py','scale_sheet.py']:
 p=O/name;s=p.read_text('utf8').replace('candidate_002','candidate_003');s=s.replace("O/'review.json'","O/'review_v3.json'").replace("'comparison_'","'comparison_v3_'").replace('_v2.png','_v3.png').replace('compositions_v2.json','compositions_v3.json').replace('all11_decoded_review.png','all11_decoded_review_v3.png').replace('consumer_scales_review.png','consumer_scales_review_v3.png');p.write_text(s,'utf8')
(O/'candidate_002_REJECTED.md').write_text('Superseded: nearest positive selector preserved support but unnecessarily raised two fringe alpha errors to 71/119. Candidate_003 refits alpha endpoints under the nonzero-support constraint, avoiding that tradeoff. Do not merge candidate_002.\n','utf8')
