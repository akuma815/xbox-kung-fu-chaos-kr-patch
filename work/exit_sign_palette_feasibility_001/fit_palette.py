import json,hashlib,struct,itertools,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
W=Path(__file__).parent; R=W.parents[1]; P=R/'work/exit_sign_proposal_001'; S=R/'work/remaining_scene_text_scope_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def dump(n,v): (W/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def dec(b,w=4,h=4):return np.array(Image.frombytes('RGBA',(w,h),bytes(b),'bcn',(3,'DXT5')))
def palette(a,b):
 block=bytes(8)+struct.pack('<HHI',a,b,0xe4)
 return dec(block)[0,:,:3].astype(int)
def q(c):return (int(c[0])*31//255<<11)|(int(c[1])*63//255<<5)|(int(c[2])*31//255)
# All channel endpoint pairs only (1024/4096); not a cross product of all RGB565 endpoints.
CP=[]
for bits in (5,6,5):
 v=np.arange(1<<bits); e=(v<<(8-bits))|(v>>(2*bits-8)); aa=np.repeat(v,len(v));bb=np.tile(v,len(v)); x=e[aa];y=e[bb]
 CP.append((aa,bb,np.stack([x,y,(2*x+y)//3,(x+2*y)//3],axis=1)))
def fit(block,src,tgt,mask,ink,expanded=False):
 colors=np.unique(src[~mask,:3],axis=0); pairs=set(); counts=[]
 a,b=struct.unpack_from('<HH',block,8); pairs.add((a,b))
 pool={q(c) for c in tgt[:,:3]};pool|={a,b,q(np.min(tgt[:,:3],axis=0)),q(np.max(tgt[:,:3],axis=0))};pairs.update(itertools.product(pool,pool))
 if expanded:
  pool={q(c) for c in tgt[:,:3]};pool|={a,b,q(np.min(tgt[:,:3],axis=0)),q(np.max(tgt[:,:3],axis=0))}
  pairs.update(itertools.product(pool,pool)); search='all pairs from target quantized colors and source endpoints'
 else:
  for slots in itertools.permutations(range(4),len(colors)):
   choices=[]; sizes=[]
   for ch,(aa,bb,pal) in enumerate(CP):
    good=np.ones(len(aa),bool)
    for c,sl in zip(colors,slots):good &= pal[:,sl]==c[ch]
    ids=np.flatnonzero(good);sizes.append(len(ids))
    if not len(ids):break
    err=((pal[ids,:,None]-tgt[None,:,ch])**2).min(axis=1).sum(axis=1)
    ids=ids[np.argsort(err,kind='stable')[:4]];choices.append([(int(aa[i]),int(bb[i])) for i in ids])
   if len(choices)==3:
    counts.append({'slots':slots,'channel_pair_counts':sizes})
    for rr,gg,bb in itertools.product(*choices):pairs.add(((rr[0]<<11)|(gg[0]<<5)|bb[0],(rr[1]<<11)|(gg[1]<<5)|bb[1]))
  search='exact protected-color slot assignments; top 4 target-ranked endpoint pairs per channel per assignment plus target-color endpoint pairs; every pair checked against protected RGB'
 best=None
 for a,b in sorted(pairs):
  pal=palette(a,b); errors=((tgt[:,:3,None].transpose(0,2,1)-pal[None,:,:])**2).sum(axis=2); ids=errors.argmin(axis=1)
  for j in np.flatnonzero(~mask):
   exact=np.flatnonzero(np.all(pal==src[j,:3],axis=1))
   if not len(exact):break
   ids[j]=exact[0]
  else:
   out=pal[ids]; stroke_bad=int(np.sum(out[ink].mean(axis=1)<100)); score=float(errors[np.arange(16),ids].sum())+stroke_bad*1e8
   if best is None or score<best[0]:best=(score,a,b,ids,stroke_bad)
 assert best is not None
 _,a,b,ids,bad=best; result=block[:8]+struct.pack('<HHI',a,b,sum(int(ix)<<(2*j) for j,ix in enumerate(ids)))
 return result,{'protected_colors':colors.tolist(),'valid_assignment_channel_counts':counts,'candidates_evaluated':len(pairs),'method':search,'missing_bright_ink_pixels':bad,'selected_endpoints':[a,b]}
rows=[x for x in json.loads((S/'assets.json').read_text(encoding='utf8')) if x['identity']['name'] in ('sci_exit','scics_exit')]
baseinfo=json.loads((S/'baseline.json').read_text(encoding='utf8')); pin=json.loads((P/'font_pin.json').read_text(encoding='utf8')); assert H((P/'REPORT.md').read_bytes())=='28cd1f7f2821eed42ab275129ddf6f660211156cd080a6f1b96c49b7b589e66e'
assert H(Path(pin['path']).read_bytes())==pin['sha256']
frozen={(x['asset'],x['level']):x for x in json.loads((P/'per_mip_plan.json').read_text(encoding='utf8'))}
# Declare expanded mask BEFORE any simulation. Only m0 touched blocks intersect envelope; all other mips retain previous exact masks.
declaration={'proposal':'single block-expanded comparison, human adoption false','envelope_mip0_half_open':[16,27,50,40],'mip0_new_edit_scope':'union of old touched 4x4 blocks clipped to envelope; no block outside envelope may change','lower_mips':'old masks unchanged; no newly editable lower-mip pixels','target':'same frozen complete Galmuri7 8px proposal; newly editable pixels target their original source color','frame':'position and geometry target unchanged; color/texture inside mask may change, separately counted','alpha':'exact original bytes and decoded values'}
dump('expanded_scope_DECLARED.json',declaration)
records=[]
with (R/baseinfo['original']['path']).open('rb') as fi:
 for row in rows:
  name=row['identity']['name'];fi.seek(row['native_008']['iso_offset']);native=fi.read(row['identity']['struct_size']);assert H(native)==row['identity']['struct_sha256']
  for m in row['mips_fresh']:
   lev=m['level'];w=m['width'];h=m['height'];prefix=f'{name}_mip{lev}';src=np.array(Image.open(P/f'{prefix}_original.png').convert('RGBA'));tgt=np.array(Image.open(P/f'{prefix}_proposed.png').convert('RGBA'));old=np.array(Image.open(P/f'{prefix}_edit_mask.png'))>0
   for kind in ('original','proposed','edit_mask'):
    entry=frozen[(name,lev)]['outputs'][kind];assert H((P/entry['file']).read_bytes())==entry['sha256']
   raw=native[m['relative_native_offset']:m['relative_native_offset']+m['size']];assert H(raw)==m['encoded_sha256'];assert np.array_equal(dec(raw,w,h),src)
   ink=np.zeros((h,w),bool)
   if lev==0:ink=np.all(tgt[:,:,:3]==[123,133,130],axis=2)&old
   for variant in ('exact','expanded'):
    editable=old.copy()
    if variant=='expanded' and lev==0:
     for by in range((h+3)//4):
      for bx in range((w+3)//4):
       if old[by*4:by*4+4,bx*4:bx*4+4].any():
        for yy in range(by*4,min(h,by*4+4)):
         for xx in range(bx*4,min(w,bx*4+4)):
          if 16<=xx<50 and 27<=yy<40:editable[yy,xx]=True
    Image.fromarray(editable.astype('uint8')*255).save(W/f'{prefix}_{variant}_declared_mask.png')
    out=bytearray(raw);blocks=[]
    for by in range((h+3)//4):
     for bx in range((w+3)//4):
      ys=slice(by*4,min(h,by*4+4));xs=slice(bx*4,min(w,bx*4+4))
      if not old[ys,xs].any():continue
      pos=(by*((w+3)//4)+bx)*16;block=raw[pos:pos+16];bs=dec(block).reshape(16,4);bt=bs.copy();bm=np.zeros((4,4),bool);bi=bm.copy();hh=src[ys,xs].shape[0];ww=src[ys,xs].shape[1]
      bt.reshape(4,4,4)[:hh,:ww]=tgt[ys,xs];bm[:hh,:ww]=editable[ys,xs];bi[:hh,:ww]=ink[ys,xs]
      result,ev=fit(block,bs,bt.astype(int),bm.flatten(),bi.flatten(),variant=='expanded' and lev==0 and bm.all());out[pos:pos+16]=result;ev.update({'xy':[bx,by]});blocks.append(ev)
    sim=dec(out,w,h);assert np.array_equal(sim[~editable],src[~editable]);assert np.array_equal(sim[:,:,3],src[:,:,3]);assert all(raw[i:i+8]==out[i:i+8] for i in range(0,len(raw),16))
    touched={tuple(b['xy']) for b in blocks};assert all(raw[i:i+16]==out[i:i+16] for i in range(0,len(raw),16) if ((i//16)%((w+3)//4),(i//16)//((w+3)//4)) not in touched)
    fn=f'{prefix}_{variant}_decoded_SIMULATION.png';Image.fromarray(sim).save(W/fn);new=editable&~old;changes=np.any(sim!=src,axis=2)
    pixels=[{'xy':[int(x),int(y)],'source':src[y,x].tolist(),'decoded':sim[y,x].tolist(),'changed':bool(changes[y,x])} for y,x in np.argwhere(new)]
    rec={'asset':name,'mip':lev,'dimensions':[w,h],'variant':variant,'source_encoded_sha256':H(raw),'simulation_encoded_sha256_NOT_SAVED':H(out),'png':fn,'png_sha256':H((W/fn).read_bytes()),'outside_mask_exact':True,'alpha_bytes_and_rgba_exact':True,'untouched_blocks_exact':True,'new_editable_pixels':int(new.sum()),'new_changed_pixels':int((changes&new).sum()),'all_new_pixels_comparison':pixels,'max_target_rgb_error':int(np.abs(sim[:,:,:3].astype(int)-tgt[:,:,:3]).max()),'ink_pixels':int(ink.sum()),'ink_below_mean100':int((sim[ink,:3].mean(axis=1)<100).sum()) if ink.any() else None,'blocks':blocks};records.append(rec)
    print(name,lev,variant,'missing ink',rec['ink_below_mean100'],'new changed',rec['new_changed_pixels'],flush=True)
dump('evidence.json',records);dump('identity.json',{'font':pin,'prior_report_sha256':H((P/'REPORT.md').read_bytes()),'source_assets_sha256':H((S/'assets.json').read_bytes()),'native_output_written':False,'human_adoption':False,'runtime':'NOT_RUN','source_identity_inherited':json.loads((P/'source_identity.json').read_text(encoding='utf8'))})
for name in ('sci_exit','scics_exit'):
 sheet=Image.new('RGB',(1040,780),(28,28,28));d=ImageDraw.Draw(sheet)
 images=[('SOURCE',Image.open(P/f'{name}_mip0_original.png')),('FROZEN PROPOSAL',Image.open(P/f'{name}_mip0_proposed.png')),('EXACT MASK FIT',Image.open(W/f'{name}_mip0_exact_decoded_SIMULATION.png')),('EXPANDED MASK FIT',Image.open(W/f'{name}_mip0_expanded_decoded_SIMULATION.png'))]
 for col,(label,im) in enumerate(images):
  x=col*260;d.text((x+5,5),label,fill='white');sheet.paste(im,(x+5,25));sheet.paste(im.crop((12,24,52,44)).resize((240,120),Image.Resampling.NEAREST),(x+5,160))
  for lev in range(1,7):
   suffix='original' if col==0 else 'proposed' if col==1 else ('exact' if col==2 else 'expanded')+'_decoded_SIMULATION';folder=P if col<2 else W
   mi=Image.open(folder/f'{name}_mip{lev}_{suffix}.png');d.text((x+5,300+(lev-1)*75),f'mip {lev} {mi.size}',fill='white');scale=min(8,max(1,54//mi.height));sheet.paste(mi.resize((mi.width*scale,mi.height*scale),Image.Resampling.NEAREST),(x+105,300+(lev-1)*75))
 sheet.save(W/f'{name}_native_enlarged_comparison.png')



