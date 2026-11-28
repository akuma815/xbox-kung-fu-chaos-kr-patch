"""Isolated NON-RUNNABLE development code component; never installs or launches.
python build.py [--check] [--root PROJECT] [--out DIR]
--check reproduces in memory and compares files without writing.
Requires pinned Capstone 5.0.7 / Keystone 0.9.2 (actual versions verified in pins).
"""
from pathlib import Path
import argparse,sys,hashlib,struct,json,copy,platform,random
import capstone,keystone
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Python optimization forbidden')
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def js(p):return json.loads(p.read_text(encoding='utf8'))
def enc(v):return (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(8*1024*1024):h.update(b)
 return h.hexdigest()
def sections(b):
 base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c)
 need(b[:4]==b'XBEH' and n==15,'source section profile')
 return [dict(zip(('flags','va','virtual_size','offset','size'),struct.unpack_from('<5I',b,t-base+i*56)),digest_offset=t-base+i*56+36) for i in range(n)]
def integrity(b):
 result=[]
 for s in sections(b):
  o,n,d=s['offset'],s['size'],s['digest_offset'];need(o+n<=len(b),'section extent')
  h=hashlib.sha1(struct.pack('<I',n)+b[o:o+n]).digest();need(b[d:d+20]==h,'section digest')
  result.append(dict(**s,sha1=h.hex()))
 return result
