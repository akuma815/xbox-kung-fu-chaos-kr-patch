from pathlib import Path
import struct,capstone,json
R=Path(__file__).resolve().parents[2]; b=(R/'extracted/disc/default.xbe').read_bytes()
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def dis(a,z):
 for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(b[off(a):off(a)+z-a],a):print(hex(i.address),i.mnemonic,i.op_str)
if __name__=='__main__':
 dis(0x15ad80,0x15b030)
 print(json.dumps(json.loads((R/'work/analysis/ui_font_requirements_018.json').read_text())['unknown_route_entries'],indent=2))
