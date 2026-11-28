"""Read-only/default FES UNLOCK registration adjunct; --write create-only; --check exact."""
from pathlib import Path
import hashlib,json,struct,argparse
import capstone
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'nc_success_unlock_registration_adjunct.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def build():
 b=(ROOT/'extracted/disc/default.xbe').read_bytes();assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
 def off(v,n=1):
  ss1=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];assert len(ss1)==1;s=ss1[0];return s[3]+v-s[1]
 def raw(v,n):return b[off(v,n):off(v,n)+n]
 def dat(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex())
 assert raw(0x2eb578,7)==b'UNLOCK\0';assert raw(0x2eb2d8,18)==b'SCREEN_TYPE_CHAIN\0'
 anchors={0x14b819:'8d4610',0x14b81c:'894614',0x14b81f:'8900',0x14d84d:'e8be2e0000',0x150723:'e8e849ffff',0x145162:'c70628c42e00',0x150739:'8b7714',0x150754:'895808',0x15076b:'c687bc01000001',0x14f773:'8b4610',0x14f776:'8b4808',0x14f77b:'ff5224',0x14f781:'e8ca13ffff',0x14e0ff:'894368',0x14fb51:'c7420404000000'}
 for v,h in anchors.items():assert raw(v,len(bytes.fromhex(h))).hex()==h,hex(v)
 ranges=[('screen_list_constructor',0x14b810,0x14b85b),('screen_chain_type',0x14fb3d,0x14fb5a),('UNLOCK_exact_tag_dispatch',0x14d835,0x14d8dd),('UNLOCK_factory_and_list_registration',0x150710,0x150774),('UNLOCK_constructor_vtable',0x145110,0x145173),('OPTION_uses_other_lists',0x1501f0,0x150287),('SUBTITLE_registers_screen68',0x14e0cf,0x14e102),('screen_subtitle_actual_branch',0x14f6f0,0x14f834),('subtitle_factory',0x140b50,0x140ba8)]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ev=[]
 for name,a,z in ranges:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size))
  ev.append(dict(name=name,**dat(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 p='extracted/jam/front_end_en/unlockgeneric.fes';fes=(ROOT/p).read_bytes();assert fes.count(b'<UNLOCK\t')==1 and fes.count(b'<OPTION\t')==1 and fes.count(b'<SUBTITLE ')==1
 # Exact empty-list insertion model from ctor and150754..150763.
 screen=0x10000000;node=0x20000000;obj=0x30000000;mem={screen+0x10:screen+0x10,screen+0x14:screen+0x10}
 esi=mem[screen+0x14];mem[node+8]=obj;edx=mem[esi];mem[node+4]=esi;mem[node]=edx;ecx=mem[esi];mem[ecx+4]=node;mem[esi]=node
 assert mem[mem[screen+0x10]+8]==obj
 return dict(schema_version=1,purpose='Missing FES UNLOCK construction/list registration link for exact four NC success messages.',source_xbe_sha256=sha(b),source_fes=dict(path=p,sha256=sha(fes),raw_hex=fes.hex(),text=fes.decode('cp1252')),evidence=ev,anchors={hex(v):h for v,h in anchors.items()},unlock_tag=dat(0x2eb578,7),vtable=dat(0x2ec428,40),actual_branch='screen type4(CHAIN), screen+0x1BC nonzero -> screen+0x10 first list node -> payload+8 UNLOCK object -> vtable+0x24 ->0x145FC0 ->0x140B50 ->style3. screen+0x74 branch is not used.',list_model_pass=True,conditions=['Exact source FES, newly constructed/cleared screen list, successful allocations and normal parser path.','Single UNLOCK is the only object in this FES registered in screen+0x10 list. OPTION factory registers separate+0x24 and+0x4C lists; SUBTITLE stores screen+0x68.','All runtime screen mutations and overlays not excluded; no UI or runtime execution.'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();bb=(json.dumps(build(),indent=2)+'\n').encode()
 if a.write:
  with OUT.open('xb') as f:f.write(bb)
 if a.check:assert OUT.read_bytes()==bb
 print('PASS '+sha(bb))
if __name__=='__main__':main()


