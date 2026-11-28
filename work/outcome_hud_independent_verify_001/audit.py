import pathlib,json,struct,hashlib,itertools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
W=pathlib.Path(__file__).resolve().parent; R=W.parents[1]; O=R/'work/outcome_hud_native_001'; C=O/'candidate_003'
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text('utf8'))
def check(x,msg):
 if not x:raise AssertionError(msg)
def put(n,v):(W/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda v:int(v)),'utf8')
pins=load(O/'final_hashes.json');check(H((O/'final_hashes.json').read_bytes())=='3bd82da4f0d4b94fea68828af9f0927889c3fc2f50d5c7d54012a61f1ecb3f9c','freeze manifest')
def frozen():
 for p,h in pins.items():check(H((O/p).read_bytes())==h,'frozen '+p)
frozen(); S=load(O/'adopted_spec.json'); sel=load(O/'selection.json'); plan=load(C/'write_plan.json')
for p,h in sel['pins'].items():check(H((R/p).read_bytes())==h,'input '+p)
for p,h in plan['code_sha256'].items():check(H((R/p).read_bytes())==h,'code '+p)
font=TTFont(sel['font']['path']);check(H(pathlib.Path(sel['font']['path']).read_bytes())==sel['font']['sha256'],'font')
for c,g in sel['font']['glyphs'].items():
 check(font.getBestCmap()[ord(c)]==g['glyph_name'],'cmap');check(H(font['glyf'][g['glyph_name']].compile(font['glyf']))==g['outline_sha256'],'outline')
def fs(path):
 entries={}; seen=set()
 with path.open('rb') as f:
  f.seek(65536);v=f.read(2048);check(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','volume')
  def directory(sec,size,prefix=''):
   check((sec,size) not in seen,'directory cycle');seen.add((sec,size));f.seek(sec*2048);b=f.read(size);nodes=set()
   def node(o):
    check(o not in nodes and o+14<=len(b),'node');nodes.add(o);l,r,s,n,a,k=struct.unpack_from('<HHIIBB',b,o);name=b[o+14:o+14+k].decode('ascii');key=prefix+name;check(key not in entries,'duplicate');entries[key]=(s,n)
    if a&16 and n:directory(s,n,key+'/')
    if l:node(l*4)
    if r:node(r*4)
   node(0)
  directory(*struct.unpack_from('<II',v,20))
 return entries
ip=load(R/'work/outcome_hud_native_plan_001/plan.json')['current_ISO']; iso=R/ip['path'];check(iso.stat().st_size==ip['size'],'ISO size');entries=fs(iso)
def extent(name):
 s,n=entries[name]
 with iso.open('rb') as f:f.seek(s*2048);return f.read(n)
j=extent('global_en.group');check(j==(R/S['current_baseline']['jam']).read_bytes(),'actual ISO baseline');xbe=extent('default.xbe')
for n in ['global_de.group','global_fr.group']:check(extent(n)==(R/'extracted/disc'/n).read_bytes(),'locale')
def jam(b):
 check(b[:4]==b'JAM1','JAM');start,size=struct.unpack_from('<II',b,4);check(start+size==len(b),'JAM size');count=struct.unpack_from('<I',b,544)[0];members={}
 for i in range(count):
  o=556+28*i;v=struct.unpack_from('<7I',b,o);q=o+v[1];end=b.index(0,q,start);name=b[q:end].decode('ascii');a=v[2]*2048;z=a+v[3];check(name not in members and start<=a<=z<=len(b),'member');members[name]=(a,z)
 ranges=sorted(members.values());check(all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),'overlap');return members
