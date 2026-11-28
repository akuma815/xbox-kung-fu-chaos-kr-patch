from pathlib import Path
import json, hashlib, struct, subprocess, sys, os
from keystone import Ks, KS_ARCH_X86, KS_MODE_32
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
D=Path(__file__).resolve().parent
W=D.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
for rel in ['save_alias_compatibility_design_002/evidence.json','save_alias_compatibility_design_002/DESIGN.md','save_alias_compatibility_design_002/matcher_proposal.asm','save_alias_machinecode_verify_001/verification.json','save_alias_machinecode_verify_001/synthetic_payload.bin','save_alias_candidate_review_001/report.json','save_alias_candidate_review_001/pins.json']:
    inputs[rel]=sha((W/rel).read_bytes())
payload=(W/'save_alias_machinecode_verify_001/synthetic_payload.bin').read_bytes()
assert len(payload)==195 and sha(payload)=='8934d2be5da6d1ea507a7f711dd6afe47ab7dc41a6a59cf1a755eabf19f660d8'
r=json.loads((W/'save_alias_candidate_review_001/report.json').read_text(encoding='utf-8'))
registry=r['registry']; assert len(registry)==56
C=0x10003000; TOP=0x10002000; MENU=0x10007000; ROW=0x10005010; NAME=0x10009f00
asm={}
def emit(label,address,source):
    b=bytes(Ks(KS_ARCH_X86,KS_MODE_32).asm(source,address)[0]); ins=list(Cs(CS_ARCH_X86,CS_MODE_32).disasm(b,address)); assert sum(i.size for i in ins)==len(b)
    asm[label]={'address':hex(address),'source':source,'hex':b.hex(),'sha256':sha(b),'disassembly':[f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in ins]}
    return b
