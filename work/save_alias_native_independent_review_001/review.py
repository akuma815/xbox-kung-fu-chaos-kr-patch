from pathlib import Path
import hashlib,json,struct,re,sys,runpy,subprocess,collections
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
D=Path(__file__).resolve().parent; W=D.parent; H=W/'save_alias_native_harness_001'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={p.name:sha(p) for p in H.iterdir() if p.is_file()}
cs=(H/'Harness.cs').read_text(); payload=(W/'save_alias_machinecode_verify_001/synthetic_payload.bin').read_bytes()
assert bytes.fromhex(re.search(r'Put\(0x15aeaf,Hex\("([0-9a-f]+)"',cs)[1])==payload
assert len(payload)==195 and payload[182:189]==b'\x90'*7 and payload[189:]==b'KRSC1\0'
decoder=Cs(CS_ARCH_X86,CS_MODE_32); ins=list(decoder.disasm(payload[:182],0x15aeaf))
assert sum(x.size for x in ins)==182
asm=json.loads((H/'assembly.json').read_text())
for a in asm.values():
    b=bytes.fromhex(a['hex']); assert b in bytes.fromhex(''.join(re.findall(r'Hex\("([0-9a-f]+)"',cs)))
    assert sum(i.size for i in decoder.disasm(b,int(a['address'],16)))==len(b)
rows=[line.split('\t') for line in (H/'cases.tsv').read_text(encoding='utf-8').splitlines()]
registry=json.loads((W/'save_alias_candidate_review_001/report.json').read_text())['registry']
origins=collections.Counter(); mismatch=[]; table_counts=collections.Counter()
def expected(name,table,missing):
    words=struct.unpack('<128H',name); calls=int(49<=words[0]<=57)
    if not calls or missing:return (-7,-9,calls)
    prefix=2 if 48<=words[1]<=57 else 1
    tail=words[prefix:]; cursor=0; pairs=set()
    while True:
        if cursor+2>len(table):raise ValueError('unbounded table')
        length=struct.unpack_from('<H',table,cursor)[0]-256
        if length==0:break
        if not 1<=length<=125:return (-7,-9,calls)
        if cursor+4+length*2>len(table):raise ValueError('truncated entry')
        suffix=struct.unpack_from('<'+'H'*length,table,cursor+4)
        if len(tail)>length and tuple(tail[:length])==suffix and tail[length]==0:
            identity=struct.unpack_from('<H',table,cursor+2)[0]-257
            if not 0<=identity<14:return (-7,-9,calls)
            pairs.add((identity//2,2*(identity%2)))
        cursor+=4+2*length
    return (*next(iter(pairs)),calls) if len(pairs)==1 else (-7,-9,calls)
for row in rows:
    label,nh,th,stage,mode,missing,calls=row; n=bytes.fromhex(nh); t=bytes.fromhex(th)
    got=expected(n,t,int(missing)); want=(int(stage),int(mode),int(calls))
    assert len(n)==256 and len(t)<=4096
    if got!=want:mismatch.append([label,got,want])
    origins[label.split(':')[0]]+=1;table_counts[len(t)]+=1
assert not mismatch
for entry in registry:
    hits=[r for r in rows if r[0].startswith('positive:'+entry['origin']+':'+entry['id']+':')]
    assert len(hits)==99
    for slot,r in enumerate(hits,1):
        assert bytes.fromhex(r[1]).startswith((str(slot)+entry['suffix']+'\0').encode('utf-16le'))
        assert [int(r[3]),int(r[4])]==entry['pair']
# Execute inspected run.py unchanged, intercepting its single report write only.
old_write=Path.write_text
def redirect(self,data,*a,**kw):
    if self==H/'full_result.json':self=D/'independent_full_result.json'
    return old_write(self,data,*a,**kw)
original_args=sys.argv[:];Path.write_text=redirect;sys.argv=[str(H/'run.py'),'full']
try:
    try:
        if '--no-full' not in original_args: runpy.run_path(str(H/'run.py'),run_name='__main__')
    except SystemExit as e:assert e.code in (0,1)
finally:Path.write_text=old_write
# Negative control 1: deliberately incorrect expected stage, original executable.
wrong=rows[0].copy();wrong[3]='6';(D/'wrong_expectation.tsv').write_text('\t'.join(wrong)+'\n',encoding='utf-8')
def invoke(exe,cases):
    p=subprocess.run([str(exe),str(cases),'1'],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
    return dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)
negative_attempts=[]
for attempt in range(5):
    negative=invoke(H/'Harness.exe',D/'wrong_expectation.tsv');negative_attempts.append(negative)
    (D/'negative_expectation_attempts.json').write_text(json.dumps(negative_attempts,indent=2),encoding='utf-8')
    if 'FAIL startup' not in negative['stderr']:break
assert negative['returncode']==1 and 'row write 48' in negative['stderr']
# Negative control 2: actual erroneous write to row+0x28 instead of row+0x20.
assert payload.count(bytes.fromhex('894520'))==1
mutated=payload.replace(bytes.fromhex('894520'),bytes.fromhex('894528'))
badcs=cs.replace(payload.hex(),mutated.hex());assert badcs!=cs
(D/'WrongWriteHarness.cs').write_text(badcs,encoding='utf-8')
compiler=Path(r'C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe')
p=subprocess.run([str(compiler),'/nologo','/platform:x86','/target:exe','/out:'+str(D/'WrongWriteHarness.exe'),str(D/'WrongWriteHarness.cs')],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
assert p.returncode==0,(p.stdout,p.stderr)
write_attempts=[]
for attempt in range(5):
    negative_write=invoke(D/'WrongWriteHarness.exe',H/'cases.tsv');write_attempts.append(negative_write)
    (D/'negative_write_attempts.json').write_text(json.dumps(write_attempts,indent=2),encoding='utf-8')
    if 'FAIL startup' not in negative_write['stderr']:break
(D/'negative_write_attempt.json').write_text(json.dumps(negative_write,indent=2),encoding='utf-8')
assert negative_write['returncode']==1 and 'row write 48' in negative_write['stderr'],negative_write
after={p.name:sha(p) for p in H.iterdir() if p.is_file()}; assert before==after
result={'status':'PASS_SCOPED_SYNTHETIC_REVIEW','fixtures':len(rows),'executions':len(rows)*4,'categories':dict(origins),'table_sizes':dict(table_counts),'fixture_oracle_mismatches':mismatch,'registry_members':len(registry),'decoded_payload_instructions':len(ins),'payload_sha256':hashlib.sha256(payload).hexdigest(),'original_harness_files_unchanged':before==after,'original_hashes':before,'negative_wrong_expectation':negative,'negative_wrong_write':negative_write,'mutant_payload_sha256':hashlib.sha256(mutated).hexdigest(),'mutant_exe_sha256':sha(D/'WrongWriteHarness.exe')}
(D/'review.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
