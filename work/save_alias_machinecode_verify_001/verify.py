"""Isolated final-placement/static verification. Never runs or modifies game code."""
from pathlib import Path
import json, hashlib, struct, sys
import capstone as cs
import keystone as ks
P=Path(__file__).resolve().parent
ROOT=P.parents[1]; OLD=ROOT/'work/save_alias_compatibility_design_002'
START,END,KEY=0x15aeaf,0x15af72,0x15af6c
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={p: p.read_bytes() for p in OLD.iterdir() if p.is_file()}
xbe=ROOT/'extracted/disc/default.xbe'; b=xbe.read_bytes()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
e=json.loads((OLD/'evidence.json').read_text())
source='\n'.join(s.split(';')[0] for s in (OLD/'matcher_proposal.asm').read_text().splitlines())
k=ks.Ks(ks.KS_ARCH_X86,ks.KS_MODE_32); d=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);d.detail=True
code=bytes(k.asm(source,START)[0]); assert len(code)==182 and sha(code)==e['code_block']['proposed_code_sha256']
payload=code+b'\x90'*(KEY-START-len(code))+b'KRSC1\0';assert len(payload)==195
ins=list(d.disasm(code,START));assert sum(i.size for i in ins)==len(code)
by={i.address:i for i in ins}; rows=[]; roundtrips=[]; edges={};writes=[]
allowed={'pushfd','pushal','cld','mov','lea','add','movzx','sub','cmp','ja','push','call','pop','jecxz','xor','je','repe cmpsw','jne','inc','test','jmp','dec','shr','and','popal','popfd'}
for i in ins:
    assert i.mnemonic in allowed,(i.mnemonic,i.op_str)
    text=i.mnemonic+(' '+i.op_str if i.op_str else '')
    re=bytes(k.asm(text,i.address)[0]); ri=list(d.disasm(re,i.address))
    assert len(ri)==1 and (ri[0].mnemonic,ri[0].op_str)==(i.mnemonic,i.op_str),(text,re.hex())
    roundtrips.append({'va':hex(i.address),'exact_bytes':re==i.bytes,'reassembled':re.hex()})
    branch=i.group(cs.CS_GRP_JUMP); call=i.group(cs.CS_GRP_CALL)
    if branch or call:
        assert i.operands[0].type==cs.x86.X86_OP_IMM
        t=i.operands[0].imm
        assert t in by or t in [END,0x136a20,0x208331]
    succ=([t] if i.mnemonic=='jmp' else [i.address+i.size,t]) if branch else [i.address+i.size]
    if call: assert t in [0x136a20,0x208331]
    edges[i.address]=succ
    for o in i.operands:
        if o.type==cs.x86.X86_OP_MEM and o.access & cs.CS_AC_WRITE:
            writes.append({'va':hex(i.address),'text':text})
    rows.append({'va':hex(i.address),'size':i.size,'bytes':i.bytes.hex(),'instruction':text,'groups':[i.group_name(g) for g in i.groups]})
assert len(writes)==2 and all('[ebp + 0x2' in w['text'] for w in writes)
# Explore CFG stack effects, with only documented helper cleanup assumed.
seen=set(); todo=[(START,0)]; depths={};maximum=0; exits=[]
while todo:
    a,depth=todo.pop()
    if (a,depth) in seen:continue
    seen.add((a,depth));assert len(seen)<1000
    if a==END:exits.append(depth);assert depth==0;continue
    assert a in by,'fallthrough into padding/key'
    assert a not in depths or depths[a]==depth,'inconsistent stack merge'
    depths[a]=depth;i=by[a];m=i.mnemonic
    maximum=max(maximum,depth)
    if m in ['push','pushfd']:depth+=4
    elif m=='pushal':depth+=32
    elif m in ['pop','popfd']:depth-=4
    elif m=='popal':depth-=32
    elif m=='call':
        maximum=max(maximum,depth+4)
        if i.operands[0].imm==0x136a20:depth-=12
    elif m=='add' and i.op_str=='esp, 4':depth-=4
    assert depth>=0
    maximum=max(maximum,depth)
    todo.extend((s,depth) for s in edges[a])
