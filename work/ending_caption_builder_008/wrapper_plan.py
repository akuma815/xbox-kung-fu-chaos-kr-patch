"""Prepare review-only IA-32 wrapper bytes at unselected synthetic placement.
No XBE, ISO, game memory or executable file is written.
"""
from pathlib import Path
import json,struct,hashlib,sys
import capstone,keystone
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
ASM='''pushfd
pushad
cmp dword ptr [esp + 44], 1
jne restore
mov esi, OWNER
cmp dword ptr [esi], 1
jne restore
mov ebx, dword ptr [esp + 40]
test ebx, ebx
je restore
cmp ebx, dword ptr [QUEUE_GLOBAL]
jne restore
cmp ebx, dword ptr [esi + 4]
jne restore
mov edi, dword ptr [ebx + 8]
test edi, edi
je restore
cmp edi, dword ptr [esi + 8]
jne restore
cmp dword ptr [esi + 12], 256
jne restore
mov ecx, dword ptr [ebx + 20]
cmp ecx, 246
ja restore
lea edi, [edi + ecx * 4]
lea eax, [esi + 64]
mov edx, 10
append:
mov dword ptr [edi], eax
add edi, 4
add eax, 224
dec edx
jne append
add ecx, 10
mov dword ptr [ebx + 20], ecx
mov dword ptr [esi], 0
restore:
popad
popfd
jmp DRAIN
'''
def assemble(code_va,owner_va):
    source=ASM.replace('OWNER',hex(owner_va)).replace('QUEUE_GLOBAL','0x38da10').replace('DRAIN','0x3a420')
    k=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
    code=bytes(k.asm(source,addr=code_va)[0]);d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
    ins=list(d.disasm(code,code_va));assert sum(i.size for i in ins)==len(code)
    bounds={i.address for i in ins};rel=[];listing=[]
    for i in ins:
        listing.append({'va':hex(i.address),'offset':i.address-code_va,'hex':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str})
        assert i.mnemonic in {'pushfd','pushal','cmp','jne','mov','test','je','ja','lea','add','dec','popal','popfd','jmp'}
        if i.mnemonic.startswith('j'):
            target=i.operands[0].imm
            assert target in bounds or (i is ins[-1] and target==0x3a420)
        if i.mnemonic=='mov' and i.op_str==f'esi, {hex(owner_va)}':rel.append({'kind':'owner_abs32','offset':i.address-code_va+i.imm_offset,'bytes':4,'target':hex(owner_va)})
        if any(o.type==capstone.x86.X86_OP_MEM and o.mem.disp==0x38da10 for o in i.operands):rel.append({'kind':'queue_global_abs32','offset':i.address-code_va+i.disp_offset,'bytes':4,'target':'0x38da10'})
        if i is ins[-1]:rel.append({'kind':'original_drain_rel32','offset':i.address-code_va+i.imm_offset,'bytes':4,'target':'0x3a420','origin_next':hex(i.address+i.size)})
    assert len(rel)==3 and ins[-3].mnemonic=='popal' and ins[-2].mnemonic=='popfd'
    return dict(code_va=hex(code_va),owner_va=hex(owner_va),bytes=len(code),hex=code.hex(),sha256=H(code),relocations=rel,instructions=listing)

# Bind the untouched source call and drain ABI to current actual017.
sel=json.loads((R/'docs/development_selection_017.json').read_text())
with (R/sel['artifact']).open('rb') as f:f.seek(91541504);xbe=f.read(3653632)
assert H(xbe)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
base=struct.unpack_from('<I',xbe,0x104)[0];n,t=struct.unpack_from('<II',xbe,0x11c)
sections=[struct.unpack_from('<5I',xbe,t-base+i*56)[1:] for i in range(n)]
def off(v):return next(f+v-a for a,s,f,z in sections if a<=v<a+min(s,z))
assert xbe[off(0x1833fd):off(0x1833fd)+5].hex()=='e81e70ebff'
assert xbe[off(0x3a463):off(0x3a463)+3].hex()=='c20800'
out={'status':'REVIEW_ONLY_SYNTHETIC_PLACEMENT_NOT_INSTALLABLE','native_execution_verified':False,'placement_adopted':False,'writes':[],
 'isa_profile':'IA-32 32-bit protected-mode little-endian; integer instructions only; no x87/SIMD/segments/control registers',
 'tools':{'capstone':capstone.__version__,'keystone':keystone.__version__},
 'source_xbe_sha256':H(xbe),'hook':{'va':'0x1833fd','expected_source_hex':'e81e70ebff','original_target':'0x3a420','original_call_return':'0x183402','shared_indexes':[0,1,2],'prospective_relocation':{'kind':'CALL_rel32','opcode':'e8','field_va':'0x1833fe','origin_next':'0x183402','target':'selected wrapper entry, not yet selected','formula':'signed32(target - 0x183402), verified at final placement','write_authorized':False}},
 'abi':{'entry_stack':['return address','queue pointer','queue index'],'saved_stack_bytes':36,'queue_offset_after_save':40,'index_offset_after_save':44,'exit':'Restore all saved integer registers and EFLAGS, tail-jump original drain. It returns to original caller with RET 8.','float_state':'No added floating-point/SIMD instruction; original drain unchanged'},
 'owner_fields':{'0':'armed flag: exactly 1 permits one successful append; commit clears it','4':'expected valid queue object','8':'expected valid index1 buffer','12':'validated capacity 256','24':'retained primary texture; wrapper does not change it','64':'first sprite; subsequent sprites stride 224'},
 'preconditions':['Normal 32-bit protected-mode non-debug entry: VM, RF and TF clear; no arbitrary debug-context EFLAGS preservation claim','Initialized private 2304-byte payload at owner address; source vtable and 21 pointer relocations verified','Stable texture ownership selected and established before arming','Owner is readable/writable; expected queue object and buffer are valid, mapped, nonoverlapping and unchanged while armed','Index1 buffer has 256 pointer slots and full 1024-byte extent is valid','Sole producer/consumer; no teardown, reentry, concurrent queue owner or resource release during wrapper/drain','Insertion runs in established graphics phase; storage/code placement and stack headroom reviewed'],
 'review_cases':[assemble(0x10010000,0x10000000),assemble(0x11010000,0x11000000)],
 'limits':'No publication/setup/texture release code, no event synchronization, no loader proof, no authorized hook write. One successful append only; insufficient capacity leaves armed for a later eligible drain. A retained texture lease must cover every retry; a frame-borrowed lease requires external disarm before its owner boundary ends. Disarm after commit proves dispatch, not GPU visibility.'}
for name,value in [('wrapper.asm',ASM),('wrapper_review.json',json.dumps(out,indent=2)+'\n')]:
    p=W/name
    if '--check' in sys.argv:assert p.read_text()==value
    else:
        p.write_text(value)
print('PASS review-only wrapper:',out['review_cases'][0]['bytes'],'bytes; three external relocations; no source writes')
