"""Read-only pinned category-lock join tests."""
from pathlib import Path
import hashlib,struct
root=Path(__file__).resolve().parents[3]
b=(root/'extracted/disc/default.xbe').read_bytes()
assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
def raw(v,n):
 s=next(s for s in ss if s[1]<=v and v+n<=s[1]+s[4]);o=s[3]+v-s[1];return b[o:o+n]
def cs(v):
 out=b''
 while raw(v,1)!=b'\0':out+=raw(v,1);v+=1
 return out.decode()
assert cs(0x2f6288)=='LOCK_GAME_BIO'
assert cs(0x2f6274)=='LOCK_GAME_PAYOFF'
anchors={0xff655:'8d8d90000000',0xff65b:'6888622f00',0xff66c:'894804',0xff6e6:'8d8d91000000',0xff6ec:'6874622f00',0xff6fd:'894804',0x16034d:'83fd08',0x160351:'889890000000',0x1601b8:'c6809100000000',0x160159:'83fd05',0x16015c:'0f85c7000000'}
for va,h in anchors.items():assert raw(va,len(bytes.fromhex(h))).hex()==h,hex(va)
print('PASS: category BIO status+0x90 and PAYOFF status+0x91 joins and grant-clear anchors; original XBE unchanged.')