ms=jam(j);check(len(ms)==58,'58 members');a,z=ms['global_en.txd'];t=j[a:z];check(t==(R/S['current_baseline']['txd']).read_bytes(),'embedded baseline')
nt=(C/'global_en.txd').read_bytes();nj=(C/'global_en.group').read_bytes()
check(H(nt)=='66d3929c9f3eb055393a759704643ccdac00997a5b2016020b8864ae579c0a59','final TXD');check(H(nj)=='2c397779e04b144a10fe9bf407277ed8a63023f9be998566d613d1fabc6dd048','final group')
def chunks(b,start,end):
 out=[]
 while start<end:
  k,n,v=struct.unpack_from('<III',b,start);q=start+12;check(q+n<=end,'chunk size');out.append((k,q,q+n));start=q+n
 check(start==end,'chunk tail');return out
def natives(b):
 roots=chunks(b,0,len(b));check(len(roots)==1 and roots[0][0]==22,'dictionary');cs=chunks(b,*roots[0][1:]);count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for k,q,e in cs:
  if k!=21:continue
  cc=chunks(b,q,e);check(cc[0][0]==1,'native struct');s,z=cc[0][1:];name=b[s+8:s+40].split(b'\0')[0].decode('ascii');check(name not in out,'native name');out[name]=(s,z)
 check(count==len(out)==73,'73 natives');return out
ns=natives(t);check(natives(nt)==ns and jam(nj)==ms,'structure');check(nj[:a]==j[:a] and nj[z:]==j[z:] and nj[a:z]==nt,'all other group bytes')
expected=bytearray(t);inverse=bytearray(nt);used=set()
for wr in plan['writes']:
 off=wr['txd_offset'];b=bytes.fromhex(wr['before_hex']);c=bytes.fromhex(wr['after_hex']);check(len(b)==len(c)==16 and off not in used and wr['jam_offset']==a+off,'write geometry');used.add(off);check(t[off:off+16]==b and nt[off:off+16]==c and b!=c,'write bytes');expected[off:off+16]=c;inverse[off:off+16]=b