def apply(src,plan,allowed):
 need(H(src)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635','source revision')
 need(len(plan)==len(allowed),'writer count');used=set();out=bytearray(src)
 for w in plan:
  a=w['offset'];old=bytes.fromhex(w['expected_hex']);new=bytes.fromhex(w['final_hex'])
  need(len(old)==len(new)>0 and 0<=a<=len(src)-len(old),'write bounds')
  need((w['writer'],a,len(old)) in allowed,'forbidden range')
  r=set(range(a,a+len(old)));need(not used&r,'overlap');used|=r
  need(src[a:a+len(old)]==old,'expected bytes');out[a:a+len(new)]=new
 need({(w['writer'],w['offset'],len(bytes.fromhex(w['final_hex']))) for w in plan}==allowed,'missing writer')
 return bytes(out)
def audit(src,out,plan,allowed):
 expected=apply(src,plan,allowed);need(out==expected,'unregistered final difference or length')
 integrity(out)
 return sum(a!=b for a,b in zip(src,out))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');ap.add_argument('--root',type=Path,default=D.parents[1]);ap.add_argument('--out',type=Path,default=D);a=ap.parse_args();R=a.root.resolve();W=a.out.resolve()
 need(W==D or D in W.parents,'output must stay within new work directory')
 pins=js(D/'input_pins.json')
 for f,h in pins['files'].items():need(filehash(R/f)==h,'pinned input drift: '+f)
 need(capstone.__version__==pins['capstone'] and keystone.__version__==pins['keystone'],'toolchain drift')
 iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
 orig=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
 need(iso.stat().st_size==3482644480 and filehash(iso)=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56','current011 ISO identity')
 need(orig.stat().st_size==3478323200 and filehash(orig)=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source ISO identity')
 b=(R/'extracted/disc/default.xbe').read_bytes();need(H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635','source XBE identity');integrity(b)
 with orig.open('rb') as f:f.seek(91541504);need(f.read(len(b))==b,'source disc XBE extent')
 with iso.open('rb') as f:f.seek(91541504);cur=f.read(3653632)
 need(H(cur)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce','011 XBE identity');integrity(cur)
 ss=sections(b)
 def off(v):
  for s in ss:
   if s['va']<=v<s['va']+s['size']:return s['offset']+v-s['va']
  raise ValueError('unmapped VA')
 evidence=js(R/'work/lifeup_inplace_review_002/evidence.json');assembled=evidence['assembled']
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True;ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
 dis=[];branches=[]
 for name,v in assembled.items():
  va=int(v['start'],16);raw=bytes(ks.asm(v['asm'],va)[0]);need(raw.hex()==v['hex'],'frozen candidate assembly');ii=list(md.disasm(raw,va));need(sum(i.size for i in ii)==len(raw),'gap-free decode')
  need([dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]==v['instructions'],'independent decode agreement')
  for i in ii:
   # Individual normalized instructions must round trip under the same IA-32 profile.
   again=bytes(ks.asm(i.mnemonic+' '+i.op_str,i.address)[0]);jj=list(md.disasm(again,i.address));need(len(jj)==1 and (jj[0].mnemonic,jj[0].op_str)==(i.mnemonic,i.op_str),'semantic decode/assemble round trip')
   need(i.mnemonic in {'push','pop','call','mov','test','pushal','popal','je','jmp','ret','cmp','xor'},'unexpected opcode/FPU')
   if i.group(capstone.CS_GRP_CALL) or i.group(capstone.CS_GRP_JUMP):branches.append([i.address,i.operands[0].imm])
   dis.append(f'{name} {i.address:08X} {i.bytes.hex()} {i.mnemonic} {i.op_str}')
 need([assembled[k]['size'] for k in ['producer','writer','draw_wrapper','draw_hook']]==[59,13,30,5],'exact A layout')
 need(branches==[[0x198b0c,0x131170],[0x198b2c,0x198b32],[0x198b32,0x198b3e],[0x198b3a,0x198ba1],[0x198b3c,0x198b69],[0x198b50,0x198b62],[0x198b5d,0x198b3e],[0x131325,0x198b4b]],'final branch targets')
 # Verify all frozen normal-path code and DSOUND range identities against both inputs.
 for c in evidence['code']:
  o=c['offset'];x=bytes.fromhex(c['hex']);need(b[o:o+len(x)]==cur[o:o+len(x)]==x,'review source slices')
 for v in js(R/'work/dsound_reference_classification_001/evidence.json')['ranges'].values():
  o=int(v['file_offset'],16);n=v['length'];need(H(b[o:o+n])==H(cur[o:o+n])==v['source_sha256'],'DSOUND proof applicability')
 prior=js(R/'work/inf_count_xbe_candidate_001/expected_writes.json')['writes']
 prior_allowed={(w['writer'],w['offset'],len(bytes.fromhex(w['final_hex']))) for w in prior}
 need(apply(b,prior,prior_allowed)==cur,'source-first011 reconstruction')
 plan=[copy.deepcopy(prior[0])]
 for name,va,raw in [('lifeup_exact_A',0x198b03,b''.join(bytes.fromhex(assembled[k]['hex']) for k in ['producer','writer','draw_wrapper'])),('lifeup_draw_hook',0x131325,bytes.fromhex(assembled['draw_hook']['hex']))]:
  o=off(va);need(b[o:o+len(raw)]==cur[o:o+len(raw)],'current011 target unchanged')
  plan.append(dict(writer=name,purpose='exact reviewed LIFE UP code only',offset=o,va=hex(va),expected_hex=b[o:o+len(raw)].hex(),final_hex=raw.hex()))
 # Compose the single section checksum writer from all three planned code contributions.
 s=ss[0];o,n,g=s['offset'],s['size'],s['digest_offset'];section=bytearray(b[o:o+n])
 for w in plan:
  p=w['offset'];x=bytes.fromhex(w['final_hex']);need(o<=p and p+len(x)<=o+n,'text placement');section[p-o:p-o+len(x)]=x
 digest=hashlib.sha1(struct.pack('<I',n)+section).digest()
 plan.append(dict(writer='composed_text_digest',purpose='SHA1(uint32LE section size + final source-composed section)',offset=g,expected_hex=b[g:g+20].hex(),final_hex=digest.hex(),depends_on=[w['writer'] for w in plan]))
 allowed={('inf_count',0x126722,37),('lifeup_exact_A',off(0x198b03),102),('lifeup_draw_hook',off(0x131325),5),('composed_text_digest',0x390,20)}
 manifest=dict(schema='lifeup_code_component_v1',classification='NON_RUNNABLE_NON_DISTRIBUTABLE_DEVELOPMENT_COMPONENT',source_sha256=H(b),current011_sha256=H(cur),size=len(b),writes=plan,protected='Every byte outside the four exact ranges, including original signature and all section structure. No growth or padding.',runtime='NOT_RUN',atlas='REQUIRED 128x64 atlas NOT INTEGRATED',approval='Human and deployment approval PENDING')
 if not a.check:W.mkdir(parents=True,exist_ok=True)
 def save(name,data):
  if a.check:need((W/name).read_bytes()==data,'reproduction mismatch: '+name)
  else:
   with (W/name).open('xb') as f:f.write(data)
 save('expected_writes.json',enc(manifest)) # Complete plan persisted before output creation.
 out=apply(b,plan,allowed);changed=audit(b,out,plan,allowed)
 need(sections(out)==ss,'no section/ownership changes')
 inverse=bytearray(out)
 for w in plan:inverse[w['offset']:w['offset']+len(bytes.fromhex(w['expected_hex']))]=bytes.fromhex(w['expected_hex'])
 need(bytes(inverse)==b,'source inverse')
 back=bytearray(out)
 for w in plan[1:]:p=w['offset'];n=len(bytes.fromhex(w['final_hex']));back[p:p+n]=cur[p:p+n]
 need(bytes(back)==cur,'011 inverse and prior change preservation')
 for name,v in assembled.items():
  va=int(v['start'],16);raw=out[off(va):off(va)+v['size']];need(raw.hex()==v['hex'],'final placed code');need(sum(i.size for i in md.disasm(raw,va))==len(raw),'final placed gap-free decode')
 # Execute frozen checks without their review.py side-effect or frozen-output writes.
 # Their exact source hashes are pinned. Redirect their result files to this build only.
 class Capture:
  def __init__(self):self.data={}
  def __truediv__(self,name):
   parent=self
   class Sink:
    def write_text(self,value):parent.data[name]=value.encode();return len(value)
   return Sink()
 cap=Capture();env=dict(b=b,off=off,md=md,assembled=assembled,random=random,json=json,W=cap)
 for script in ['host_check.py','liveness_check.py']:
  lines=(R/'work/lifeup_inplace_review_002'/script).read_text(encoding='utf8').splitlines();body='\n'.join(l for l in lines if not l.startswith('exec('));exec(compile(body,script,'exec'),env)
 for name,data in cap.data.items():save(name,data)
 neg=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,AssertionError):neg.append(name);return
  raise RuntimeError('negative accepted '+name)
 bad=bytearray(b);bad[0x1000]^=1;reject('wrong revision',lambda:apply(bytes(bad),plan,allowed))
 for title,change in [('wrong expected bytes',lambda p:p[1].update(expected_hex='00'*102)),('overlap',lambda p:p[2].update(offset=p[1]['offset'])),('forbidden range',lambda p:p[1].update(offset=p[1]['offset']+1)),('out of range',lambda p:p[1].update(offset=len(b)))]:
  p=copy.deepcopy(plan);change(p);reject(title,lambda p=p:apply(b,p,allowed))
 reject('missing checksum writer',lambda:apply(b,plan[:-1],allowed))
 bad=bytearray(out);bad[g]^=1;reject('bad digest',lambda:integrity(bytes(bad)))
 bad=bytearray(out);bad[0x131]^=1;reject('unregistered write',lambda:audit(b,bytes(bad),plan,allowed))
 reject('appended byte',lambda:audit(b,out+b'X',plan,allowed));reject('truncated byte',lambda:audit(b,out[:-1],plan,allowed))
 bad=bytearray(out);bad[off(0x198b2c)+1]^=1;reject('wrong branch bytes',lambda:audit(b,bytes(bad),plan,allowed))
 need(apply(b,plan,allowed)==out,'clean source reconstruction')
 for f,h in pins['files'].items():need(filehash(R/f)==h,'frozen input changed '+f)
 report=dict(output_sha256=H(out),output_size=len(out),changed_bytes_from_source=changed,changed_bytes_from_011=sum(x!=y for x,y in zip(cur,out)),source_inverse=True,current011_inverse=True,current011_preserved=True,sections=integrity(out),branches=branches,negative_controls=neg,python=platform.python_version(),capstone=capstone.__version__,keystone=keystone.__version__,builder_sha256=H(Path(__file__).read_bytes()),input_pins_sha256=H((D/'input_pins.json').read_bytes()),runtime='NOT_RUN',signature='Original signature preserved; changed signed-header digest is not retail-signature-valid. Loader acceptance NOT_VERIFIED.',atlas='128x64 required, not integrated; do not run standalone XBE')
 save('final_disassembly.txt',('\n'.join(dis)+'\n').encode());save('artifact_verification.json',enc(report));save('default.lifeup_code_ONLY_NOT_RUNNABLE.development.xbe',out)
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