wrapper=emit('wrapper',0x1000d000,f'''pushfd; pushad; mov dword ptr [{C}],esp; mov esp,{TOP}; push dword ptr [{C+4}]; popfd; mov eax,0x11223344; mov ecx,0x22334455; mov edx,0x33445566; mov ebx,0x44556677; mov ebp,0x10; mov esi,0x66778899; mov edi,{MENU}; jmp 0x15aeaf''')
continuation=emit('continuation',0x15af72,f'''pushfd; pushad; cld; mov esi,esp; mov edi,{C+64}; mov ecx,9; rep movsd dword ptr es:[edi], dword ptr [esi]; mov dword ptr [{C+12}],1; mov esp,dword ptr [{C}]; popad; popfd; ret''')
lookup=emit('lookup_stub',0x136a20,f'''inc dword ptr [{C+16}]; cmp dword ptr [esp],0x15aef8; jne bad; cmp dword ptr [esp+4],0x55667788; jne bad; cmp dword ptr [esp+8],0x15af6c; jne bad; cmp dword ptr [esp+12],{TOP-40}; jne bad; jmp ok; bad: mov dword ptr [{C+24}],1; ok: mov eax,dword ptr [{C+8}]; mov byte ptr [{TOP-40}],al; mov eax,dword ptr [{C+28}]; mov ecx,0xc1c1c1c1; mov edx,0xd2d2d2d2; cld; cmp ecx,edx; ret 12''')
free=emit('free_stub',0x208331,f'''inc dword ptr [{C+20}]; cmp dword ptr [esp],0x15af60; jne bad; cmp dword ptr [esp+4],0x100070c0; jne bad; jmp ok; bad: mov dword ptr [{C+24}],2; ok: mov eax,0xa3a3a3a3; mov ecx,0xc3c3c3c3; mov edx,0xd3d3d3d3; cld; cmp ecx,edx; ret''')
def table(rows):
    out=b''
    for x in rows:
        b=x['suffix'].encode('utf-16le'); out+=struct.pack('<HH',0x100+len(b)//2,0x101+2*x['pair'][0]+x['pair'][1]//2)+b
    return out+b'\x00\x01'
union=table(registry)
assert len(union)<4096
cases=[]
def add(label,name,t,expect=None,missing=False,raw=False):
    b=name if raw else (name+'\0').encode('utf-16le')
    assert len(b)<=256 and len(t)<=4096
    b=b+b'\xa5'*(256-len(b))
    lookup_count=int(0x31<=struct.unpack('<H',b[:2])[0]<=0x39)
    cases.append([label,b.hex(),t.hex(),*(expect or [-7,-9]),int(missing),lookup_count])
for x in registry:
    for slot in range(1,100): add(f"positive:{x['origin']}:{x['id']}:{slot}",str(slot)+x['suffix'],union,x['pair'])
s=registry[0]['suffix']; pair=registry[0]['pair']
for n in ['', '0'+s,'00'+s,'01'+s,'100'+s,'-1'+s,'+1'+s,' 1'+s,'1'+s+' ','1'+s+'x','1unknown','１'+s,'1'+s.lower(),'1'+s[1:], '1'+s+'\0extra']:
    # Embedded NUL is intentionally accepted because matching is C-string based.
    add('negative-or-nul:'+repr(n),n,union,pair if '\0extra' in n else None)
add('missing-key','1'+s,union,missing=True)
add('same-duplicate','1'+s,table([registry[0],registry[0]]),pair)
add('conflicting-duplicate','1'+s,table([registry[0],dict(suffix=s,pair=[0,2])]))
add('empty-table','1'+s,b'\x00\x01')
for code in [0x100,0x10f,0xffff]:
    bad=bytearray(table([registry[0]])); struct.pack_into('<H',bad,2,code)
    add('invalid-matched-code:'+hex(code),'1'+s,bytes(bad))
    add('invalid-unmatched-code:'+hex(code),'1unknown',bytes(bad))
for length in [0,0xff,0x17e,0xffff]: add('invalid-length:'+hex(length),'1'+s,struct.pack('<H',length))
for slot in [1,9,10,99]:
    long='가'*125; add('maximum:'+str(slot),str(slot)+long,table([dict(suffix=long,pair=[6,2])]),[6,2])
add('non-NUL128',('99'+'가'*126).encode('utf-16le'),table([dict(suffix='가'*125,pair=[6,2])]),raw=True)
add('surrogate-pair','99. 💥',table([dict(suffix='. 💥',pair=[5,2])]),[5,2])
add('early-NUL','1\0'+s,union)
# Historical fixtures are explicitly synthetic, not shipped aliases.
for gen in [1,2]:
    for stage in range(7):
        for mode in [0,2]:
            suffix=f'. 이전가상{gen}단계{stage}모드{mode}'
            t=table([dict(suffix=suffix,pair=[stage,mode])])
            for slot in [1,9,10,99]:add(f'historical-synthetic:{gen}:{stage}:{mode}:{slot}',str(slot)+suffix,t,[stage,mode])
(D/'cases.tsv').write_text('\n'.join('\t'.join(map(str,c)) for c in cases)+'\n',encoding='utf-8')
(D/'assembly.json').write_text(json.dumps(asm,indent=2),encoding='utf-8')
(D/'pins.json').write_text(json.dumps({'inputs':inputs,'payload_sha256':sha(payload),'case_count':len(cases),'cases_sha256':sha((D/'cases.tsv').read_bytes()),'scope':'host WOW64 synthetic execution only'},indent=2),encoding='utf-8')
cs=r'''
using System; using System.IO; using System.Runtime.InteropServices; using System.Collections.Generic;
class Harness {
[DllImport("kernel32", SetLastError=true)] static extern IntPtr VirtualAlloc(IntPtr p, UIntPtr n, uint type, uint prot);
[DllImport("kernel32", SetLastError=true)] static extern bool VirtualProtect(IntPtr p, UIntPtr n,uint prot,out uint old);
[DllImport("kernel32")] static extern uint SetErrorMode(uint mode);
[DllImport("kernel32")] static extern IntPtr GetCurrentProcess();
[DllImport("kernel32")] static extern bool FlushInstructionCache(IntPtr p,IntPtr a,UIntPtr n);
[UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate void Run();
const int C=0x10003000, TOP=0x10002000, ROW=0x10005010, MENU=0x10007000, NAME=0x10009f00;
static byte[] Hex(string x){byte[] b=new byte[x.Length/2];for(int i=0;i<b.Length;i++)b[i]=Convert.ToByte(x.Substring(i*2,2),16);return b;}
static void Require(bool b,string s){if(!b)throw new Exception(s);}
static void Reserve(int a,int n){Require(VirtualAlloc((IntPtr)a,(UIntPtr)n,0x2000,1)==(IntPtr)a,"reserve "+a.ToString("x")+" Win32="+Marshal.GetLastWin32Error());}
static void Commit(int a){Require(VirtualAlloc((IntPtr)a,(UIntPtr)4096,0x1000,4)==(IntPtr)a,"commit");}
static void Protect(int a,uint p){uint old;Require(VirtualProtect((IntPtr)a,(UIntPtr)4096,p,out old),"protect");}
static void Put(int a,byte[] b){Marshal.Copy(b,0,(IntPtr)a,b.Length);}
static byte[] Get(int a,int n){byte[] b=new byte[n];Marshal.Copy((IntPtr)a,b,0,n);return b;}
static void I(int a,int v){Marshal.WriteInt32((IntPtr)a,v);}
static int R(int a){return Marshal.ReadInt32((IntPtr)a);}
static void Fill(int a,int n,byte v){byte[] b=new byte[n];for(int i=0;i<n;i++)b[i]=v;Put(a,b);}
static string context="startup";
static int Main(string[] args){SetErrorMode(3);try{
Require(IntPtr.Size==4,"not x86");
foreach(int a in new int[]{0x130000,0x150000,0x200000,0x380000})Reserve(a,65536);
Reserve(0x10000000,0x10000);
foreach(int a in new int[]{0x136000,0x15a000,0x208000,0x38d000,0x10001000,C,0x10005000,MENU,0x10009000,0x1000b000,0x1000d000})Commit(a);
foreach(int a in new int[]{0x136000,0x15a000,0x208000,0x1000d000})Fill(a,4096,0xcc);
__CODE__
foreach(int a in new int[]{0x136000,0x15a000,0x208000,0x1000d000})Protect(a,0x20);
Require(FlushInstructionCache(GetCurrentProcess(),IntPtr.Zero,UIntPtr.Zero),"flush");
I(0x38d6e0,MENU);Protect(0x38d000,2); Fill(MENU,4096,0x5a);I(MENU+0x7c,0x10005000);I(MENU+0x68,0x55667788);Protect(MENU,2);
Run run=(Run)Marshal.GetDelegateForFunctionPointer((IntPtr)0x1000d000,typeof(Run));
string[] lines=File.ReadAllLines(args[0]);int passed=0;int limit=args.Length>1?Int32.Parse(args[1]):lines.Length;
int[] flagPatterns={0x202,0xad7,0x602,0xed7};
for(int ci=0;ci<Math.Min(limit,lines.Length);ci++){
string[] p=lines[ci].Split('\t');byte[] name=Hex(p[1]), table=Hex(p[2]);int stage=Int32.Parse(p[3]),mode=Int32.Parse(p[4]),missing=Int32.Parse(p[5]),calls=Int32.Parse(p[6]);
foreach(int flags in flagPatterns){context=ci+":"+p[0]+":flags="+flags.ToString("x");
Protect(0x10009000,4);Fill(0x10009000,4096,0x5c);Put(NAME,name);Protect(0x10009000,2);
Protect(0x1000b000,4);Fill(0x1000b000,4096,0x6d);int tptr=0x1000c000-table.Length;Put(tptr,table);Protect(0x1000b000,2);
Fill(0x10005000,4096,0x7e);I(ROW+12,NAME-0x244);I(ROW+0x20,-7);I(ROW+0x24,-9);byte[] expected=Get(0x10005000,4096);Array.Copy(BitConverter.GetBytes(stage),0,expected,0x30,4);Array.Copy(BitConverter.GetBytes(mode),0,expected,0x34,4);
Fill(0x10001000,4096,0xa6);Fill(C,4096,0);I(C+4,flags);I(C+8,1-missing);I(C+28,missing==1?MENU+0xc0:tptr);
run();
Require(R(C+12)==1,"continuation");Require(R(C+16)==calls,"lookup count");Require(R(C+20)==missing*calls,"free count");Require(R(C+24)==0,"helper ABI");
int[] regs={MENU,unchecked((int)0x66778899),0x10,TOP-4,0x44556677,0x33445566,0x22334455,0x11223344};
for(int j=0;j<8;j++)Require(R(C+64+j*4)==regs[j],"register "+j);
Require((R(C+96)&0xcd5)==(flags&0xcd5),"arithmetic flags / DF");
byte[] actual=Get(0x10005000,4096);for(int j=0;j<4096;j++)Require(actual[j]==expected[j],"row write "+j);
byte[] stack=Get(0x10001000,4096-56);foreach(byte b in stack)Require(b==0xa6,"stack below own/stub bound");
passed++;
}
if(ci%1000==0)Console.WriteLine("progress cases="+(ci+1)+" executions="+passed);
}
Console.WriteLine("PASS cases="+Math.Min(limit,lines.Length)+" executions="+passed+" x86="+(IntPtr.Size==4));return 0;
}catch(Exception e){Console.Error.WriteLine("FAIL "+context+" "+e);return 1;}}
}
'''
puts=[]
for addr,b in [(0x15aeaf,payload),(0x15af72,continuation),(0x136a20,lookup),(0x208331,free),(0x1000d000,wrapper)]: puts.append(f'Put(0x{addr:x},Hex("{b.hex()}"));')
(D/'Harness.cs').write_text(cs.replace('__CODE__','\n'.join(puts)),encoding='utf-8')
print('Prepared',len(cases),'cases',len(cases)*4,'executions; exact payload',sha(payload))