check(expected==nt and inverse==t and nj[:a]+inverse+nj[z:]==j,'full forward/inverse')
changed=int(np.count_nonzero(np.frombuffer(t,np.uint8)!=np.frombuffer(nt,np.uint8)));check(len(used)==17500 and changed==248218,'derived delta')
def decode(raw,w,h):
 check(len(raw)==w*h,'payload size');out=np.zeros((h,w,4),np.uint8)
 for off in range(0,len(raw),16):
  aa,bb=raw[off:off+2];ab=int.from_bytes(raw[off+2:off+8],'little');c,d,cb=struct.unpack_from('<HHI',raw,off+8)
  def rgb(v):return np.array([((v>>11)*255)//31,(((v>>5)&63)*255)//63,((v&31)*255)//31],int)
  # RGB565 bit replication matches hardware endpoint expansion.
  def rgb(v):
   r=v>>11;g=(v>>5)&63;b=v&31;return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)])
  p,q=rgb(c),rgb(d);colors=[p,q,(2*p+q)//3,(p+2*q)//3];alph=[aa,bb]+([((7-i)*aa+i*bb)//7 for i in range(1,7)] if aa>bb else [((5-i)*aa+i*bb)//5 for i in range(1,5)]+[0,255]);block=off//16;x=block%(w//4)*4;y=block//(w//4)*4
  for k in range(16):out[y+k//4,x+k%4]=[*colors[(cb>>(2*k))&3],alph[(ab>>(3*k))&7]]
 return out
def tex(name,data):
 s,e=ns[name];w,h=struct.unpack_from('<HH',data,s+80);return decode(data[s+92:e],w,h)
F=R/'work/outcome_hud_font_001';fv=load(F/'verification.json');words={e['texture_name']:e['draft_text'] for e in load(R/'workspace/text/translation/hud_outcome_wording_authored_001.json')['entries']}
metrics={}; images={}; controls=[]
for name,(s,e) in ns.items():
 if name not in sel['assets']:check(t[s:e]==nt[s:e],'sibling '+name)
for item in S['english']:
 n=item['name'];s,e=ns[n];w,h=struct.unpack_from('<HH',t,s+80);check(t[s:s+92]==nt[s:s+92],'header');check(struct.unpack_from('<IHHHHBBBBI',nt,s+72)==(1280,1,0,w,h,32,1,4,15,w*h),'format');old=tex(n,t);new=tex(n,nt);pil=np.array(Image.frombytes('RGBA',(w,h),nt[s+92:e],'bcn',(3,'DXT5')));check(np.abs(pil.astype(int)-new).max()<=1,'Pillow')
 rec=sel['assets'][n];art=np.array(Image.open(R/rec['path']).convert('RGBA'));check(H((R/rec['path']).read_bytes())==rec['sha256'] and rec['literal']==words[n],'art/word');l,u,r,d=item['proposed_edit']['rectangle_half_open'];outside=np.ones((h,w),bool);outside[u:d,l:r]=False;check(not art[outside,3].any(),'spill');check(np.array_equal(new[outside],old[outside]),'hidden RGBA');prepared=old.copy();prepared[u:d,l:r]=art[u:d,l:r];check(H(prepared.tobytes())==rec['composite_rgba_sha256'],'composite')
 yy,xx=np.where(old[:,:,3]>0);snap=[xx.min()//4*4,yy.min()//4*4,(xx.max()+4)//4*4,(yy.max()+4)//4*4];check(snap==[l,u,r,d],'independent source snap')
 check(np.array_equal(new[:,:,3]>0,prepared[:,:,3]>0),'support');check(np.array_equal(new[:,:,3][prepared[:,:,3]==255],prepared[:,:,3][prepared[:,:,3]==255]),'opaque');check(np.array_equal(new[:,:,3]==0,prepared[:,:,3]==0),'zero');err=np.abs(new.astype(float)-prepared.astype(float));check(err[:,:,3].max()<=24,'alpha fidelity')
 blocks={k for k in range(w*h//16) if t[s+92+k*16:s+108+k*16]!=nt[s+92+k*16:s+108+k*16]};allowed={y*(w//4)+x for y in range(u//4,d//4) for x in range(l//4,r//4)};check(blocks<=allowed,'protected blocks')
 check(nt[s:e]==(C/(n+'.native')).read_bytes() and nt[s+92:e]==(C/(n+'.bc3')).read_bytes(),'export bytes');check(np.array_equal(new,np.array(Image.open(C/(n+'_native.png')))),'preview binding')
 for ev in rec['events']:
  sr=ev['source_record'];check(xbe[sr['file_offset']:sr['file_offset']+sr['size']]==bytes.fromhex(sr['raw_hex']),'consumer record');check(list(struct.unpack_from('<ff',bytes.fromhex(sr['raw_hex']),4))==ev['consumer_base'],'consumer dims')
 metrics[n]={'alpha_max':float(err[:,:,3].max()),'alpha_mean':float(err[:,:,3].mean()),'premultiplied_rgb_mean':float(np.abs(new[:,:,:3]*new[:,:,3,None].astype(float)/255-prepared[:,:,:3]*prepared[:,:,3,None].astype(float)/255).mean()),'pillow_max':int(np.abs(pil.astype(int)-new).max()),'changed_blocks':len(blocks),'source_snapped':snap};images[n]=(old,prepared,new)
 Image.fromarray(new).save(W/(n+'_decoded.png'))
print('FINAL BYTE AUDIT PASS',len(ns),len(ms),len(used),changed,flush=True)
def shift(im,x,y):
 out=Image.new('L',im.size);out.paste(im,(x,y));return out
def reconstruct(item,alt):
 meta=item['variants']['Galmuri'];pt=meta['font_px'];lines=item['layout_text'].split('\n');font=ImageFont.truetype(sel['font']['path'],pt,layout_engine=ImageFont.Layout.BASIC);boxes=[font.getbbox(line) for line in lines];ww=max(b[2]-b[0] for b in boxes);hh=sum(b[3]-b[1] for b in boxes)+8*(len(lines)-1);mask=Image.new('L',(ww+20,hh+20));draw=ImageDraw.Draw(mask);y=10
 for line,b in zip(lines,boxes):draw.text((10+(ww-b[2]+b[0])//2-b[0],y-b[1]),line,font=font,fill=255);y+=b[3]-b[1]+8
 outline=mask.filter(ImageFilter.MaxFilter(5));shadow=shift(outline,2,2);b=ImageChops.lighter(outline,shadow).getbbox();crop=(b[0]-1,b[1]-1,b[2]+1,b[3]+1);mask=mask.crop(crop);outline=outline.crop(crop);shadow=shadow.crop(crop)
 palettes={'red':[(255,155,150),(248,58,55),(175,28,29),(245,75,70)],'green':[(162,255,115),(50,231,10),(14,132,4),(68,231,12)],'gold':[(255,252,166),(255,210,22),(190,116,4),(255,216,28)]};kind=item['color'];palette=palettes[kind];im=Image.new('RGBA',mask.size)
 def layer(rgb,alpha):
  q=Image.new('RGBA',mask.size,(*rgb,0));q.putalpha(alpha);im.alpha_composite(q)
 layer((16,13,10),shadow.point(lambda v:v*190//255));layer({'red':(57,15,17),'green':(14,37,10),'gold':(66,35,8)}[kind],outline)
 b=mask.getbbox();bounds=[(b[1],b[3])]*mask.height
 if alt:
  rows=np.where(np.array(mask).any(axis=1))[0].tolist();gap,lo,hi=max((v-u,u,v) for u,v in zip(rows,rows[1:]));check(gap>=5,'line gap');bounds=[(rows[0],lo+1) if y<(lo+hi)//2 else (hi,rows[-1]+1) for y in range(mask.height)]
 gradient=Image.new('RGBA',mask.size);gd=ImageDraw.Draw(gradient)
 for y,(lo,hi) in enumerate(bounds):
  pos=min(1,max(0,(y-lo)/max(1,hi-lo-1)))*3;k=min(2,int(pos));f=pos-k;rgb=tuple(round(palette[k][i]*(1-f)+palette[k+1][i]*f) for i in range(3));gd.line((0,y,mask.width,y),fill=(*rgb,255))
 gradient.putalpha(mask);im.alpha_composite(gradient);layer(palette[0],ImageChops.subtract(mask,shift(mask,0,1)).point(lambda v:v*125//255));env=item['mask'];out=Image.new('RGBA',tuple(item['source_size']));out.paste(im,((env[0]+env[2]-im.width)//2,(env[1]+env[3]-im.height)//2));return np.array(out)
for item in fv['items']:
 n=item['name'];rec=sel['assets'][n];check(' '.join(item['layout_text'].split('\n'))==words[n],'linebreak meaning');rebuilt=reconstruct(item,rec['variant']=='per_line_gradient');check(np.array_equal(rebuilt,np.array(Image.open(R/rec['path']))),'independent art reconstruction '+n);metrics[n]['independent_art_reconstruction_exact']=True
def validate_bytes(candidate,group):
 check(candidate==expected,'unplanned byte');check(group[:a]==j[:a] and group[z:]==j[z:] and group[a:z]==candidate,'group preservation')
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,IndexError,struct.error):controls.append(name);return
 raise AssertionError('Mutation accepted: '+name)
for name,(s,e) in ns.items():
 bad=bytearray(nt);bad[s]^=1;reject('native_header_or_sibling_'+name,lambda b=bad:validate_bytes(b,nj))
for name in sel['assets']:
 s,e=ns[name];bad=bytearray(nt);bad[e-1]^=1;reject('protected_tail_'+name,lambda b=bad:validate_bytes(b,nj))
for i,pos in enumerate([0,a-1,z,len(nj)-1]):
 bad=bytearray(nj);bad[pos]^=1;reject('group_header_padding_'+str(i),lambda b=bad:validate_bytes(nt,b))
reject('missing_write',lambda:validate_bytes(t,nj));reject('truncated',lambda:validate_bytes(nt[:-1],nj))
for n,(old,prepared,new) in images.items():
 bad=new.copy();y,x=np.argwhere(prepared[:,:,3]>0)[0];bad[y,x,3]=0;reject('alpha_support_'+n,lambda b=bad,p=prepared:check(np.array_equal(b[:,:,3]>0,p[:,:,3]>0),'support'))
for label,factor in [('native',None),('base',1),('base75',.75),('opening_half',.5)]:
 board=Image.new('RGB',(1560,sum(im[0].shape[0]+22 for im in images.values())*3),(30,30,30));draw=ImageDraw.Draw(board);y=0
 for n,ims in images.items():
  h,w=ims[0].shape[:2];dims=(w,h) if factor is None else tuple(round(v*factor) for v in sel['assets'][n]['events'][0]['consumer_base'])
  for bg in [(16,16,20),(118,118,118),(240,240,236)]:
   for col,arr in enumerate(ims):
    x=col*520;draw.rectangle((x,y,x+519,y+h+21),fill=bg);draw.text((x+2,y+2),n+' '+['source','selected','decoded'][col]+' '+str(dims),fill='white' if bg[0]<128 else 'black');im=Image.fromarray(arr).resize(dims,Image.Resampling.BILINEAR);board.paste(im,(x+(520-dims[0])//2,y+22),im)
   y+=h+22
 board.save(W/(label+'.png'))
scenarios=[('pass_breakeven',[('fe_pass',180)],'hud_breakeven'),('pass_sleeper',[('fe_pass',180)],'hud_sleeper_hit'),('boss_notice_pass',[('hud_boss_defeated',122),('fe_pass',180)],'hud_colossal_hit'),('door_lives',[('hud_fail_must_smash_door',155),('hud_fail_lives',180)],'hud_turkey'),('door_boss',[('hud_fail_must_smash_door',155),('hud_fail_must_kill_the_boss',155)],'hud_straight_to_video')];grades=load(R/'work/movie_grade_native_plan_001/current008_and_consumer.json')['terms'];overlaps={}
for title,outs,gn in scenarios:
 board=Image.new('RGB',(1920,960));overlaps[title]={}
 for row,(tag,data) in enumerate([('source',t),('candidate',nt)]):
  for col,bg in enumerate([(16,16,20),(118,118,118),(240,240,236)]):
   canvas=Image.new('RGBA',(640,480),(*bg,255));layers=[]
   for n,cy in outs+[(gn,300)]:
    dims=tuple(map(round,sel['assets'][n]['events'][0]['consumer_base'] if n in sel['assets'] else next(g['consumer_base_dimensions'] for g in grades if g['name']==n)));im=Image.fromarray(tex(n,data)).resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',canvas.size);layer.paste(im,(320-dims[0]//2,cy-dims[1]//2));canvas.alpha_composite(layer);layers.append((n,np.array(layer)[:,:,3]>0))
   if col==0:overlaps[title][tag]=[{ 'a':na,'b':nb,'pixels':int((ma&mb).sum())} for (na,ma),(nb,mb) in itertools.combinations(layers,2)]
   board.paste(canvas.convert('RGB'),(640*col,480*row))
 board.save(W/(title+'.png'))
check([e['enum'] for e in sel['assets']['fe_pass']['events']]==[12,13],'shared PASS');check(sel['assets']['hud_boss_defeated']['events'][0]['consumer_base']==[384.,48.],'boss base');frozen()
put('results.json',{'status':'PASS static independent final-byte scope','native_count':73,'member_count':58,'unchanged_siblings':62,'changed_blocks':len(used),'changed_bytes':changed,'TXD_sha256':H(nt),'group_sha256':H(nj),'ISO_named_extent':entries['global_en.group'],'whole_ISO_hash':'not rehashed; no ISO created or modified','full_inverse_exact':True,'frozen_inputs_unchanged':True,'frozen_files_checked':len(pins),'selected_input_pins_checked':len(sel['pins']),'metrics':metrics,'mutation_controls':controls,'conditional_overlaps':overlaps,'runtime':'NOT_RUN','human_approval':'PENDING'})
print('ALL PASS: art independently reconstructed; controls',len(controls),flush=True)
