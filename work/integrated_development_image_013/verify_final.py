"""Read persisted ISO013, separate JAM/RW parse and BC3 decoder. Never imports build.py."""
import pathlib,json,hashlib,struct,ast,sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1];B=R/'build/poc_integrated_1010_013'
J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
def ck(c,m):
 if not c:raise ValueError(m)
# Adopt frozen independent component decoder/check functions, excluding its top-level file writers.
p=R/'work/exit_door_native_001/verify_independent.py';tree=ast.parse(p.read_bytes());names={'check','decode','tree','native_inventory','members','verify_native'}
ns=dict(np=np,struct=struct,H=H,Image=Image,O=p.parent,R=R,D=p.parent/'candidate')
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(p),'exec'),ns)
r=J(ns['D']/'verification.json');ns['plans']=J(R/'work/exit_sign_proposal_001/per_mip_plan.json');ns['evidence']=J(R/'work/exit_sign_palette_feasibility_001/evidence.json')
font=r['font'];ck(H(pathlib.Path(font['path']).read_bytes())==font['sha256'],'font pin');im=Image.new('1',(32,16));ImageDraw.Draw(im).text((0,0),'\ucd9c\uad6c',font=ImageFont.truetype(font['path'],8),fill=1);ns['g']=np.array(im.crop(im.getbbox()))
manifest=J(B/'manifest.json');iso=B/manifest['artifact'];plan=J(B/'expected_writes.json');report=dict(status='PASS_PERSISTED_STATIC',runtime='NOT_RUN',human_artwork_approval=False,release_candidate=False,exits=[],fonts=[])
with iso.open('rb') as f:ck(hashlib.file_digest(f,'sha256').hexdigest()==manifest['sha256'],'complete ISO identity')
with iso.open('rb') as f,(R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as src:
 for row in r['assets']:
  arc=row['container'];name=row['name'];e=plan['expected_filesystem'][arc];f.seek(e['offset']);new=f.read(e['size']);src.seek(row['iso_offset']);old=src.read(row['container_size']);mm=ns['members'](new);ck(mm==ns['members'](old),'level membership');_,mo,sz=next(x for x in mm if x[0]==row['member']);t=old[mo:mo+sz];u=new[mo:mo+sz];ni=ns['native_inventory'](u);ck(ni==ns['native_inventory'](t),'native extents');s,z=ni[name];nn=u[s:z];ck(nn==(ns['D']/(name+'.native')).read_bytes(),'exact selected exit');ck(new==old[:mo+s]+nn+old[mo+z:],'all siblings/complement');metrics=ns['verify_native'](t[s:z],nn,name,row,False);report['exits'].append(dict(name=name,native_sha256=H(nn),mips=metrics,raw_clean_reference_outside_mask_identity_not_claimed=True,mip5_equivalent_encoding=True))
 e=plan['expected_filesystem']['global_en.group'];f.seek(e['offset']);globalbytes=f.read(e['size']);mm=ns['members'](globalbytes);members={n:globalbytes[o:o+l] for n,o,l in mm};txd=members['global_en.txd'];ni=ns['native_inventory'](txd)
 base=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
 with base.open('rb') as b:b.seek(e['offset']);g=b.read(e['size'])
 bm={n:g[o:o+l] for n,o,l in ns['members'](g)};oldtxd=bm['global_en.txd'];oldni=ns['native_inventory'](oldtxd)
 for family,count in [('simple',998),('ornate',612)]:
  n='fe_font_'+family;abc=members[n+'.abc'];oldabc=bm[n+'.abc'];ck(struct.unpack_from('<I',abc,24)[0]==count and len(abc)==28+24*count,'ABC shape')
  def rec(data):
   rs=[data[k:k+24] for k in range(28,len(data),24)];codes=[int.from_bytes(v[22:24],'little') for v in rs[1:]];ck(codes==sorted(set(codes)),'sorted lookup');return rs,{k:v for k,v in zip(codes,rs[1:])}
  oldrs,od=rec(oldabc);newrs,nd=rec(abc);ck(set(nd)-set(od)=={0xc99d} and newrs[0]==oldrs[0],'exact new glyph')
  for cp in range(65536):ck(cp==0xc99d or od.get(cp,oldrs[0])==nd.get(cp,newrs[0]),'lookup equivalence')
  a,z=ni[n];oa,oz=oldni[n];native=txd[a:z];oldnative=oldtxd[oa:oz];ck(native[:92]==oldnative[:92] and len(native)==len(oldnative)==1048668,'font native bounds')
  pixels=np.array(Image.frombytes('RGBA',(512,2048),native[92:],'bcn',(3,'DXT5')));op=np.array(Image.frombytes('RGBA',(512,2048),oldnative[92:],'bcn',(3,'DXT5')))
  import math
  for rr in oldrs:
   u,v,U,V=struct.unpack_from('<4f',rr);x=max(0,math.floor(u*512-.5));y=max(0,math.floor(v*2048-.5));xx=min(512,math.floor(U*512-.5)+2);yy=min(2048,math.floor(V*2048-.5)+2);ck(np.array_equal(pixels[y:yy,x:xx],op[y:yy,x:xx]),'all inherited filtered samples')
  report['fonts'].append(dict(name=n,records=count,lookup_keys=65536,inherited_samples_exact=len(oldrs),abc_sha256=H(abc),new_codepoint='U+C99D'))
report['iso_sha256']=manifest['sha256']
out=W/'persisted_native_font_verification.json'
with out.open('xb') as f:f.write((json.dumps(report,indent=2)+'\n').encode())
print('PASS persisted 14 exit mips and 131072 font lookups; all inherited samples exact')
