from pathlib import Path
import struct,capstone,json,hashlib,sys
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes();base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c);ss=[struct.unpack_from('<5I',b,t-base+i*56)[1:] for i in range(n)]
def off(v):return next(f+v-a for a,s,f,z in ss if a<=v<a+min(s,z))
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
def show(a,z):
 print('RANGE',hex(a),hex(z));print('\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in d.disasm(b[off(a):off(a)+z-a],a)))
if __name__=='__main__':
 for arg in sys.argv[1:]:
  a,z=map(lambda x:int(x,16),arg.split(':'));show(a,z)
