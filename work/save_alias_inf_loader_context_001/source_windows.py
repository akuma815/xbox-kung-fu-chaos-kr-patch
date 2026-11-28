from pathlib import Path
import struct,capstone,json,hashlib,sys
P=Path(__file__).resolve().parent;R=P.parents[1];b=(R/'extracted/disc/default.xbe').read_bytes()
e=json.loads((R/'work/save_alias_compatibility_design_002/evidence.json').read_text())
def off(a):
 for s in e['source_sections']:
  if s['va']<=a<s['va']+s['raw_size']:return s['file_offset']+a-s['va']
def dump(a,z):
 data=b[off(a):off(a)+z-a];return '\n'.join(f'{i.address:08X} {i.bytes.hex():20s} {i.mnemonic} {i.op_str}' for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(data,a))
if __name__=='__main__':print(dump(int(sys.argv[1],16),int(sys.argv[2],16)))
