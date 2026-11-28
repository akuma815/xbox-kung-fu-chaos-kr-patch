"""Host-only contract experiment. Never writes an XBE, ISO or executable payload.
Symbolic hook interpreter supports ONLY listed synthetic instructions; it is not
an x86 emulator, ISA-conformance certification or deployable hook implementation.
"""
from pathlib import Path
import sys, json, struct, hashlib, copy, random
sys.dont_write_bytecode=True
import capstone, keystone
D=Path(__file__).resolve().parent; R=D.parents[1]
E=json.loads((R/'work/video_subtitle_poc_design_001/evidence.json').read_text(encoding='utf-8'))
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
regs=['eax','ecx','edx','ebx','esp','ebp','esi','edi']
def encode(asm,addr):return bytes(ks.asm(asm,addr=addr)[0])
def original_stub(s):
    # Deliberately modifies return state beyond conventional caller-saved regs.
    for i,r in enumerate(regs):
        if r!='esp':s[r]^=0x12341234+i
    s['eflags']=0x647; s['fp']='ORIGINAL_RETURN_FULL_FPU_IMAGE'
def added_stub(s):
    # Integer-only mock. Real game calls are explicitly excluded here.
    assert not s['eflags'] & 0x400, 'helper must enter with DF clear'
    for i,r in enumerate(regs):
        if r!='esp':s[r]=0xbad00000+i
    s['eflags']=0x202

def execute(ins,s,original=None):
    mem=s['mem']; stop=None
    def push(v):s['esp']-=4;mem[s['esp']]=v
    def pop():v=mem[s['esp']];s['esp']+=4;return v
    for x in ins:
        m,o=x.mnemonic,x.op_str
        if m=='pushfd':push(s['eflags'])
        elif m=='popfd':s['eflags']=pop()
        elif m=='pushal':
            oldsp=s['esp']
            for r in regs:push(oldsp if r=='esp' else s[r])
        elif m=='popal':
            for r in reversed(regs):
                v=pop()
                if r!='esp':s[r]=v
        elif m=='cld':s['eflags']&=~0x400
        elif m=='push' and o=='edi':push(s['edi'])
        elif m=='mov' and o=='edi, ecx':s['edi']=s['ecx']
        elif m=='mov' and o in ('ecx, dword ptr [edi + 0xf0]','ecx, dword ptr [edi + 0xfc]'):
            s['ecx']=mem[s['edi']+(0xf0 if '0xf0' in o else 0xfc)]
        elif m=='call':
            target=int(o,16); oldsp=s['esp']; push(x.address+x.size)
            (original_stub if target==original else added_stub)(s)
            assert pop()==x.address+x.size and s['esp']==oldsp
        elif m=='ret':stop=pop();break
        elif m=='jmp':stop=int(o,16);break
        else:raise AssertionError(('OUTSIDE_SYMBOLIC_SUBSET',m,o))
    return stop

def hook_checks():
    # Synthetic address range intentionally NOT chosen game placement.
    helpers=0x71000000
    hooks=[]; total=0
    raw=(R/'extracted/disc/default.xbe').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==E['original_sha256']
    with (R/'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso').open('rb') as f:
        f.seek(91541504);cur=f.read(len(raw))
    assert hashlib.sha256(cur).hexdigest()==E['current009_sha256']
    for n,h in enumerate(E['hooks']):
        src=bytes.fromhex(h['expected_hex']);a=int(h['start'],16);z=int(h['end'],16)
        assert raw[h['offset']:h['offset']+len(src)]==src==cur[h['offset']:h['offset']+len(src)]
        orig=list(md.disasm(src,a)); assert sum(x.size for x in orig)==len(src)
        name=h['name']; base=0x70000000+n*0x100
        target={'init_base_call':0x15cd70,'transition_base_call':0x15cf40}.get(name)
        prefix=f'call {target}; ' if target else ''
        replay='; '.join(x.mnemonic+' '+x.op_str for x in orig) if not target else ''
        asm=prefix+f'pushfd; pushad; cld; call {helpers}; popad; popfd; '+(('ret') if target else replay+f'; jmp {z}')
        code=encode(asm,base);ins=list(md.disasm(code,base))
        assert sum(x.size for x in ins)==len(code)
        # Independent codec roundtrip over precisely these generated sequences.
        reasm='; '.join(x.mnemonic+' '+x.op_str for x in ins)
        assert encode(reasm,base)==code
        detour=encode(f'{"call" if target else "jmp"} {base}',a)+b'\x90'*(len(src)-5)
        dd=list(md.disasm(detour,a));assert int(dd[0].op_str,16)==base and sum(x.size for x in dd)==len(src)
        for seed in range(64):
            rng=random.Random(seed)
            s={r:rng.randrange(0x10000000,0x20000000) for r in regs};s['esp']=0x80001000
            s['eflags']=0x202|(0x400 if seed&1 else 0);s['fp']='ENTRY_FULL_FPU_IMAGE';s['mem']={}
            s['mem'][s['esp']]=z
            for owner in [s['edi'],s['ecx']]:
                s['mem'][owner+0xf0]=rng.randrange(1,2**32);s['mem'][owner+0xfc]=rng.randrange(1,2**32)
            expected=copy.deepcopy(s)
            if target:
                original_stub(expected); expected['esp']+=4
            else:execute(orig,expected)
            actual=copy.deepcopy(s); stop=execute(ins,actual,target)
            assert stop==z
            for r in regs+['eflags','fp']:assert actual[r]==expected[r],(name,seed,r)
            if name=='destructor_entry':assert actual['mem'][actual['esp']]==expected['mem'][expected['esp']]
            total+=1
        hooks.append(dict(name=name,synthetic_address=hex(base),source_start=hex(a),source_end=hex(z),original_target=hex(target) if target else None,listing=[f'{x.address:08x} {x.bytes.hex():24} {x.mnemonic} {x.op_str}' for x in ins],detour_hex=detour.hex(),symbolic_cases=64))
    return hooks,total

