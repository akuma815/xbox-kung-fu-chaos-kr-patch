"""Static, file-only: bounded disassembly of the frame/drain/teardown sites in the actual017 XBE.
Usage: python -B analyze.py XBE_PATH  -> writes evidence.json next to this script."""
import sys,json,hashlib,struct,capstone
from pathlib import Path
X=Path(sys.argv[1]).read_bytes()
SHA=hashlib.sha256(X).hexdigest(); assert SHA=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce',SHA
base=struct.unpack_from('<I',X,0x104)[0]; n=struct.unpack_from('<I',X,0x11C)[0]; sh=struct.unpack_from('<I',X,0x120)[0]-base
secs=[]
for i in range(n):
    fl,va,vs,ra,rs,na=struct.unpack_from('<6I',X,sh+i*56)
    secs.append((X[na-base:X.index(b'\0',na-base)].decode(),va,vs,ra,rs))
def v2r(va):
    for nm,sva,vs,ra,rs in secs:
        if sva<=va<sva+rs: return ra+va-sva
    raise ValueError(hex(va))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
RANGES={'scene_run_loop_call':(0x1763d7,0x1763e1),'scene_run_loop':(0x1a1620,0x1a1675),
 'frame_render':(0x1a1cd0,0x1a1da4),'render_subcall_tail_to_scheduler':(0x15ecd4,0x15ece5),
 'scheduler_entry':(0x183310,0x18333f),'scheduler_drain_dispatch':(0x1833df,0x183410),
 'drain':(0x3a420,0x3a46e),'raster_teardown_release':(0x1f28ac,0x1f28e5)}
out={'xbe_sha256':SHA,'ranges':{}}
for k,(a,b) in RANGES.items():
    o=v2r(a); code=X[o:o+b-a]; ins=list(md.disasm(code,a))
    assert sum(i.size for i in ins)==b-a,k
    out['ranges'][k]=[{'va':hex(i.address),'bytes':i.bytes.hex(),'asm':(i.mnemonic+' '+i.op_str).strip()} for i in ins]
def calls(t):
    r=[]
    for nm,sva,vs,ra,rs in secs:
        d=X[ra:ra+rs]
        for op in (b'\xe8',b'\xe9'):
            i=d.find(op)
            while i!=-1:
                if i+5<=len(d) and sva+i+5+struct.unpack_from('<i',d,i+1)[0]==t: r.append((op.hex(),hex(sva+i)))
                i=d.find(op,i+1)
    return r
out['direct_references']={hex(t):calls(t) for t in (0x1a1620,0x1a1cd0,0x15ea80,0x183310,0x3a420,0x2bacd0)}
out['site_bytes']={hex(a):X[v2r(a):v2r(a)+s].hex() for a,s in ((0x1a163e,5),(0x1a1643,4),(0x1833fd,5),(0x1f28d5,5),(0x1a1d46,5))}
Path(__file__).with_name('evidence.json').write_text(json.dumps(out,indent=1))
print('ok',{k:len(v) for k,v in out['ranges'].items()})
print(json.dumps(out['direct_references'])); print(out['site_bytes'])
