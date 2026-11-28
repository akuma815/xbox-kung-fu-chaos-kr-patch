import struct,sys,capstone
import sys; X=open(sys.argv[1] if len(sys.argv)>1 else 'default.development.xbe','rb').read()
base=struct.unpack_from('<I',X,0x104)[0]
nsec=struct.unpack_from('<I',X,0x11C)[0]; sh=struct.unpack_from('<I',X,0x120)[0]-base
secs=[]
for i in range(nsec):
    o=sh+i*56
    fl,va,vs,ra,rs,nameaddr=struct.unpack_from('<6I',X,o)
    n=X[nameaddr-base:X.index(b'\0',nameaddr-base)].decode()
    secs.append((n,va,vs,ra,rs))
def v2r(va):
    for n,sva,vs,ra,rs in secs:
        if sva<=va<sva+rs: return ra+va-sva
    raise ValueError(hex(va))
def dis(start,end):
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    o=v2r(start); code=X[o:o+(end-start)]
    for ins in md.disasm(code,start):
        print('%08x  %-24s %s %s'%(ins.address,ins.bytes.hex(),ins.mnemonic,ins.op_str))
def cstr(va):
    o=v2r(va); return X[o:X.index(b'\0',o)]
if __name__=='__main__':
    for s in secs: print(s[0],hex(s[1]),hex(s[2]),hex(s[3]),hex(s[4]))