class Sidecars:
    """Abstract owned-list protocol, deliberately not the native allocator ABI."""
    def __init__(self): self.nodes={};self.alloc=set();self.freed=set();self.events=[];self.seq=0
    def malloc(self,kind):self.seq+=1;p=(kind,self.seq);self.alloc.add(p);return p
    def free(self,p):assert p in self.alloc and p not in self.freed;self.freed.add(p);self.events.append(('free',p))
    def remove(self,owner):
        node=self.nodes.pop(owner,None)
        if not node:return
        self.events.append(('unlink',owner));p=node['text'];node['text']=None
        if p:self.events.append(('destruct_text',p));self.free(p)
        self.free(node['ptr'])
    def init(self,owner,field,alloc_ok=True):
        self.remove(owner)
        assert len(field)==32
        if field.split(b'\0',1)[0]!=b'video\\nc_intro' or b'\0' not in field or not alloc_ok:return
        self.nodes[owner]=dict(ptr=self.malloc('node'),movie=None,baseline=None,prev=None,text=None,attempted=False,disabled=False)
    def draw(self,owner,movie,baseline,now,ready=True,state=2,terminal=False,resident=True,factory_ok=True):
        n=self.nodes.get(owner)
        if not n:return False
        if terminal or state in (3,4,5):self.remove(owner);return False
        if n['disabled'] or state not in (1,2) or not movie or not ready:return False
        if n['movie'] is None:n['movie']=movie;n['baseline']=baseline
        elif (movie,baseline)!=(n['movie'],n['baseline']):n['disabled']=True;return False
        if now<baseline:n['disabled']=True;return False
        elapsed=now-baseline
        if n['prev'] is not None and elapsed<n['prev']:n['disabled']=True;return False
        n['prev']=elapsed
        if not 10000000<=elapsed<30000000:return False
        if not n['attempted']:
            n['attempted']=True
            if not resident or not factory_ok:n['disabled']=True;return False
            n['text']=self.malloc('text');self.events.append(('layout',n['text']))
        # Means eligible, not GPU submission. Native draw is never invoked.
        return True
    def finish(self):
        for owner in list(self.nodes):self.remove(owner)
        assert self.alloc==self.freed

