"""Isolated development artifact experiment. Never launches or installs game code.
Not the cumulative localization product build; --check is read-only reproduction.
"""
from pathlib import Path
import hashlib,json,struct,re,sys,copy,platform
import capstone
D=Path(__file__).resolve().parent; R=D.parents[1]
SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
A=0x136722; Z=0x136747; O=0x126722; G=0x390
OLD=bytes.fromhex('33c93bc1894b047e1ceb038d490066833c4e0d750b66837c4e020a7503ff4304413bc87ce9')
NEW=bytes.fromhex('31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9')
def need(ok,msg):
 if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode('utf8')
def sections(b):
 need(b[:4]==b'XBEH','XBE magic'); base=struct.unpack_from('<I',b,0x104)[0]; n,t=struct.unpack_from('<II',b,0x11c)
 need(n==15 and 0<=t-base<=len(b)-n*56,'section table')
 out=[]
 for i in range(n):
  h=t-base+i*56; f,v,vs,o,s=struct.unpack_from('<5I',b,h)
  need(0<=o<=len(b) and s<=len(b)-o,'section range')
  out.append(dict(index=i,va=v,raw_offset=o,raw_size=s,digest_offset=h+36))
 return out
def integrity(b):
 out=[]
 for s in sections(b):
  o,n,h=s['raw_offset'],s['raw_size'],s['digest_offset']; d=hashlib.sha1(struct.pack('<I',n)+b[o:o+n]).digest()
  need(d==b[h:h+20],'section digest mismatch');out.append(dict(**s,sha1=d.hex()))
 return out
def validate_inf(b):
 need(len(b)%2==0 and 4<len(b)<0x7ffffffe and b[:2]==b'\xff\xfe','UTF16 size/BOM')
 s=b[2:].decode('utf-16le');need('\0' not in s and s.endswith('\r\n'),'NUL/termination')
 lines=s.split('\r\n');need(lines[0]=='[strings]' and lines[-1]=='','header')
 need(len(lines)>2,'nonempty dictionary');seen=set()
 for line in lines[1:-1]:
  m=re.fullmatch(r'([A-Za-z0-9_]+) += "([^\r\n]*)"',line);need(m is not None,'record grammar')
  key=m[1];h=0
  for c in key.encode('ascii'):h=(h*129+c)&0xffffffff
  need(h not in seen,'key/hash collision');seen.add(h)
 need(0<len(seen)<=0x1fffffff,'allocation size');return len(seen)
def validate_plan(src,p):
 need(sha(src)==SHA,'source revision');need(len(p)==2,'writer count');used=set()
 for w in p:
  a=w['offset'];old=bytes.fromhex(w['expected_hex']);new=bytes.fromhex(w['final_hex'])
  need(len(old)==len(new) and len(old)>0,'write size')
  need(0<=a<=len(src)-len(old),'write range')
  r=set(range(a,a+len(old)));need(not used&r,'overlapping writers');used|=r
  need(src[a:a+len(old)]==old,'expected source bytes')
  need((w['writer'],a,len(old)) in [('inf_count',O,37),('text_digest',G,20)],'protected range')
  if w['writer']=='inf_count':need(old==OLD and new==NEW,'fixed byte specification')
 need({w['writer'] for w in p}=={'inf_count','text_digest'},'writer identity')
def apply(src,p):
 validate_plan(src,p);out=bytearray(src)
 for w in p:out[w['offset']:w['offset']+len(bytes.fromhex(w['final_hex']))]=bytes.fromhex(w['final_hex'])
 return bytes(out)
def audit(src,out,p):
 need(len(src)==len(out),'length changed');validate_plan(src,p)
 for w in p:
  a=w['offset'];b=bytes.fromhex(w['final_hex']);need(out[a:a+len(b)]==b,'final planned bytes')
 ranges=[(w['offset'],w['offset']+len(bytes.fromhex(w['final_hex']))) for w in p]
 changed=[i for i,(x,y) in enumerate(zip(src,out)) if x!=y]
 need(all(any(a<=i<z for a,z in ranges) for i in changed),'unregistered diff');integrity(out)
 return changed
