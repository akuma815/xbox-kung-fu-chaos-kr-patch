"""Independent frozen-artifact review. No producer imports, no game access, writes here only."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json, hashlib, struct, math, io, copy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; C=R/'work/action_hud_native_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text('utf8'))
def must(ok,label):
 if not ok:raise AssertionError(label)
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def chunks(b,start,end):
 result=[];pos=start
 while pos<end:
  must(pos+12<=end,'chunk short');typ,sz,ver=struct.unpack_from('<III',b,pos);stop=pos+12+sz;must(stop<=end,'chunk overflow');result.append((typ,pos,pos+12,stop));pos=stop
 must(pos==end,'chunk tail');return result
def txd(b):
 roots=chunks(b,0,len(b));must(len(roots)==1 and roots[0][0]==22,'dictionary root');cs=chunks(b,roots[0][2],roots[0][3]);must(cs[0][0]==1,'dictionary struct');count=struct.unpack_from('<H',b,cs[0][2])[0];out={}
 for typ,head,a,z in cs[1:]:
  if typ!=21:continue
  child=chunks(b,a,z);must(child[0][0]==1,'native struct');_,_,s,e=child[0];must(e-s>=92,'header size');name=b[s+8:s+40].split(b'\0')[0].decode('ascii');must(name not in out,'duplicate native');w,h=struct.unpack_from('<HH',b,s+80);out[name]={'s':s,'e':e,'w':w,'h':h,'fmt':b[s+87],'native':b[s:e],'payload':b[s+92:e]}
 must(len(out)==count,'native denominator');return out
def jam(b):
 must(b[:4]==b'JAM1','JAM signature');start,length=struct.unpack_from('<II',b,4);cnt=struct.unpack_from('<I',b,544)[0];must(start+length==len(b) and start%2048==0,'JAM length');endtable=556+28*cnt;must(endtable<=start,'table bounds');out={};ext=[]
 for i in range(cnt):
  p=556+28*i;v=struct.unpack_from('<7I',b,p);np=p+v[1];must(endtable<=np<start,'name bounds');ne=b.find(b'\0',np,start);must(ne>=np,'name terminator');n=b[np:ne].decode('ascii');a=v[2]*2048;z=a+v[3];must(n not in out and start<=a<=z<=len(b),'member identity/extent');out[n]=(a,z);ext.append((a,z))
 for prev,nxt in zip(sorted(ext),sorted(ext)[1:]):must(prev[1]<=nxt[0],'member overlap')
 return out

def decode(data,w,h):
 must(w%4==h%4==0 and len(data)==w*h,'BC3 size');result=np.zeros((h,w,4),np.uint8)
 for by in range(h//4):
  for bx in range(w//4):
   b=data[(by*w//4+bx)*16:(by*w//4+bx+1)*16];av=[b[0],b[1]]
   if av[0]>av[1]:av += [(av[0]*(7-k)+av[1]*k)//7 for k in range(1,7)]
   else:av += [(av[0]*(5-k)+av[1]*k)//5 for k in range(1,5)]+[0,255]
   cv=[]
   for c in struct.unpack_from('<HH',b,8):
    r,g,v=(c>>11)&31,(c>>5)&63,c&31;cv.append([(r*8+r//4),(g*4+g//16),(v*8+v//4)])
   cv.extend([[(2*cv[0][c]+cv[1][c])//3 for c in range(3)],[(cv[0][c]+2*cv[1][c])//3 for c in range(3)]])
   ai=int.from_bytes(b[2:8],'little');ci=int.from_bytes(b[12:16],'little')
   for y in range(4):
    for x in range(4):
     k=4*y+x;result[by*4+y,bx*4+x]=cv[(ci>>(2*k))&3]+[av[(ai>>(3*k))&7]]
 return result

def pillow(data,w,h):return np.array(Image.frombytes('RGBA',(w,h),data,'bcn',3))
def shifted(im,dx,dy):
 out=Image.new('L',im.size);out.paste(im,(dx,dy));return out

def render(text,size,rect,fontpath,trip=False):
 outline=2 if size[1]==64 else 1;shadow=0 if trip else outline
 for pt in ([24] if trip else range(48 if size[1]==64 else 24,9,-1)):
  font=ImageFont.truetype(str(fontpath),pt,layout_engine=ImageFont.Layout.BASIC);b=font.getbbox(text);core=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(core).text((10-b[0],10-b[1]),text,font=font,fill=255);b=core.getbbox();core=core.crop((b[0]-outline-shadow,b[1]-outline-shadow,b[2]+outline+shadow,b[3]+outline+shadow));border=core.filter(ImageFilter.MaxFilter(2*outline+1));sh=shifted(border,shadow,shadow);eff=ImageChops.lighter(border,sh).getbbox()
  if eff[2]-eff[0]<=rect[2]-rect[0]-2 and eff[3]-eff[1]<=rect[3]-rect[1]-2:break
 else:raise AssertionError('render fit')
 box=(eff[0]-1,eff[1]-1,eff[2]+1,eff[3]+1);core,border,sh=[v.crop(box) for v in [core,border,sh]];im=Image.new('RGBA',core.size)
 for alpha in [sh.point(lambda x:x*175//255),border]:
  layer=Image.new('RGBA',core.size);layer.putalpha(alpha);im.alpha_composite(layer)
 pal=[(255,255,255),(255,255,239),(255,255,198),(255,255,222)];layer=Image.new('RGBA',core.size);draw=ImageDraw.Draw(layer);bb=core.getbbox()
 for y in range(core.height):
  t=max(0,min(1,(y-bb[1])/max(1,bb[3]-bb[1]-1)))*3;j=min(2,int(t));f=t-j;col=tuple(round(pal[j][k]*(1-f)+pal[j+1][k]*f) for k in range(3));draw.line((0,y,core.width,y),fill=col+(255,))
 layer.putalpha(core);im.alpha_composite(layer);layer=Image.new('RGBA',core.size,(255,255,255,0));layer.putalpha(ImageChops.subtract(core,shifted(core,0,1)).point(lambda x:x*140//255));im.alpha_composite(layer);out=Image.new('RGBA',size);out.paste(im,((rect[0]+rect[2]-im.width)//2,(rect[1]+rect[3]-im.height)//2));return out

selection=load(C/'selection.json');plan=load(R/'work/action_hud_native_plan_001/plan.json');spec=load(C/'adopted_spec.json');fv=load(R/'work/action_hud_font_001/verification.json');manifest=load(C/'final_hashes.json')
roots={C/'final_hashes.json':'b19926b09cd05d8e34e2f0c3dc84daca7f3c2829a14d42f078fe57b886ba4805',C/'selection.json':'e66267951a243c9b05175d27088208ef5ef9fbaa93357c0557bf7544ed348004',C/'FINAL_REPORT.md':'cc1e0ba58eff6a5f51850658fcd952034c52b94303587652e8ddedc6001a71ff'}
pins=dict(roots);pins.update({C/k:v for k,v in manifest.items()});pins.update({R/k:v for k,v in selection['pins'].items()});pins.update({R/k:v for k,v in plan['pins'].items()});pins.update({R/k:v for k,v in fv['inputs'].items()});fontpath=Path(fv['fonts']['Galmuri']['path']);pins[fontpath]=fv['fonts']['Galmuri']['sha256'];base=spec['current_baseline'];pins[R/base['txd']]=base['txd_sha256'];pins[R/base['jam']]=base['jam_sha256']
for k,v in pins.items():must(H(k.read_bytes())==v,'pinned input '+str(k))
# Freeze every file in source evidence directories, even files not listed in manifests.
freeze={}
for dr in [C,R/'work/action_hud_native_plan_001',R/'work/action_hud_font_001']:
 for p in dr.rglob('*'):
  if p.is_file():freeze[p]=H(p.read_bytes())
freeze.update({p:H(p.read_bytes()) for p in pins})
for path,digest in fv['output_png_sha256'].items():
 p=R/'work/action_hud_font_001'/path;must(H(p.read_bytes())==digest,'initial font corpus');freeze[p]=digest
for path,record in load(R/'work/hud_graphics_consumer_context_001/context.json')['inputs'].items():
 p=R/path;must(H(p.read_bytes())==record['sha256'],'initial consumer corpus');freeze[p]=record['sha256']
for path in ['extracted/disc/default.xbe','extracted/jam/global_common/global_common.txd','extracted/jam/global_en/global_en.txd','extracted/disc/global_en.group']:
 p=R/path;freeze[p]=H(p.read_bytes())
save('before_hashes.json',{str(k):v for k,v in freeze.items()})
t=(R/base['txd']).read_bytes();j=(R/base['jam']).read_bytes();ct=(C/'candidate_001/global_en.txd').read_bytes();cj=(C/'candidate_001/global_en.group').read_bytes();orig=(R/'extracted/jam/global_en/global_en.txd').read_bytes();oj=(R/'extracted/disc/global_en.group').read_bytes();ns=txd(t);cn=txd(ct);on=txd(orig);jm=jam(j);cm=jam(cj);om=jam(oj);must(jm==cm,'archive extents');a,z=jm['global_en.txd'];oa,oz=om['global_en.txd'];must(j[a:z]==t and cj[a:z]==ct and oj[oa:oz]==orig,'named member resolve');must(set(ns)==set(cn)==set(on) and len(ns)==73,'native population');must(len(jm)==58,'archive population')
selected=set(selection['assets']);items={i['name']:i for i in plan['items']};auth={i['texture_name']:i for i in load(R/'workspace/text/translation/hud_action_score_authored_001.json')['entries']};cmap=TTFont(fontpath).getBestCmap();allowed=set();write_regions=[];rows=[];images={};oldimages={};expected_art={}
for n in sorted(ns):
 u,v=ns[n],cn[n];must((u['s'],u['e'])==(v['s'],v['e']),'native extent');must(u['native'][:92]==v['native'][:92],'native header '+n)
 if n not in selected:must(u['native']==v['native'],'protected sibling '+n);continue
 must(u['native']==on[n]['native'],'selected immutable original '+n);w,h=u['w'],u['h'];must(len(u['payload'])==w*h and u['fmt']==15 and u['native'][85]==1,'selected BC3 geometry');rec=selection['assets'][n];it=items[n];rect=it['proposals'][1]['rectangle_half_open'];must(rec['mask']==it['proposals'][1],'selected mask');must(rec['literal']==it['working_phrase']==auth[n]['draft_text'],'wording');must(rec['tokens']==it['tokens'],'exact control tokens');must(all(ord(c) in cmap for c in rec['literal']),'cmap');expected_path='work\\action_hud_font_001\\Trip24_no_shadow\\native.png' if n=='hud_trip' else 'work\\action_hud_font_001\\Galmuri\\'+n+'_new.png';must(rec['path']==expected_path,'variant path');art=Image.open(R/rec['path']).convert('RGBA');must(H((R/rec['path']).read_bytes())==rec['sha256'],'art pin');rerender=render(rec['literal'],(w,h),rect,fontpath,n=='hud_trip');must(rerender.tobytes()==art.tobytes(),'independent exact font recipe '+n)
 src=decode(u['payload'],w,h);out=decode(v['payload'],w,h);must(np.abs(out.astype(int)-pillow(v['payload'],w,h).astype(int)).max()<=1,'Pillow agreement');must(out.tobytes()==Image.open(C/'candidate_001'/f'{n}_native.png').convert('RGBA').tobytes(),'persisted decode');l,top,r,bot=rect;inside=np.zeros((h,w),bool);inside[top:bot,l:r]=True;arr=np.array(art);must(not np.any(arr[:,:,3][~inside]),'alpha spill');must(not np.any(arr[:,:,:3][arr[:,:,3]==0]),'hidden RGB in art');clean=src.copy();clean[inside]=0;composite=clean.copy();composite[inside]=arr[inside];must(H(clean.tobytes())==rec['mask']['clean_RGBA_sha256'],'clean hash');must(H(composite.tobytes())==rec['composite_rgba_sha256'],'art composite');must(np.array_equal(out[:,:,3],composite[:,:,3]),'exact alpha');must(np.array_equal(src[~inside],out[~inside]),'protected RGBA/hiddenRGB');must(clean.tobytes()==Image.open(C/'candidate_001'/f'{n}_clean_reference.png').convert('RGBA').tobytes(),'persisted clean')
 blocks=[yy*(w//4)+xx for yy in range(top//4,bot//4) for xx in range(l//4,r//4)];must(blocks==rec['mask']['editable_blocks'],'mask blocks');protected=sorted(set(range(w*h//16))-set(blocks));must(protected==rec['mask']['protected_blocks'],'protected denominator');changed=[]
 for bi in range(w*h//16):
  s=u['s']+92+bi*16
  if bi in blocks:allowed.update(range(s,s+16))
  if t[s:s+16]!=ct[s:s+16]:must(bi in blocks,'protected block');changed.append(bi);write_regions.append((n,bi,s,t[s:s+16],ct[s:s+16]))
 alpha=composite[:,:,3:4]/255;err=np.abs(out[:,:,:3].astype(float)-composite[:,:,:3])*alpha;rows.append({'name':n,'phrase':rec['literal'],'native_dimensions':[w,h],'total_blocks':w*h//16,'editable_blocks':len(blocks),'protected_blocks':len(protected),'changed_blocks':len(changed),'pm_rgb_mae':float(err.mean()),'all_alpha_exact':True,'rerender_exact':True,'descriptor_views':{k:[round(w*s),round(32*s)] for k,s in [('consumer',.7),('smallest',.55),('consumer75',.4125)]}});images[n]=Image.fromarray(out);oldimages[n]=Image.fromarray(src);expected_art[n]=Image.fromarray(composite)
actual=set(np.flatnonzero(np.frombuffer(t,np.uint8)!=np.frombuffer(ct,np.uint8)).tolist());must(actual<=allowed,'full TXD diff');must(cj[:a]==j[:a] and cj[z:]==j[z:],'all nonmember/header/padding bytes');inverse=bytearray(ct)
for n,bi,s,before,after in write_regions:inverse[s:s+16]=before
must(bytes(inverse)==t,'full TXD inverse');must(cj[:a]+bytes(inverse)+cj[z:]==j,'full JAM inverse');must(len(write_regions)==3792 and len(actual)==47339,'reported diff counts');wp=load(C/'candidate_001/write_plan.json');must(len(wp['writes'])==len(write_regions),'write count');derived={(n,bi,s,b.hex(),c.hex()) for n,bi,s,b,c in write_regions};must(derived=={(v['writer'],v['block'],v['txd_offset'],v['before_hex'],v['after_hex']) for v in wp['writes']},'independent exact write plan')
for name,blob in [('global_en.txd',t),('global_en.group',j)]:must((C/'noop_001'/name).read_bytes()==blob,'persisted no-op')
# Always-four-color boundary fixtures include both alpha modes.
fixtures=[]
for c0,c1 in [(0x001f,0xf800),(0x7bef,0x7bef),(0xf800,0x001f)]:
 b=bytes([0,255])+int('7654321076543210',8).to_bytes(6,'little')+struct.pack('<HHI',c0,c1,0xe4e4e4e4);d=decode(b,4,4);must(np.abs(d.astype(int)-pillow(b,4,4).astype(int)).max()<=1,'BC3 order fixture');fixtures.append({'c0':c0,'c1':c1,'max_pillow_delta':int(np.abs(d.astype(int)-pillow(b,4,4).astype(int)).max())})
save('native_results.json',{'rows':rows,'txd_bytes':len(t),'jam_bytes':len(j),'native_count':len(ns),'selected_count':len(selected),'unchanged_natives':sorted(set(ns)-selected),'member_count':len(jm),'unchanged_members':sorted(set(jm)-{'global_en.txd'}),'changed_blocks':len(write_regions),'changed_bytes':len(actual),'allowed_block_bytes':len(allowed),'protected_txd_bytes':len(t)-len(allowed),'inverse_txd_sha256':H(bytes(inverse)),'inverse_jam_sha256':H(j),'fixtures':fixtures})
print('NATIVE PASS',len(ns),len(write_regions),len(actual),flush=True)
# Independent consumer table read from immutable XBE bytes and native names.
ctx=load(R/'work/hud_graphics_consumer_context_001/context.json');xbe_path=R/'extracted/disc/default.xbe';xbe=xbe_path.read_bytes();must(H(xbe)==ctx['xbe_sha256'],'source XBE pin');alphabet={}
for en in ctx['alphabet47']:
 ev=en['evidence'];blob=xbe[ev['file_offset']:ev['file_offset']+ev['size']];must(blob.hex()==ev['raw_hex'] and H(blob)==ev['sha256'],'alphabet evidence');tok=chr(struct.unpack_from('<I',blob)[0]);width,height=struct.unpack_from('<ff',blob,8);must(tok==en['token'] and width==en['width_units'] and height==en['height_units'],'descriptor fields');alphabet.setdefault(tok,{'texture':en['texture'],'width':width,'height':height})
for ev in plan['consumer_constants']+plan['new_code_and_data']:
 raw=bytes.fromhex(ev['raw_hex']);must(xbe[ev['file_offset']:ev['file_offset']+len(raw)]==raw and H(raw)==ev['sha256'],'plan XBE evidence')
corpus={}
for p,hsh in fv['output_png_sha256'].items():
 f=R/'work/action_hud_font_001'/p;must(H(f.read_bytes())==hsh,'font corpus '+p);corpus[str(f)]=hsh
for p,rec in ctx['inputs'].items():
 f=R/p;must(len(f.read_bytes())==rec['size'] and H(f.read_bytes())==rec['sha256'],'consumer corpus '+p);corpus[str(f)]=rec['sha256']
commonpath=R/'extracted/jam/global_common/global_common.txd';common=commonpath.read_bytes();must(H(common)=='fd1c91d4f4918776d8e8a305eec1d4a4b4f65fe57cfb21940f50fce8f8abcff7','common TXD pin');commons=txd(common);neighbors={};nr=load(C/'neighbor_recipes.json')
for name in ['hud_ko','hud_kill','0','1','2']:
 nn=(commons if name in '012' else ns)[name];raw=decode(nn['payload'],nn['w'],nn['h']);must(H(nn['native'])==nr['unchanged_native_pins'][name]['native_sha256'] and H(raw.tobytes())==nr['unchanged_native_pins'][name]['rgba_sha256'],'neighbor pin '+name);neighbors[name]=Image.fromarray(raw)
recipes=['d k','D k','d K','D K','dw','Dw','2 k C','10 k C','2 K C','10 K C'];must(nr['recipes']==recipes and nr['advance_factor']==.8,'recipe corpus');cases=[]
for source,ims in [('Source',oldimages),('BC3',images)]:
 for ri,recipe in enumerate(recipes):
  for label,sx,sy,fade in [('base',25.6,25.6,1),('trough',19.2,19.2,1),('terminal95',32,19.2,.5),('terminal99',62.9248,14.08,.1)]:
   canvas=Image.new('RGBA',(math.ceil(sum(alphabet[c]['width']*sx*.8 for c in recipe)+100),math.ceil(sy)+2));x=0;prior=[];collisions=0;geometry=[]
   for c in recipe:
    d=alphabet[c];name=d['texture'];sz=(round(d['width']*sx),round(d['height']*sy));geometry.append({'token':c,'native':name,'xy':[round(x),0],'dimensions':sz})
    if name is not None:
     native=ims[name] if name in ims else neighbors[name];im=native.resize(sz,Image.Resampling.BILINEAR);mask=Image.new('L',canvas.size);mask.paste(im.getchannel('A').point(lambda a:255 if a>=32 else 0),(round(x),0))
     for other in prior:collisions+=sum(v!=0 for v in ImageChops.multiply(other,mask).getdata())
     prior.append(mask);im.putalpha(im.getchannel('A').point(lambda a:round(a*fade)));canvas.alpha_composite(im,(round(x),0))
    x+=d['width']*sx*.8
   actual_im=Image.open(C/'compositions'/source/f'{ri:02}_{label}.png');must(actual_im.size==canvas.size and actual_im.tobytes()==canvas.tobytes(),'composition reproduce '+source+recipe+label);must(collisions==0,'neighbor collision');cases.append({'source':source,'recipe':recipe,'view':label,'dimensions':canvas.size,'collision_pixels_alpha_ge32':collisions,'geometry':geometry})
# Verify all fourteen source/art/native panel pixel tiles in descriptor-correct boards.
board_checks=[]
for mode,scale in [('consumer',.7),('smallest',.55),('consumer75',.55*.75)]:
 board=Image.open(C/f'comparison_{mode}_descriptor.png').convert('RGB');checks=0
 for row,n in enumerate(spec['scope']):
  for col,im in enumerate([oldimages[n],expected_art[n],images[n]]):
   sz=(round(ns[n]['w']*scale),round(32*scale));im=im.resize(sz,Image.Resampling.BILINEAR)
   for k,bg in enumerate([24,112,235]):
    tile=Image.new('RGBA',sz,(bg,bg,bg,255));tile.alpha_composite(im);x=col*300+(300-sz[0])//2;y=40+row*110+22+k*(sz[1]+3);must(board.crop((x,y,x+sz[0],y+sz[1])).tobytes()==tile.convert('RGB').tobytes(),'descriptor tile '+mode+n);checks+=1
 board_checks.append({'mode':mode,'verified_tiles':checks})
save('consumer_results.json',{'alphabet_entries_verified':len(ctx['alphabet47']),'font_and_consumer_corpus_pins':len(corpus),'compositions':cases,'descriptor_boards':board_checks,'runtime':'NOT_RUN','limits':['Ideal decimal geometry, Pillow bilinear filtering and nominal fade only.','Taunt/counter style applicability provisional.','Not tint/GPU sampling/motion/gameplay proof.']})
print('CONSUMER PASS',len(cases),'compositions; 378 descriptor tiles',flush=True)
# Self-contained fail-closed independent audit, exercised with in-memory corruptions.
def audit(targ,group,sel=selection,writes=wp['writes'],pinmap=pins):
 must(sel==selection,'selection identity')
 for p,hsh in pinmap.items():must(H(p.read_bytes())==hsh,'pin identity')
 must(len(targ)==len(t) and len(group)==len(j),'artifact length');parsed=txd(targ);must(set(parsed)==set(ns),'native identities');must(jam(group)==jm,'JAM metadata');must(group[a:z]==targ and group[:a]==j[:a] and group[z:]==j[z:],'JAM protection');seen=set();expected=bytearray(t)
 for wr in writes:
  n=wr['writer'];must(n in selected,'writer identity');bi=wr['block'];s=wr['txd_offset'];must(bi in selection['assets'][n]['mask']['editable_blocks'] and s==ns[n]['s']+92+bi*16 and wr['jam_offset']==a+s,'protected write');before=bytes.fromhex(wr['before_hex']);after=bytes.fromhex(wr['after_hex']);must(wr['size']==16 and len(before)==len(after)==16 and before==t[s:s+16] and before!=after and H(before)==wr['before_sha256'] and H(after)==wr['after_sha256'],'write pin');must(not seen.intersection(range(s,s+16)),'overlap');seen.update(range(s,s+16));expected[s:s+16]=after
 must(bytes(expected)==targ,'full final diff')
 for n in selected:
  nn=parsed[n];result=decode(nn['payload'],nn['w'],nn['h']);must(np.array_equal(result[:,:,3],np.array(expected_art[n])[:,:,3]),'alpha/art identity');must(nn['payload']==cn[n]['payload'],'frozen selected payload')
 return True
audit(ct,cj);negative=[]
def rejection(label,func):
 try:func()
 except (AssertionError,ValueError,struct.error,UnicodeError,KeyError,IndexError) as e:negative.append({'case':label,'rejected':True,'reason':str(e)});return
 raise AssertionError('ACCEPTED BAD CONTROL '+label)
def flip(offset):
 altered=bytearray(ct);altered[offset]^=1;return bytes(altered)
def corrupt_native(label,offset):
 altered=flip(offset);rejection(label,lambda:audit(altered,cj[:a]+altered+cj[z:]))
for n in sorted(ns):
 if n not in selected:corrupt_native('sibling '+n,ns[n]['s']+92)
for n in sorted(selected):
 corrupt_native('header '+n,ns[n]['s']+4)
 protected=selection['assets'][n]['mask']['protected_blocks']
 if protected:corrupt_native('protected block '+n,ns[n]['s']+92+protected[0]*16)
corrupt_native('dictionary header',4);corrupt_native('allowed pixel corruption',write_regions[0][2]);rejection('TXD truncation',lambda:audit(ct[:-1],cj));rejection('JAM truncation',lambda:audit(ct,cj[:-1]))
for off,label in [(0,'JAM signature'),(556,'JAM table'),(3000,'JAM name/padding'),(z,'post TXD padding')]:
 altered=bytearray(cj);altered[off]^=1;rejection(label,lambda altered=altered:audit(ct,bytes(altered)))
for label,field,value in [('wrong phrase','literal','오류'),('wrong art','path','wrong.png'),('stale art','sha256','0'*64),('wrong mask','mask',{})]:
 bad=copy.deepcopy(selection);bad['assets']['hud_trip'][field]=value;rejection(label,lambda bad=bad:audit(ct,cj,sel=bad))
badpins=dict(pins);badpins[next(iter(badpins))]='0'*64;rejection('stale input pin',lambda:audit(ct,cj,pinmap=badpins))
for label,mut in [('missing write',lambda x:x.pop()),('overlap',lambda x:x.append(copy.deepcopy(x[0]))),('wrong writer',lambda x:x[0].update(writer='fe_locked')),('inverse stale byte',lambda x:x[0].update(before_hex='00'*16)),('unplanned after byte',lambda x:x[0].update(after_hex='ff'*16)),('protected mask block',lambda x:x[0].update(block=999999)),('wrong JAM offset',lambda x:x[0].update(jam_offset=0))]:
 bad=copy.deepcopy(wp['writes']);mut(bad);rejection(label,lambda bad=bad:audit(ct,cj,writes=bad))
save('negative_controls.json',{'status':'PASS','scope':'Independent audit rejection, not a claim of exercising producer implementation','cases':negative,'count':len(negative)})
freeze.update({Path(p):v for p,v in corpus.items()});freeze.update({p:H(p.read_bytes()) for p in [xbe_path,commonpath,R/'extracted/jam/global_en/global_en.txd',R/'extracted/disc/global_en.group']})
for p,hsh in freeze.items():must(H(p.read_bytes())==hsh,'input changed during review '+str(p))
save('after_hashes.json',{str(k):v for k,v in freeze.items()});save('verification_summary.json',{'status':'PASS','scope':'Independent static development artifact audit only','candidate_txd_sha256':H(ct),'candidate_jam_sha256':H(cj),'unchanged_frozen_files_checked':len(freeze),'initial_frozen_files':len(load(O/'before_hashes.json')),'corpus_extra_files':len(corpus),'selected_native_blocks_total':sum(v['total_blocks'] for v in rows),'selected_editable_blocks':sum(v['editable_blocks'] for v in rows),'selected_protected_blocks':sum(v['protected_blocks'] for v in rows),'changed_blocks':len(write_regions),'changed_bytes':len(actual),'negative_controls':len(negative),'consumer_cases':80,'no_gameplay_claim':True})
print('ALL STATIC PASS',len(negative),'negative controls;',len(freeze),'frozen files',flush=True)

save('protected_identity_hashes.json',{'natives':{n:{'current009_sha256':H(ns[n]['native']),'candidate_sha256':H(cn[n]['native']),'unchanged':ns[n]['native']==cn[n]['native']} for n in sorted(ns)},'members':{n:{'bytes':end-start,'current009_sha256':H(j[start:end]),'candidate_sha256':H(cj[start:end]),'unchanged':j[start:end]==cj[start:end]} for n,(start,end) in jm.items()},'original_extracted_txd_sha256':H(orig),'original_extracted_group_sha256':H(oj)})
