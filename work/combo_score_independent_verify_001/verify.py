import json,struct,hashlib,math,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; P=R/'work/combo_score_native_001'; C=P/'candidate_001'; F=R/'work/combo_score_font_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p):return json.loads(p.read_text('utf8'))
def ck(x,s):
 if not x:raise ValueError(s)
def put(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def chunks(b,start,end):
 result=[]
 while start<end:
  ck(start+12<=end,'chunk header');t,n,v=struct.unpack_from('<III',b,start);stop=start+12+n;ck(stop<=end,'chunk size');result.append((t,start+12,stop));start=stop
 ck(start==end,'chunk end');return result
def txd(b):
 root=chunks(b,0,len(b));ck(len(root)==1 and root[0][0]==22,'TXD root'); cs=chunks(b,*root[0][1:]);ck(cs[0][0]==1,'TXD count header');out={}
 for t,a,z in cs[1:]:
  if t==21:
   inner=chunks(b,a,z);ck(inner[0][0]==1,'native struct');s,e=inner[0][1:];name=b[s+8:s+40].split(b'\0')[0].decode('ascii');ck(name not in out,'duplicate texture');out[name]=(s,e)
 ck(len(out)==struct.unpack_from('<H',b,cs[0][1])[0]==73,'73 textures');return out
def jam(b):
 ck(b[:4]==b'JAM1','JAM magic');start,length=struct.unpack_from('<II',b,4);ck(start+length==len(b) and start%2048==0,'JAM size');cnt=struct.unpack_from('<I',b,544)[0];out={}
 for i in range(cnt):
  o=556+i*28;v=struct.unpack_from('<7I',b,o);ns=o+v[1];ck(556+28*cnt<=ns<start,'name offset');ne=b.index(0,ns,start);name=b[ns:ne].decode('ascii');a=v[2]*2048;e=a+v[3];ck(start<=a<=e<=len(b) and name not in out,'member extent');out[name]=(a,e)
 rs=sorted(out.values());ck(all(a[1]<=b[0] for a,b in zip(rs,rs[1:])),'member overlaps');ck(cnt==58,'58 members');return out
def iso_named(path):
 out={}
 with path.open('rb') as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS');seen=set()
  def directory(sec,size,prefix=''):
   ck((sec,size) not in seen,'dir cycle');seen.add((sec,size));f.seek(sec*2048);d=f.read(size);visited=set()
   def node(o):
    ck(o not in visited and o+14<=len(d),'dir node');visited.add(o);l,r,s,n,a,k=struct.unpack_from('<HHIIBB',d,o);ck(k>0 and o+14+k<=len(d),'dir name');name=d[o+14:o+14+k].decode('ascii');full=prefix+name;ck(full not in out and s*2048+n<=path.stat().st_size,'file extent');out[full]=(s*2048,n)
    if a&16 and n:directory(s,n,full+'/')
    if l:node(l*4)
    if r:node(r*4)
   node(0)
  directory(*struct.unpack_from('<II',v,20))
  data={}
  for n in ['global_en.group','default.xbe']:
   a,z=out[n];f.seek(a);data[n]=f.read(z)
 return out,data
def decode(raw,w,h):
 b=np.frombuffer(raw,np.uint8).reshape(-1,16).astype(np.int64);count=len(b); pal=np.zeros((count,8),np.int64);pal[:,0:2]=b[:,:2];high=b[:,0]>b[:,1]
 for k in range(2,8):
  pal[:,k]=np.where(high,((8-k)*b[:,0]+(k-1)*b[:,1])//7,((6-k)*b[:,0]+(k-1)*b[:,1])//5 if k<6 else (0 if k==6 else 255))
 end=b[:,8:12].reshape(-1,2,2);v=end[:,:,0]+256*end[:,:,1];r=v>>11;g=(v>>5)&63;bl=v&31;rgb=np.stack(((r<<3)|(r>>2),(g<<2)|(g>>4),(bl<<3)|(bl>>2)),2);colors=np.concatenate((rgb,((2*rgb[:,0]+rgb[:,1])//3)[:,None],((rgb[:,0]+2*rgb[:,1])//3)[:,None]),1)
 ac=sum(b[:,2+j]<<(8*j) for j in range(6));cc=sum(b[:,12+j]<<(8*j) for j in range(4));pixels=np.empty((count,16,4),np.uint8);ix=np.arange(count)
 for k in range(16):pixels[:,k,:3]=colors[ix,(cc>>(2*k))&3];pixels[:,k,3]=pal[ix,(ac>>(3*k))&7]
 return pixels.reshape(h//4,w//4,4,4,4).transpose(0,2,1,3,4).reshape(h,w,4)
# c0 <= c1 must still give opaque fourth color for BC3.
v=bytes([255,0])+bytes(6)+struct.pack('<HHI',0,65535,0xffffffff);vd=decode(v,4,4);ck(np.all(vd[:,:,:3]==170) and np.all(vd[:,:,3]==255),'BC3 four-color vector')
spec=js(P/'adopted_spec.json');sel=js(P/'selection.json')
ck(H((P/'final_hashes.json').read_bytes())=='2d5b20190f2c1fdbd9e813e1f3d9202cce4667738cd6989390b9fbaabf1d995f','frozen packet')
inputs={P/k:v for k,v in js(P/'final_hashes.json').items()}; inputs[P/'final_hashes.json']=H((P/'final_hashes.json').read_bytes());inputs.update({R/k:v for k,v in sel['pins'].items()});inputs[Path(sel['font']['path'])]=sel['font']['sha256']
for p,h in inputs.items():ck(H(p.read_bytes())==h,'input pin '+str(p))
base=spec['current_baseline'];bt=(R/base['txd']).read_bytes();bj=(R/base['jam']).read_bytes();ft=(C/'global_en.txd').read_bytes();fj=(C/'global_en.group').read_bytes()
ck(H(bt)==base['txd_sha256'] and H(bj)==base['jam_sha256'],'baseline pins');ck(H(ft)=='e1af0b257281bf2c435e319949f6644c8ee232914c340e3f8aa9c1e0e79c6159','TXD pin');ck(H(fj)=='de612a31057a82028bc101cfb926b0eaa0b34c05f63206ed7e0f4e16e6c24c69','group pin')
bn=txd(bt);ck(txd(ft)==bn,'TXD structure');bm=jam(bj);ck(jam(fj)==bm,'JAM structure');a,z=bm['global_en.txd'];ck(bj[a:z]==bt and fj[a:z]==ft and bj[:a]==fj[:a] and bj[z:]==fj[z:],'container nonmember exact')
scope=set(sel['assets']);ck(scope==set(spec['scope'])=={'hud_last_combo','hud_too_slow','hud_wrong_button','hud_pts','hud_kill','hud_super_kill'},'exact six scope')
words={}
for p in ['hud_combo_life_authored_001.json','hud_ko_kill_authored_001.json']:words.update({e['texture_name']:e['draft_text'] for e in js(R/'workspace/text/translation'/p)['entries']})
cm=TTFont(sel['font']['path']).getBestCmap();protected=np.ones(len(bt),bool);allowed={};actual=[];rows=[];views=[]
def art(n,rec,size,rect):
 text=words[n].replace(' ','\n',1) if n in ['hud_last_combo','hud_too_slow','hud_wrong_button'] else words[n]
 ck(rec['literal']==words[n] and rec['layout_text']==text,'wording/layout')
 pt=11 if n=='hud_last_combo' else 24;font=ImageFont.truetype(sel['font']['path'],pt,layout_engine=ImageFont.Layout.BASIC);lines=[]
 for line in text.split('\n'):
  bb=font.getbbox(line);im=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),line,font=font,fill=255);lines.append(im.crop(im.getbbox()))
 w=max(x.width for x in lines)+2;h=sum(x.height for x in lines)+2*(len(lines)-1)+2;fill=Image.new('L',(w,h));y=1
 for im in lines:fill.paste(im,((w-im.width)//2,y));y+=im.height+2
 glyph=Image.new('RGBA',(w,h));glyph.putalpha(fill.filter(ImageFilter.MaxFilter(3)));pal=[(255,100,103),(245,53,51),(190,35,37)] if n=='hud_last_combo' else [(255,244,90),(255,218,0),(227,158,0)] if n in ['hud_too_slow','hud_wrong_button','hud_super_kill'] else [(255,255,255),(255,255,221),(246,240,185)]
 color=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(color)
 for y in range(h):
  t=y/max(1,h-1)*2;k=min(1,int(t));f=t-k;rgb=tuple(round(pal[k][i]*(1-f)+pal[k+1][i]*f) for i in range(3));dr.line((0,y,w,y),fill=(*rgb,255))
 color.putalpha(fill);glyph.alpha_composite(color);out=Image.new('RGBA',size);out.paste(glyph,((rect[0]+rect[2]-w)//2,(rect[1]+rect[3]-h)//2));return out
for n,(s,e) in bn.items():
 if n not in scope:ck(bt[s:e]==ft[s:e],'sibling '+n);continue
 w,h=struct.unpack_from('<HH',bt,s+80);ck(e-s==92+w*h and struct.unpack_from('<IHHHHBBBBI',bt,s+72)==(1280,1,0,w,h,32,1,4,15,w*h),'native format')
 old=decode(bt[s+92:e],w,h);new=decode(ft[s+92:e],w,h);sp=next(x for x in spec['english'] if x['name']==n);bbox=Image.fromarray(old).getchannel('A').getbbox();rect=[bbox[0]//4*4,bbox[1]//4*4,math.ceil(bbox[2]/4)*4,math.ceil(bbox[3]/4)*4];ck(rect==sp['proposed_edit']['rectangle_half_open'],'independent source envelope');l,u,r,d=rect
 blocks={yy*(w//4)+xx for yy in range(u//4,d//4) for xx in range(l//4,r//4)};ck(blocks==set(sp['proposed_edit']['editable_native_block_indices']),'block allowlist');allowed[n]=(s,e,w,h,rect,blocks)
 for k in blocks:protected[s+92+16*k:s+108+16*k]=False
 for k in range(w*h//16):
  off=s+92+k*16
  if bt[off:off+16]!=ft[off:off+16]:ck(k in blocks,'protected block');actual.append((n,k,off))
 rec=sel['assets'][n];ck(all(cm.get(ord(c))==sel['font']['glyphs'][c]['glyph_name'] for c in rec['literal']),'glyph repertoire');im=art(n,rec,(w,h),rect);ck(im.tobytes()==Image.open(R/rec['path']).tobytes(),'independent art exact')
 outside=np.ones((h,w),bool);outside[u:d,l:r]=False;clean=old.copy();clean[u:d,l:r]=0;prepared=clean.copy();prepared[u:d,l:r]=np.array(im)[u:d,l:r];ck(H(clean.tobytes())==sp['proposed_edit']['clean_reference_rgba_sha256'] and H(prepared.tobytes())==rec['composite_rgba_sha256'],'clean/composite identity')
 ck(np.array_equal(new[outside],old[outside]),'hidden RGBA preserved');ck(np.array_equal(new[:,:,3]>0,prepared[:,:,3]>0),'alpha support');ck(np.all(new[:,:,3][prepared[:,:,3]==255]==255),'opaque preservation')
 ae=int(np.abs(new[:,:,3].astype(int)-prepared[:,:,3].astype(int)).max());ck(ae==(19 if n=='hud_last_combo' else 0),'alpha discrepancy bound')
 pil=np.array(Image.frombytes('RGBA',(w,h),ft[s+92:e],'bcn',(3,'DXT5')));delta=int(np.abs(pil.astype(int)-new.astype(int)).max());ck(delta<=1,'independent Pillow agreement');ck((C/(n+'.native')).read_bytes()==ft[s:e] and (C/(n+'.bc3')).read_bytes()==ft[s+92:e],'sidecar identity');Image.fromarray(new).save(O/(n+'_decoded.png'))
 mae=float(np.abs(new[:,:,:3].astype(float)*new[:,:,3,None]/255-prepared[:,:,:3].astype(float)*prepared[:,:,3,None]/255).mean());rows.append(dict(name=n,literal=rec['literal'],art_exact=True,alpha_max_error=ae,pillow_max_delta=delta,premultiplied_rgb_mae=mae,protected_RGBA_exact=True));views.append((n,Image.fromarray(new),rec['recipe']['views']))
ck(np.array_equal(np.frombuffer(bt,np.uint8)[protected],np.frombuffer(ft,np.uint8)[protected]),'all nonallowlisted bytes exact');ck(len(actual)==1575 and sum(x!=y for x,y in zip(bt,ft))==20859,'change cardinality')
plan=js(C/'write_plan.json');actualset=set(actual)
def ledger_check(writes):
 seen=set();buf=bytearray(ft)
 for wr in writes:
  key=(wr['writer'],wr['block'],wr['txd_offset']);ck(key in actualset and key not in seen,'writer overlap/scope');seen.add(key);o=wr['txd_offset'];before=bytes.fromhex(wr['before_hex']);after=bytes.fromhex(wr['after_hex']);ck(before==bt[o:o+16] and after==ft[o:o+16] and H(before)==wr['before_sha256'] and H(after)==wr['after_sha256'] and wr['jam_offset']==a+o and wr['size']==16,'ledger source/destination');buf[o:o+16]=before
 ck(seen==actualset and bytes(buf)==bt and fj[:a]+bytes(buf)+fj[z:]==bj,'inverse/full coverage')
ledger_check(plan['writes']);ck((P/'noop_001/global_en.txd').read_bytes()==bt and (P/'noop_001/global_en.group').read_bytes()==bj,'no-op exact')
negative=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError,IndexError,struct.error):negative.append(label);return
 raise ValueError('accepted mutation '+label)
for n,(s,e) in bn.items():
 mut=bytearray(ft);mut[s]^=1;reject('sibling/header '+n,lambda m=mut:ck(np.array_equal(np.frombuffer(m,np.uint8)[protected],np.frombuffer(bt,np.uint8)[protected]),'protection'))
for label,key,value in [('wrong writer','writer','hud_ko'),('stale source','before_hex','00'*16),('wrong offset','txd_offset',0),('JAM offset','jam_offset',0),('changed output','after_hex','00'*16)]:
 mut=copy.deepcopy(plan['writes']);mut[0][key]=value;reject(label,lambda m=mut:ledger_check(m))
reject('duplicated writer',lambda:ledger_check(plan['writes']+[plan['writes'][0]]));reject('missing writer',lambda:ledger_check(plan['writes'][1:]));reject('TXD truncation',lambda:txd(ft[:-1]));reject('JAM truncation',lambda:jam(fj[:-1]));reject('no-op impersonation',lambda:ck(H(bt)==H(ft),'candidate identity'))
for n,(s,e,w,h,rect,blocks) in allowed.items():
 outside=set(range(w*h//16))-blocks
 if outside:
  mut=bytearray(ft);mut[s+92+min(outside)*16]^=1;reject('protected block '+n,lambda m=mut:ck(np.array_equal(np.frombuffer(m,np.uint8)[protected],np.frombuffer(bt,np.uint8)[protected]),'protected'))
 rec=sel['assets'][n];reject('wrong wording '+n,lambda:ck(rec['literal']+'!'==words[n],'literal'))
for label,off in [('JAM table',556),('JAM end padding',len(fj)-1)]:
 mut=bytearray(fj);mut[off]^=1;reject(label,lambda m=mut:ck(m[:a]==bj[:a] and m[z:]==bj[z:],'other bytes'))
# New diagnostic sheets from reread independently decoded persisted payloads.
for mode in ['native','consumer','stress','terminal']:
 sheet=Image.new('RGB',(1650,6*125),(185,185,185));dr=ImageDraw.Draw(sheet)
 for i,(n,im,v) in enumerate(views):
  size=im.size if mode=='native' else v['diagnostic75'] if mode=='stress' else v.get('terminal99',v.get('actual',v.get('actual22',v.get('style0_trough')))) if mode=='terminal' else v.get('actual',v.get('actual22',v.get('style0_trough')))
  dr.text((4,i*125+4),n+' '+str(size)+' '+mode+' CPU diagnostic; no runtime/readability approval',fill='black')
  for j,bg in enumerate([24,112,235]):
   tile=Image.alpha_composite(Image.new('RGBA',im.size,(bg,bg,bg,255)),im).resize(size,Image.Resampling.BILINEAR);sheet.paste(tile.convert('RGB'),(5+550*j,i*125+28))
 sheet.save(O/(mode+'_review.png'))
for p,h in inputs.items():ck(H(p.read_bytes())==h,'after pin '+str(p))
put('evidence.json',dict(status='PASS static development checks; visual inspection pending',counts=dict(textures=73,selected=6,unchanged_siblings=67,JAM_members=58,changed_blocks=1575,changed_bytes=20859),txd_sha256=H(ft),group_sha256=H(fj),inverse009_exact=True,art_decoder_independent=True,rows=rows,negative_controls=negative,frozen_before_after={str(p):h for p,h in inputs.items()},runtime='NOT_RUN',human_approval='PENDING'))
print('PASS',len(negative),'negative controls;',len(inputs),'input pins')
