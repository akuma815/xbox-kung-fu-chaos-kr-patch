from trace import *
import re
out=[]
for m in re.finditer(rb'\xc7[\x40-\x47]\x0c[\x00\x01\x02\x04]\x00\x00\x00',b):
 p=m.start();v=va(p)
 if not v or v>0x2b0000:continue
 w=b[max(0,p-160):p+80]
 # A feedback selection needs active=1, age=0, and sprite material calls. Keep broad marker candidates.
 markers={'zero_age':bool(re.search(rb'\xc7[\x40-\x47]\x04\x00\x00\x00\x00',w)), 'active_one':bool(re.search(rb'\xc6[\x00-\x07]\x01',w)), 'virtual10':b'\xff\x50\x10' in w or b'\xff\x51\x10' in w or b'\xff\x52\x10' in w}
 out.append(dict(va=hex(v),enum=b[p+3],markers=markers,context=context(v,100,40)))
(O/'feedback_writer_candidates.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print('candidates',len(out));print([(x['va'],x['enum'],x['markers']) for x in out if any(x['markers'].values())])
for v in refs(0xc08):print('c08',hex(v),context(v,8,16))
