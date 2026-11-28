import json,copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
from formats import *
N=['hud_1st','hud_2nd','hud_3rd','hud_4th','hud_time_penalty','hud_double_penalty']
D=R/'work/rank_penalty_native_001/candidate_001'
P=js('work/rank_penalty_native_plan_001/source_and_noop.json');base=P['current_baseline']
t=(R/base['txd']).read_bytes();g=(R/base['jam']).read_bytes();nt=(D/'global_en.txd').read_bytes();ng=(D/'global_en.group').read_bytes()
ck(H(t)==base['txd_sha256'] and H(g)==base['jam_sha256'],'baseline pins')
ck(H(nt)=='ac2c015acfb4b143f1c0a42b06ebdaf041c5c6a742ad714838d43a9d727a9f75' and H(ng)=='52b2a684501ce06333e11a382b6c47677e4d2ec23ce3db046fd4e90114f6b280','candidate pins')
a,z=member(g);ns=natives(t);spec={e['name']:e for e in P['english']};selpath=R/'work/rank_penalty_font_001/development_selection_001.json';evpath=selpath.parent/'evidence.json'
ck(H(selpath.read_bytes())=='6ae63f77af88a847654c221bac3f324c017630e79d2f7713984800f392873001','selection pin');ck(H(evpath.read_bytes())=='afcb27d27889f214ccd03b944f661630e7c72656c90fe3da3ceecdc5edf2feec','art manifest pin')
sel=json.loads(selpath.read_text('utf8'));ev=json.loads(evpath.read_text('utf8'));plan=json.loads((D/'write_plan.json').read_text('utf8'));ws=plan['writes']
expected=['1\uc704','2\uc704','3\uc704','4\uc704','\ubc8c\uce59 +3\ucd08','\ubc8c\uce59 +6\ucd08']
ck([q['name'] for q in sel['selected_artworks']]==N and [q['literal'] for q in sel['selected_artworks']]==expected,'six exact literals')
font=ev['fonts']['bold_native'];fp=Path(font['path']);ck(H(fp.read_bytes())==font['sha256'],'font pin');ft=TTFont(fp);cm=ft.getBestCmap();ck(all(ord(c) in cm and cm[ord(c)]!='.notdef' for c in ''.join(expected)),'font cmap');ck(any('SIL Open Font License 1.1' in x.toUnicode() for x in ft['name'].names if x.nameID==13),'OFL')

def check(tx,jam,writes):
 ck(len(tx)==len(t) and len(jam)==len(g),'length');ck(natives(tx)==ns and member(jam)==(a,z),'geometry');buf=bytearray(t);used=set()
 for w in writes:
  name=w['writer'];ck(name in N,'writer');k=w['block'];ck(k in spec[name]['proposed_edit']['editable_native_block_indices'],'protected block');p=ns[name][0]+92+16*k;ck(w['txd_offset']==p and w['jam_offset']==a+p and w['size']==16,'coordinate');ck(p not in used,'overlap');used.add(p);old=bytes.fromhex(w['before_hex']);new=bytes.fromhex(w['after_hex']);ck(len(old)==len(new)==16 and t[p:p+16]==old and old!=new,'expected source');ck(H(old)==w['before_sha256'] and H(new)==w['after_sha256'],'write hash');buf[p:p+16]=new
 ck(tx==buf,'unaccounted difference');ck(jam==g[:a]+tx+g[z:],'JAM other bytes');return True
check(nt,ng,ws);inv=bytearray(nt)
for w in ws:inv[w['txd_offset']:w['txd_offset']+16]=bytes.fromhex(w['before_hex'])
ck(inv==t and g[:a]+inv+g[z:]==g,'inverse')
neg={}
def reject(label,fn):
 try:fn()
 except (ValueError,KeyError,TypeError,struct.error) as ex:neg[label]=str(ex)
 else:raise ValueError('NEGATIVE ACCEPTED '+label)
def flip(b,k):return b[:k]+bytes([b[k]^1])+b[k+1:]
for label,k in [('TXD header',20),('native header',ns[N[0]][0]+72),('protected payload',ns[N[0]][0]+92),('locked sibling',ns['fe_locked'][0]+92)]:reject(label,lambda k=k:check(flip(nt,k),ng,ws))
for label,k in [('JAM header',20),('JAM padding',len(ng)-1)]:reject(label,lambda k=k:check(nt,flip(ng,k),ws))
reject('append',lambda:check(nt+b'x',ng,ws));reject('truncate',lambda:check(nt[:-1],ng,ws));reject('overlap',lambda:check(nt,ng,ws+[ws[0]]));reject('missing write',lambda:check(nt,ng,ws[1:]));bad=copy.deepcopy(ws);bad[0]['before_hex']='ff'*16;reject('stale source',lambda:check(nt,ng,bad));bad=copy.deepcopy(ws);bad[0]['block']=0;reject('protected registration',lambda:check(nt,ng,bad))
# Fresh named ISO reads, no whole image rehash.
iso=R/'build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso';fs,_=filesystem(iso)
def asset(key):
 ent=fs[key]
 with iso.open('rb') as f:f.seek(ent['sector']*2048);return f.read(ent['size'])
ck(asset('global_en.group')==g,'actual ISO007 group');xbe=asset('default.xbe');orig=(R/'extracted/disc/default.xbe').read_bytes();slices=[]
def scan(v):
 if isinstance(v,dict):
  if 'file_offset' in v and 'raw_hex' in v:slices.append(v)
  for x in v.values():scan(x)
 elif isinstance(v,list):
  for x in v:scan(x)
scan(P['consumer']);uniq={ (x['file_offset'],x['raw_hex']) for x in slices}
for off,hx in uniq:
 raw=bytes.fromhex(hx);ck(xbe[off:off+len(raw)]==orig[off:off+len(raw)]==raw,'ISO consumer slice')