def main():
 check=sys.argv[1:]==['--check'];need(check or not sys.argv[1:],'arguments')
 src=(R/'extracted/disc/default.xbe').read_bytes();need(sha(src)==SHA,'source revision');before=integrity(src)
 need(src[O:O+37]==OLD,'source unit');need(len(NEW)==37,'candidate length')
 pins={}
 for folder in ['save_alias_inf_bounds_design_001','save_alias_inf_bounds_independent_review_001','save_alias_inf_bounds_native_001','save_alias_compatibility_design_002']:
  for f in sorted((R/'work'/folder).iterdir()):
   if f.is_file():pins[f.relative_to(R).as_posix()]=sha(f.read_bytes())
 prior=json.loads((R/'work/save_alias_inf_bounds_native_001/prior_pins.json').read_text())
 for f,h in prior.items():need(sha((R/f).read_bytes())==h,'prior input drift: '+f)
 inf=[]
 for f,h in prior.items():
  if f.endswith('/strings.inf'):
   b=(R/f).read_bytes();inf.append(dict(path=f,sha256=h,records=validate_inf(b)))
 text=before[0];o,n=text['raw_offset'],text['raw_size']
 need(text['digest_offset']==G and text['va']+O-o==A and o<=O and O+37<=o+n,'placement')
 # Derive full digest from immutable source slices plus fixed replacement; no output mutation yet.
 digest=hashlib.sha1(struct.pack('<I',n)+src[o:O]+NEW+src[O+37:o+n]).digest()
 plan=[dict(writer='inf_count',purpose='bounded CRLF count only',coordinate='file byte offset',offset=O,expected_hex=OLD.hex(),final_hex=NEW.hex()),dict(writer='text_digest',purpose='consumed .text SHA1 over uint32LE(raw size) plus final raw bytes',coordinate='file byte offset',offset=G,expected_hex=src[G:G+20].hex(),final_hex=digest.hex(),depends_on='inf_count')]
 validate_plan(src,plan)
 manifest=dict(source_sha256=SHA,source_size=len(src),final_size=len(src),writes=plan,protected='Every byte outside these two ranges, including original signature',status='DEVELOPMENT ONLY; not installed, not cumulative localization, no runtime claim')
 # Persist the complete Expected Write plan BEFORE creating or mutating final output.
 pb=enc(manifest)
 if check:need((D/'expected_writes.json').read_bytes()==pb,'plan drift')
 else:
  with (D/'expected_writes.json').open('xb') as f:f.write(pb)
 out=apply(src,plan);changed=audit(src,out,plan)
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
 ins=list(md.disasm(out[O:O+37],A));need(sum(x.size for x in ins)==37,'complete final decode')
 bounds={x.address for x in ins};branches=[]
 for x in ins:
  if x.group(capstone.CS_GRP_JUMP):
   t=x.operands[0].imm;need(t in bounds|{Z},'branch boundary');branches.append([x.address,t])
 need(branches==[[0x13672b,Z],[0x136734,0x136740],[0x13673b,0x136740],[0x136745,0x136730]],'fixed final branches')
 dis='\n'.join(f'{x.address:08x} {x.bytes.hex()} {x.mnemonic} {x.op_str}' for x in ins)+'\n'
 negatives=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,UnicodeError):negatives.append(name);return
  raise RuntimeError('Negative accepted: '+name)
 bad=bytearray(src);bad[O]^=1;reject('wrong source revision',lambda:apply(bytes(bad),plan))
 p=copy.deepcopy(plan);p[0]['expected_hex']='00'*37;reject('wrong allowed original bytes',lambda:validate_plan(src,p))
 p=copy.deepcopy(plan);p[1]['offset']=O;reject('overlapping writers',lambda:validate_plan(src,p))
 p=copy.deepcopy(plan);p[0]['offset']=len(src)-1;reject('out of range',lambda:validate_plan(src,p))
 p=copy.deepcopy(plan);p[0]['offset']=O+100;reject('protected range',lambda:validate_plan(src,p))
 b=bytearray(out);b[G]^=1;reject('bad section digest',lambda:integrity(bytes(b)))
 b=bytearray(out);b[0x300]^=1;reject('unregistered final diff',lambda:audit(src,bytes(b),plan))
 reject('appended final bytes',lambda:audit(src,out+b'X',plan));reject('truncated output',lambda:audit(src,out[:-1],plan))
 reject('missing checksum write',lambda:apply(src,plan[:1]))
 for name,s in [('empty','[strings]\r\n'),('bare CR','[strings]\r'),('blank','[strings]\r\n\r\n'),('missing quote','[strings]\r\nA = "x\r\n'),('duplicate','[strings]\r\nA = "x"\r\nA = "y"\r\n'),('NUL','[strings]\r\nA = "\0"\r\n')]:
  reject('INF '+name,lambda s=s:validate_inf(b'\xff\xfe'+s.encode('utf-16le')))
 reject('INF odd byte',lambda:validate_inf(b'\xff\xfeX'))
 need(validate_inf(b'\xff\xfe'+('[strings]\r\nA = ""\r\n').encode('utf-16le'))==1,'valid INF fixture')
 need(apply(src,plan)==out,'repeat build');need((R/'extracted/disc/default.xbe').read_bytes()==src,'original changed')
 for f,h in pins.items():need(sha((R/f).read_bytes())==h,'evidence changed')
 report=dict(output_sha256=sha(out),source_sha256=SHA,output_size=len(out),changed_bytes=len(changed),code_changed_bytes=sum(O<=x<O+37 for x in changed),digest_changed_bytes=sum(G<=x<G+20 for x in changed),all_changed_offsets=changed,section_integrity=integrity(out),final_branches=branches,negative_controls=negatives,inf_producer_inputs=inf,prior_evidence_pins=pins,python=platform.python_version(),capstone=capstone.__version__,builder_sha256=sha(Path(__file__).read_bytes()),runtime_run=False,signature_acceptance='UNVERIFIED; original signed-header relationship invalidated by updated digest; original signature bytes preserved')
 files={'default.development.xbe':out,'artifact_verification.json':enc(report),'final_disassembly.txt':dis.encode()}
 for name,b in files.items():
  if check:need((D/name).read_bytes()==b,'reproduction mismatch '+name)
  else:
   with (D/name).open('xb') as f:f.write(b)
 print(json.dumps({k:report[k] for k in ['output_sha256','output_size','changed_bytes','code_changed_bytes','digest_changed_bytes','negative_controls']}))
if __name__=='__main__':main()

