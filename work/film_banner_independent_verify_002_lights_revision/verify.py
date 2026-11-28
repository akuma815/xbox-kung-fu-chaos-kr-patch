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

def main():
 plan=js('work/film_banner_native_plan_001/source_and_noop.json');base=plan['current_baseline']
 g=(R/base['jam']).read_bytes();b=(R/base['txd']).read_bytes();ck(H(g)==base['jam_sha256'] and H(b)==base['txd_sha256'],'source pins')
 a,z=member(g);ck(g[a:z]==b,'named member');ns=natives(b);rows=[]
 for row in plan['english']:
  name=row['name'];s,e=ns[name];w,h=fmt(b,s,e);raw=b[s+92:e];rgba=decode_bc3(raw,w,h)
  ck(H(b[s:e])==row['native_sha256'],'original native identity');ck(H(rgba)==row['rgba_sha256_reference_decoder'],'reference pixels')
  box=Image.frombytes('RGBA',(w,h),rgba).getchannel('A').getbbox();env=[box[0]//4*4,box[1]//4*4,(box[2]+3)//4*4,(box[3]+3)//4*4]
  edit=[i for i in range(len(raw)//16) if env[0]<=i%(w//4)*4<env[2] and env[1]<=i//(w//4)*4<env[3]]
  ck(env==row['proposed_edit']['rectangle_half_open'] and edit==row['proposed_edit']['editable_native_block_indices'],'mask boundary')
  nb=b[:s]+b[s:s+92]+b''.join(raw[i:i+16] for i in range(0,len(raw),16))+b[e:]
  ck(nb==b and g[:a]+nb+g[z:]==g,'native TXD JAM noop')
  rows.append(dict(name=name,width=w,height=h,envelope=env,editable_blocks=len(edit),protected_blocks=w*h//16-len(edit),native_sha256=H(b[s:e]),payload_offset=s+92,no_op=True))
 # Bind saved original executable evidence to the actual ISO007 executable, using its actual filesystem.
 iso=R/'build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso';fs,_=filesystem(iso)
 def readasset(key):
  ent=fs[key]
  with iso.open('rb') as f:f.seek(ent['sector']*2048);return f.read(ent['size'])
 ck(readasset('global_en.group')==g,'ISO007 actual group binding');xbe=readasset('default.xbe');orig=(R/'extracted/disc/default.xbe').read_bytes();ck(H(orig)==plan['consumer']['source_xbe_sha256'],'original executable pin')
 slices=list(plan['consumer']['verified_source_slices'].values())+js('work/film_banner_native_plan_001/additional_consumer_evidence.json')+[r['evidence'] for r in plan['consumer']['banner_table']]
 for ev in slices:
  p=ev['file_offset'];n=ev.get('size',16);expect=bytes.fromhex(ev['raw_hex']);ck(len(expect)==n and orig[p:p+n]==expect and xbe[p:p+n]==expect,'consumer original/ISO007 slice')
 result={'status':'PASS_BASELINE_STATIC','baseline':base,'textures':rows,'current_named_texture_count':len(ns),'ISO007_group_binding':True,'consumer_slices_original_and_ISO007_equal':len(slices),'ISO007_xbe_sha256':H(xbe),'limits':['No whole ISO rehash in this check; prior exact ISO007 report remains separate.','No runtime locale residency, GPU blending/tint, readability or state-route verification.','No artwork selection or modified candidate verified yet.']}
 with (O/'baseline.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
 print(json.dumps(result,ensure_ascii=True,indent=2))
if __name__=='__main__':main()