metrics={};sheet=Image.new('RGB',(950,6*112+32),(55,55,55));draw=ImageDraw.Draw(sheet);draw.text((5,5),'Source / artwork / independent BC3 (dark then light); native size',fill='white');rank=Image.new('RGB',(840,380),(55,55,55));rd=ImageDraw.Draw(rank)
for row,(name,choice) in enumerate(zip(N,sel['selected_artworks'])):
 s,e=ns[name];w,h=fmt(nt,s,e);raw=t[s+92:e];ck(H(t[s:e])==spec[name]['native_sha256'],'source native pin');old=np.frombuffer(decode_bc3(raw,w,h),np.uint8).reshape(h,w,4);arr=np.frombuffer(decode_bc3(nt[s+92:e],w,h),np.uint8).reshape(h,w,4);native=Image.fromarray(arr);artim=Image.open(R/choice['project_path']);ck(H((R/choice['project_path']).read_bytes())==choice['png_sha256'],'art pin');ck(artim.mode=='RGBA' and artim.size==(w,h),'straight RGBA mode and dimensions');art=np.array(artim);l,u,r,d=choice['envelope'];ck([l,u,r,d]==spec[name]['proposed_edit']['rectangle_half_open'],'envelope');out=np.ones((h,w),bool);out[u:d,l:r]=False
 def layercheck(x):
  ck(not x[:,:,3][out].any(),'pre-restoration alpha spill');ck(not x[:,:,:3][x[:,:,3]==0].any(),'noncanonical hidden RGB')
 layercheck(art);spill=art.copy();yy,xx=np.argwhere(out)[0];spill[yy,xx,3]=1;reject(name+' alpha spill',lambda:layercheck(spill));hidden=art.copy();yy,xx=np.argwhere(art[:,:,3]==0)[0];hidden[yy,xx,0]=1;reject(name+' hidden RGB',lambda:layercheck(hidden))
 ck(np.array_equal(old[out],arr[out]),'protected RGBA hidden RGB');ck(native.tobytes()==Image.frombytes('RGBA',(w,h),nt[s+92:e],'bcn',(3,'DXT5')).tobytes(),'Pillow cross decoder');ck(np.array_equal(arr,np.array(Image.open(D/(name+'_native.png')))),'producer final preview');clean=old.copy();clean[u:d,l:r]=0;ck(np.array_equal(clean,np.array(Image.open(D/(name+'_clean_reference.png')))),'clean reference')
 prepared=old.copy();prepared[u:d,l:r]=art[u:d,l:r];af=arr.astype(float);pf=prepared.astype(float);fg=art[:,:,3]>0;ae=abs(af[:,:,3]-pf[:,:,3]);comps={}
 for bg in [24,240]:
  comp=lambda x:(x[:,:,:3]*x[:,:,3,None]+bg*(255-x[:,:,3,None]))/255
  err=abs(comp(af)-comp(pf));comps[str(bg)]={'mean_all':float(err.mean()),'foreground_mean':float(err[fg].mean()),'foreground_max':float(err[fg].max())}
 metrics[name]={'payload_offset':s+92,'size':[w,h],'envelope':[l,u,r,d],'protected_pixels':int(out.sum()),'foreground_pixels':int(fg.sum()),'alpha_max':float(ae.max()),'alpha_foreground_mean':float(ae[fg].mean()),'lost_foreground':int(((art[:,:,3]>0)&(arr[:,:,3]==0)).sum()),'new_alpha':int(((prepared[:,:,3]==0)&(arr[:,:,3]>0)).sum()),'decoded_sha256':H(arr.tobytes()),'composites':comps}
 native.save(O/(name+'_decoded.png'));draw.text((5,32+row*112),name,fill='white')
 for bi,bg in enumerate([24,240]):
  for ci,px in enumerate([old,art,arr]):
   pic=Image.alpha_composite(Image.new('RGBA',(w,h),(bg,bg,bg,255)),Image.fromarray(px)).convert('RGB');sheet.paste(pic,(170+bi*390+ci*130,32+row*112))
 if row<4:
  for fi,(label,filt) in enumerate([('nearest',Image.Resampling.NEAREST),('bilinear',Image.Resampling.BILINEAR)]):
   for si,sz in enumerate([38,40,48]):
    x=10+row*205+si*65;y=24+fi*180;rd.text((x,y-15),label[:1]+str(sz),fill='white')
    for ai,im in enumerate([artim,native]):
     for bi,bg in enumerate([24,240]):
      pic=im.resize((sz,sz),filt);pic=Image.alpha_composite(Image.new('RGBA',(sz,sz),(bg,bg,bg,255)),pic);rank.paste(pic,(x,y+ai*65+bi*0)) if bi==0 else None
sheet.save(O/'independent_comparisons.png');rank.save(O/'independent_rank_38_40_48.png');rank.resize((1680,760),Image.Resampling.NEAREST).save(O/'independent_rank_zoom2.png')
result={'status':'PASS_STATIC_ARTIFACT','candidate_txd':H(nt),'candidate_group':H(ng),'members':u if False else struct.unpack_from('<I',g,544)[0],'textures':len(ns),'registered_writes':len(ws),'changed_bytes':sum(x!=y for x,y in zip(t,nt)),'complete_diff_and_inverse':True,'ISO007_named_group_exact':True,'consumer_unique_slices':len(uniq),'font_sha256':H(fp.read_bytes()),'font_cmap':{c:cm[ord(c)] for c in sorted(set(''.join(expected)))},'negative_controls':neg,'metrics':metrics,'runtime':'NOT_RUN','human_approval':False}
(O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k not in ['metrics','font_cmap']},indent=2))