def lifecycle_checks():
    tests=[]
    exact=b'video\\nc_intro\0'.ljust(32,b'\0')
    def check(name,fn):fn();tests.append(name)
    def names():
        s=Sidecars()
        for n in [b'VIDEO\\nc_intro',b'nc_intro',b'video\\nc_intro2',b'video\\nc_intro'+b'x'*18]:
            s.init(1,n.ljust(32,b'\0'));assert not s.nodes
        s.init(1,exact);assert 1 in s.nodes;s.finish()
    check('exact_32byte_filename_nul_and_no_substring_match',names)
    def ownership():
        s=Sidecars();s.init(1,exact,False);assert not s.nodes
        s.init(1,exact);s.init(2,exact);assert len(s.nodes)==2
        assert s.draw(1,100,0,10000000);s.init(1,exact);assert len(s.nodes)==2
        assert [x[0] for x in s.events][-4:]==['unlink','destruct_text','free','free']
        s.remove(1);s.remove(1);s.remove(99);s.finish()
    check('allocation_failure_multiowner_reinit_unlink_clear_destroy_free_idempotence',ownership)
    for phase in (3,4,5):
        def exitcase(phase=phase):
            s=Sidecars();s.init(1,exact);assert s.draw(1,1,0,10000000)
            assert not s.draw(1,1,0,15000000,state=phase);assert not s.nodes;s.finish()
        check(f'exit_phase_{phase}_cleans_once',exitcase)
    def terminal():
        s=Sidecars();s.init(1,exact);assert not s.draw(1,1,0,10000000,terminal=True);s.finish()
    check('terminal_before_first_draw',terminal)
    def boundary():
        s=Sidecars();s.init(1,exact)
        for elapsed,want in [(9999999,False),(10000000,True),(29999999,True),(30000000,False)]:assert s.draw(1,1,2**32,2**32+elapsed)==want
        assert len([x for x in s.events if x[0]=='layout'])==1;s.finish()
    check('half_open_timer_low_word_rollover_single_factory',boundary)
    for kind in ('movie','baseline','backward','before_baseline','residency','factory'):
        def failure(kind=kind):
            s=Sidecars();s.init(1,exact)
            if kind in ('residency','factory'):
                assert not s.draw(1,1,10,10000010,resident=kind!='residency',factory_ok=kind!='factory')
            else:
                assert s.draw(1,1,10,10000010)
                kwargs={'movie':1,'baseline':10,'now':10000011}
                if kind=='movie':kwargs['movie']=2
                if kind=='baseline':kwargs['baseline']=11
                if kind=='backward':kwargs['now']=10000009
                if kind=='before_baseline':kwargs['now']=9
                assert not s.draw(1,**kwargs)
            assert not s.draw(1,1,10,20000010);assert s.nodes[1]['disabled'];s.finish()
        check('latched_'+kind,failure)
    def readiness():
        s=Sidecars();s.init(1,exact)
        assert not s.draw(1,None,0,10000000)
        assert not s.draw(1,1,0,10000000,ready=False)
        assert s.nodes[1]['movie'] is None
        assert s.draw(1,1,0,10000000);s.finish()
    check('no_bind_before_first_picture_and_movie',readiness)
    def many():
        s=Sidecars()
        for _ in range(100):
            for owner in range(8):s.init(owner,exact);s.draw(owner,owner+1,0,10000000)
            for owner in range(8):s.remove(owner)
        s.finish();assert len(s.alloc)==1600
    check('100_reentries_eight_owners_balanced_1600_allocations',many)
    return tests

def abi_checks():
    # Current009 equality of these ranges was independently established by the
    # design collector. Inspect decoded returns rather than infer C++ ABI names.
    specs={'text_factory_literal':12,'text_layout':8,'text_draw':4,'time_wrapper':8}
    result=[]
    for name,n in specs.items():
        r=next(r for r in E['ranges'] if r['name']==name)
        ii=list(md.disasm(bytes.fromhex(r['hex']),int(r['start'],16)))
        rr=[x for x in ii if x.mnemonic=='ret']
        assert rr and all(int(x.op_str,0)==n for x in rr),(name,rr)
        result.append(dict(name=name,callee_stack_pop=n,return_sites=[hex(x.address) for x in rr]))
    literal='라이트!\0'.encode('utf-16le')
    assert literal==bytes.fromhex('7cb774c7b8d221000000')
    return result

def main():
    hooks,total=hook_checks();tests=lifecycle_checks();abis=abi_checks()
    report=dict(status='HOST_ONLY_NOT_DEPLOYABLE',source_sha256=E['original_sha256'],current009_sha256=E['current009_sha256'],tools=dict(capstone=capstone.__version__,keystone=keystone.__version__),isa='IA-32 legacy 32-bit mode, integer-only synthetic wrappers; no x87/MMX/SSE instructions',hook_scope='Four mock-helper wrappers assembled by Keystone, decoded by Capstone, codec roundtrip and subset symbolic effects only. Not full ISA conformance, no game helper calls, no native execution.',hooks=hooks,native_callee_pop_evidence=abis,symbolic_cases=total,lifecycle_tests=tests,literal_utf16le='라이트!\0'.encode('utf-16le').hex(),native_draw_enabled=False,full_cpu_preservation_gate='BLOCKED for native text/allocation calls: no proven game/loader FPU save contract. FXSAVE is not emitted.',gpu_gate='BLOCKED pending residency/GPU report',outputs='JSON and textual listing only; machine bytes remain JSON text and process memory')
    raw=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    out=D/'hook_lifecycle_evidence.json'
    listing='HOST-ONLY MOCK WRAPPERS. NOT GAME CODE OR A DEPLOYABLE PATCH.\n\n'+'\n\n'.join(h['name']+'\n'+'\n'.join(h['listing']) for h in hooks)+'\n'
    if '--check' in sys.argv:
        assert out.read_text(encoding='utf-8')==raw
        assert (D/'synthetic_hooks.txt').read_text(encoding='utf-8')==listing
    else:
        out.write_text(raw,encoding='utf-8');(D/'synthetic_hooks.txt').write_text(listing,encoding='utf-8')
    print(json.dumps(dict(symbolic_cases=total,lifecycle_contract_cases=len(tests),status=report['status'])))
if __name__=='__main__':main()