assert maximum==56 and set(depths)==set(by) and exits==[0]
# Declared linear-decoding scope only; no claim of global function discovery.
A,Z=0x15acf0,0x15cce0
scope=list(d.disasm(b[A-0x10000:Z-0x10000],A));assert sum(i.size for i in scope)==Z-A
refs=[];indirect=[]
for i in scope:
    for o in i.operands:
        if o.type==cs.x86.X86_OP_IMM and START<=o.imm<END:
            refs.append({'va':hex(i.address),'text':i.mnemonic+' '+i.op_str,'target':hex(o.imm),'source_owned':START<=i.address<END})
        if o.type==cs.x86.X86_OP_MEM and START<=o.mem.disp<END:
            refs.append({'va':hex(i.address),'text':i.mnemonic+' '+i.op_str,'memory_displacement':hex(o.mem.disp),'source_owned':START<=i.address<END})
    if (i.group(cs.CS_GRP_JUMP) or i.group(cs.CS_GRP_CALL)) and i.operands[0].type!=cs.x86.X86_OP_IMM:
        indirect.append({'va':hex(i.address),'text':i.mnemonic+' '+i.op_str})
assert all(r['source_owned'] for r in refs)
# Rescan raw branch hints with per-opcode exact end bounds; include owned START in absolute scan.
base=struct.unpack_from('<I',b,0x104)[0];n,h=struct.unpack_from('<II',b,0x11c)
hints=[]; scanned=[]
for idx in range(n):
    flags,va,vs,off,size=struct.unpack_from('<5I',b,h-base+idx*56)
    if not flags&4:continue
    raw=b[off:off+size];scanned.append({'va':hex(va),'raw_size':size})
    for j in range(len(raw)):
        op=raw[j];length=5 if op in [0xe8,0xe9] else 2 if op==0xeb or 0x70<=op<=0x7f else 6 if op==15 and j+1<len(raw) and 0x80<=raw[j+1]<=0x8f else 0
        if not length or j+length>len(raw):continue
        disp=int.from_bytes(raw[j+length-(1 if length==2 else 4):j+length],'little',signed=True)
        target=va+j+length+disp
        if START<=target<END and not START<=va+j<END:hints.append({'va':hex(va+j),'target':hex(target)})
absolute=[]
for target in range(START,END):
    needle=struct.pack('<I',target);at=b.find(needle)
    while at>=0:
        absolute.append({'file_offset':hex(at),'target':hex(target)});at=b.find(needle,at+1)
result={'status':'STATIC_ONLY_EXECUTION_BLOCKED','profile':'Intel Pentium III / IA-32 32-bit protected flat DS=ES, default operand/address 32, legacy integer instructions; no SSE/MMX/x87 emitted. This is a generated-subset check, not exhaustive ISA conformance.',
'versions':{'python':sys.version,'keystone':ks.__version__,'capstone':cs.__version__},
'payload':{'start':hex(START),'end_exclusive':hex(END),'instruction_bytes':len(code),'padding_bytes':7,'key_bytes':6,'sha256':sha(payload)},
'instructions':rows,'roundtrip_generated_instructions':roundtrips,'cfg_edges':{hex(a):[hex(v) for v in z] for a,z in edges.items()},
'stack':{'max_bytes_excluding_helper_frames':maximum,'all_reachable_instruction_count':len(depths),'continuation_depths':exits,'conditional_on':'lookup RET 12, free caller cleanup, helper register/flags ABI as documented; helpers not executed'},
'explicit_nonstack_write_sites':writes,
'source_reference_audit':{'scope':[hex(A),hex(Z)],'decoded_bytes':Z-A,'instructions':len(scope),'references_into_owned':refs,'unresolved_indirect_transfers':indirect,'raw_scanned_sections':scanned,'external_raw_branch_hints':hints,'absolute_hints_including_start':absolute,'limit':'Linear decoding and raw heuristics are not exhaustive CFG, indirect-reference, read/write or runtime generation proof.'},
'execution_blocker':'Unicorn absent in both installed Python 3.12 and 3.14; no qemu-i386/qemu-system-i386 on PATH or common Program Files qemu location. No engine installed. No machine-code execution claimed.',
'inputs':{str(p.relative_to(ROOT)):sha(v) for p,v in inputs.items()},'source_xbe_sha256':sha(b)}
for p,v in inputs.items():assert p.read_bytes()==v
assert xbe.read_bytes()==b
for name,blob in [('synthetic_payload.bin',payload),('verification.json',(json.dumps(result,indent=2)+'\n').encode()),('disassembly.txt',('\n'.join(f"{i.address:08x} {i.bytes.hex():22} {i.mnemonic} {i.op_str}" for i in ins)+'\n').encode())]:
    dest=P/name
    if '--check' in sys.argv:assert dest.read_bytes()==blob,name
    else:
        with dest.open('xb') as f:f.write(blob)
print(json.dumps({'instruction_count':len(ins),'maximum_stack':maximum,'explicit_writes':writes,'source_refs':len(refs),'indirect_transfers':len(indirect),'raw_hints':hints,'absolute_hints':absolute,'execution':'blocked, not attempted'}))
