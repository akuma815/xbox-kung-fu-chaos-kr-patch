import sys,json,struct,hashlib
from pathlib import Path
from PIL import Image
from independent_core import *
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
N=['hud_lights','hud_camera','hud_action','hud_cut','hud_that_a_wrap']
def js(p):return json.loads((R/p).read_text('utf8'))
def natives(b):
 roots=list(chunks(b,0,len(b)));ck(len(roots)==1 and roots[0][0]==22,'TXD root')
 cs=list(chunks(b,*roots[0][1:]));ck(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'TXD header')
 count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for t,a,z in cs[1:]:
  if t!=21:continue
  ns=list(chunks(b,a,z));ck(ns[0][0]==1,'native struct');s,e=ns[0][1:];ck(e-s>=92,'native length')
  name=b[s+8:s+40].split(bytes([0]))[0].decode('ascii');ck(name not in out,'duplicate native');out[name]=(s,e)
 ck(len(out)==count,'native count');return out
def fmt(b,s,e):
 f=struct.unpack_from('<IHHHHBBBBI',b,s+72);rw,a,u,w,h,d,m,t,x,n=f
 ck((rw,a,u,d,m,t,x,n,e-s)==(1280,1,0,32,1,4,15,w*h,92+w*h),'BC3 format');return w,h


