import sys,json,hashlib,struct,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,__version__ as pillow_version
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];P=R/'work/exit_sign_proposal_001';F=R/'work/exit_sign_palette_feasibility_001'
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads(p.read_bytes())
def req(b,m):
 if not b:raise ValueError(m)
def put(p,b):
 with p.open('xb') as f:f.write(b)
 req(p.read_bytes()==b,'readback')
def js(p,v):put(p,(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def png(p,a):
 with p.open('xb') as f:Image.fromarray(a).save(f,format='PNG')
def dec(b,w,h):return np.array(Image.frombytes('RGBA',(w,h),bytes(b),'bcn',(3,'DXT5')))
def chunks(b,a,z):
 out=[]
 while a<z:
  req(a+12<=z,'chunk header');t,n,v=struct.unpack_from('<III',b,a);req(a+12+n<=z,'chunk bounds');out.append((t,a+12,a+12+n,v));a+=12+n
 req(a==z,'chunk end');return out
def natives(b):
 root=chunks(b,0,len(b));req(len(root)==1 and root[0][0]==22,'TXD');cc=chunks(b,*root[0][1:3]);req(cc[0][0]==1,'dict struct');num=struct.unpack_from('<H',b,cc[0][1])[0];ns={}
 for typ,a,z,v in cc[1:]:
  if typ!=21:continue
  sub=chunks(b,a,z);req(sub[0][0]==1,'native struct');a,z=sub[0][1:3];name=b[a+8:a+40].split(b'\0')[0].decode();req(name not in ns,'duplicate');ns[name]=(a,z)
 req(len(ns)==num,'native count');return ns
def jam(b):
 req(b[:4]==b'JAM1','JAM');st,sz=struct.unpack_from('<II',b,4);req(st+sz==len(b) and st%2048==0,'JAM bounds');count=struct.unpack_from('<I',b,544)[0];out=[]
 req(556+count*28<=st,'table bounds')
 for i in range(count):
  o=556+28*i;v=struct.unpack_from('<7I',b,o);ns=o+v[1];req(o+28<=ns<st,'name bounds');name=b[ns:b.index(0,ns,st)].decode();a=v[2]*2048;z=a+v[3];req(st<=a<=z<=len(b),'member bounds');out.append(dict(name=name,offset=a,size=v[3],record_offset=o,raw_fields=list(v)))
 end=st
 for m in sorted(out,key=lambda x:x['offset']):req(m['offset']>=end,'member overlap');end=m['offset']+m['size']
 return out
def apply(src,plan,allowed):
 req(H(src)==plan['source_sha256'],'plan source');out=bytearray(src);seen=set()
 for w in plan['writes']:
  o=w['offset'];before=bytes.fromhex(w['before']);after=bytes.fromhex(w['after']);region=set(range(o,o+len(before)))
  req(len(before)==len(after)==16 and o in allowed,'write scope');req(not region&seen,'writer overlap');seen|=region;req(src[o:o+16]==before,'preimage');req(before[:8]==after[:8],'alpha write');out[o:o+16]=after
 return bytes(out)
def main():
 dest=O/(sys.argv[1] if len(sys.argv)>1 else 'candidate');req(dest.parent==O and not dest.exists(),'new scoped destination');dest.mkdir()
 pins={'workspace/graphics/translated/exit_sign_development_selection_001.json':'e5b9513ebc564aeeb88932ecd2b036118363f104f6a579564ef6643454c2b8b0','work/remaining_scene_text_scope_001/assets.json':'8ba606fb380918405136e759883f8beb5d482448e6c6ba10a2d15ccc8b174ddb'}
 selection=J(R/next(iter(pins)));pins.update(selection['pins'])
 for p,h in pins.items():req(H((R/p).read_bytes())==h,'pin '+p)
 font=J(P/'font_pin.json');req(H(Path(font['path']).read_bytes())==font['sha256'],'font');req(font['font_size_px']==8 and font['ink_size']==[15,7],'fixed font')
 code=(F/'fit_palette.py').read_text(encoding='utf8');ns={'__file__':str(F/'fit_palette.py')};exec(compile(code.split('rows=[x for x')[0],str(F/'fit_palette.py'),'exec'),ns);fit=ns['fit']
 rows=[x for x in J(R/'work/remaining_scene_text_scope_001/assets.json') if x['identity']['name'] in ('sci_exit','scics_exit')];frozen={(x['asset'],x['level']):x for x in J(P/'per_mip_plan.json')};evidence={(x['asset'],x['mip']):x for x in J(F/'evidence.json') if x['variant']=='exact'}
 source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';current=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso';isos={}
 for label,path,want in [('source',source,'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'),('current012',current,'dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4')]:
  with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  req(h==want,'whole ISO identity');isos[label]=dict(path=str(path.relative_to(R)),sha256=h,size=path.stat().st_size);print('verified',label,flush=True)
 report={'isos':isos,'pins':pins,'font':font,'method':'Frozen fit_palette.py coupled target-color endpoint construction, exact mask only; top4 channel fits; penalty1e8; outputs pinned to evidence.json','runtime':'NOT_RUN','human_approved':False,'selected_for_product_build':False,'distribution_eligible':False,'python':sys.version,'numpy':np.__version__,'pillow':pillow_version,'assets':[],'negative_controls':[]}
 survey=J(R/'work/analysis/text_population_survey_001.json')
 with source.open('rb') as fi,current.open('rb') as fc:
  for row in rows:
   name=row['identity']['name'];sa=row['source_asset'];co=next(x for x in survey['containers'] if x['container']==sa['container']);off=co['iso_offset'];size=co['size']
   # Confirm current012 component equality BEFORE adopting source coordinates.
   fi.seek(off);src=fi.read(size);fc.seek(off);cur=fc.read(size);req(src==cur,'current012 complete container drift');fi.seek(co['directory_entry_offset']);de=fi.read(64);fc.seek(co['directory_entry_offset']);req(fc.read(64)==de,'directory identity')
   members=jam(src);member=next(x for x in members if x['name']==sa['member']);mo=member['offset'];t=src[mo:mo+member['size']];req(mo==sa['member_offset'] and off+mo==sa['iso_offset'] and H(t)==sa['sha256'],'TXD binding');nt=natives(t);a,z=nt[name];raw=t[a:z];req(a==row['identity']['struct_offset'] and len(raw)==11060 and H(raw)==row['identity']['struct_sha256'],'native identity');req(struct.unpack_from('<IHHHHBBBBI',raw,72)==(34048,1,0,64,128,32,7,4,15,8192),'native fields')
   print('container unchanged',name,len(src),'members',len(members),flush=True)
   plan={'source_sha256':H(src),'container':sa['container'],'iso_offset':off,'writer':name,'writes':[]};allowed=set();outnative=bytearray(raw);mipstats=[]
   for m in row['mips_fresh']:
    lev=m['level'];w=m['width'];h=m['height'];pos=m['relative_native_offset'];size=m['size'];prefix=f'{name}_mip{lev}';fr=frozen[(name,lev)];ev=evidence[(name,lev)]
    req(struct.unpack_from('<I',raw,pos-4)[0]==size,'mip length');b=raw[pos:pos+size];req(H(b)==m['encoded_sha256'],'mip hash')
    for kind in ('original','proposed','edit_mask','clean_reference_PROPOSED'):
     item=fr['outputs'][kind];f=P/item['file'];req(H(f.read_bytes())==item['sha256'],'frozen art');put(dest/f.name,f.read_bytes())
    old=np.array(Image.open(P/f'{prefix}_original.png').convert('RGBA'));target=np.array(Image.open(P/f'{prefix}_proposed.png').convert('RGBA'));mask=np.array(Image.open(P/f'{prefix}_edit_mask.png'))>0;req(np.array_equal(dec(b,w,h),old),'source decode');ink=np.zeros((h,w),bool)
    if lev==0:ink=np.all(target[:,:,:3]==[123,133,130],2)&mask;req(int(ink.sum())==43,'complete fixed glyph')
    output=bytearray(b);blocks=[]
    for by in range((h+3)//4):
     for bx in range((w+3)//4):
      ys=slice(by*4,min(h,by*4+4));xs=slice(bx*4,min(w,bx*4+4))
      if not mask[ys,xs].any():continue
      bp=(by*((w+3)//4)+bx)*16;block=b[bp:bp+16];bs=dec(block,4,4).reshape(16,4);bt=bs.copy();bm=np.zeros((4,4),bool);bi=bm.copy();hh=old[ys,xs].shape[0];ww=old[ys,xs].shape[1];bt.reshape(4,4,4)[:hh,:ww]=target[ys,xs];bm[:hh,:ww]=mask[ys,xs];bi[:hh,:ww]=ink[ys,xs]
      result,bev=fit(block,bs,bt.astype(int),bm.flatten(),bi.flatten(),False);output[bp:bp+16]=result;blocks.append([bx,by]);o=mo+a+pos+bp;allowed.add(o)
      if result!=block:plan['writes'].append(dict(offset=o,txd_offset=a+pos+bp,native_offset=pos+bp,mip=lev,xy=[bx,by],before=block.hex(),after=result.hex()))
    req(H(output)==ev['simulation_encoded_sha256_NOT_SAVED'],'frozen encoded result deviation');req(blocks==fr['touched_blocks_xy'],'mask scope deviation');decoded=dec(output,w,h);req(np.array_equal(decoded[~mask],old[~mask]),'outside mask');req(np.array_equal(decoded[:,:,3],old[:,:,3]),'RGBA alpha');req(all(output[k:k+8]==b[k:k+8] for k in range(0,size,16)),'alpha bytes');outnative[pos:pos+size]=output;png(dest/f'{prefix}_decoded.png',decoded)
    expected=np.array(Image.open(F/ev['png']));req(np.array_equal(expected,decoded),'frozen decoded result')
    if lev==0:
     rect=np.zeros((h,w),bool);rect[29:36,24:39]=True;req(np.array_equal((decoded[:,:,:3].mean(2)>=80)&rect,ink),'glyph topology')
    mipstats.append(dict(level=lev,width=w,height=h,size=size,relative_native_offset=pos,encoded_sha256=H(output),rgba_sha256=H(decoded.tobytes()),outside_mask_exact=True,alpha_exact=True,mask_sha256=fr['outputs']['edit_mask']['sha256'],clean_reference_sha256=fr['outputs']['clean_reference_PROPOSED']['sha256'],maximum_RGB_error=int(np.abs(decoded[:,:,:3].astype(int)-target[:,:,:3]).max())))
   result=apply(src,plan,allowed);tnew=result[mo:mo+len(t)];req(tnew[a:z]==outnative,'native reconstruction');req(jam(result)==members and natives(tnew)==nt,'inventories');req(result==src[:mo+a]+outnative+src[mo+z:],'all other bytes exact')
   for n,(aa,zz) in nt.items():
    if n!=name:req(tnew[aa:zz]==t[aa:zz],'other native unchanged')
   inverse=copy.deepcopy(plan);inverse['source_sha256']=H(result)
   for v in inverse['writes']:v['before'],v['after']=v['after'],v['before']
   restored=apply(result,inverse,allowed);noop=apply(src,dict(source_sha256=H(src),writes=[]),allowed);req(restored==noop==src,'inverse/noop')
   # Negative controls use actual application validator, in memory only.
   tests=[]
   bad=copy.deepcopy(plan);bad['source_sha256']='0'*64;tests.append(('wrong_source',bad,src))
   bad=copy.deepcopy(plan);bad['writes'].append(bad['writes'][0]);tests.append(('overlap',bad,src))
   bad=copy.deepcopy(plan);bad['writes'][0]['offset']=0;tests.append(('protected_header',bad,src))
   bad=copy.deepcopy(plan);bad['writes'][0]['before']='00'*16;tests.append(('wrong_preimage',bad,src))
   bad=copy.deepcopy(plan);bb=bytearray.fromhex(bad['writes'][0]['after']);bb[0]^=1;bad['writes'][0]['after']=bb.hex();tests.append(('alpha_mutation',bad,src))
   for label,bad,base in tests:
    try:apply(base,bad,allowed)
    except ValueError as e:report['negative_controls'].append(dict(asset=name,test=label,rejected=str(e)))
    else:raise ValueError('negative accepted '+label)
   for file,data in [(name+'.native',bytes(outnative)),(sa['member'],tnew),(sa['container'],result),('noop_'+sa['member'],t),('noop_'+sa['container'],noop),('inverse_'+sa['member'],restored[mo:mo+len(t)]),('inverse_'+sa['container'],restored)]:put(dest/file,data)
   js(dest/(name+'_write_plan.json'),plan);js(dest/(name+'_inverse_plan.json'),inverse)
   report['assets'].append(dict(name=name,container=sa['container'],member=sa['member'],iso_offset=off,container_size=len(src),source_sha256=H(src),output_sha256=H(result),source_txd_sha256=H(t),txd_sha256=H(tnew),source_native_sha256=H(raw),native_sha256=H(outnative),native_offset=a,native_size=z-a,member_offset=mo,member_size=len(t),member_count=len(members),native_count=len(nt),current012_full_container_equal=True,directory_entry_equal=True,write_blocks=len(plan['writes']),changed_bytes=sum(x!=y for x,y in zip(src,result)),mips=mipstats,no_op_full_inverse_exact=True))
   sheet=Image.new('RGB',(780,780),(28,28,28));d=ImageDraw.Draw(sheet)
   for col,(label,suffix) in enumerate([('SOURCE','original'),('FROZEN TARGET','proposed'),('PERSISTED CANDIDATE','decoded')]):
    x=col*260;im=Image.open(dest/f'{name}_mip0_{suffix}.png');d.text((x+5,5),label,fill='white');sheet.paste(im,(x+5,25));sheet.paste(im.crop((12,24,52,44)).resize((240,120),Image.Resampling.NEAREST),(x+5,160))
    for lev in range(1,7):
     im=Image.open(dest/f'{name}_mip{lev}_{suffix}.png');d.text((x+5,300+(lev-1)*75),f'mip{lev} {im.size}',fill='white');scale=min(8,max(1,54//im.height));sheet.paste(im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST),(x+105,300+(lev-1)*75))
   with (dest/(name+'_all_mips.png')).open('xb') as f:sheet.save(f,format='PNG')
 js(dest/'verification.json',report);js(dest/'output_hashes.json',{p.name:H(p.read_bytes()) for p in sorted(dest.iterdir())});print('PASS',dest,flush=True)
if __name__=='__main__':main()
