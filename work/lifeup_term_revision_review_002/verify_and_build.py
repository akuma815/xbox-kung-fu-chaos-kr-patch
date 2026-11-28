"""Independent static component review and explicitly authorized two-ID INF adapter.
No producer validators imported. --verify recomputes and compares without writes.
"""
import pathlib,json,hashlib,struct,re,math,sys,io,importlib.util
from PIL import Image,ImageFont,ImageDraw,ImageChops
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent;B='work/lifeup_added_glyph_001/'
H=lambda b:hashlib.sha256(b).hexdigest();PINS={};OUTPUTS={}
def read(p,h=None):
 p=str(p);q=pathlib.Path(p);q=q if q.is_absolute() else R/p;b=q.read_bytes();got=H(b);assert h is None or got==h,(p,h,got);assert p not in PINS or PINS[p]==got;PINS[p]=got;return b
def j(p,h=None):return json.loads(read(p,h))
def enc(o):return (json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode()
def out(p,o):OUTPUTS[p]=o if isinstance(o,bytes) else enc(o)
def module(p):
 read(p);s=importlib.util.spec_from_file_location('bounded_'+str(len(PINS)),R/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check(ok,msg):
 if not ok:raise ValueError(msg)
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def parse_abc(b):
 h=struct.unpack_from('<7I',b);assert len(b)==28+24*h[6];rows=[b[x:x+24]for x in range(28,len(b),24)];codes=[int.from_bytes(x[22:24],'little')for x in rows[1:]];assert codes==sorted(set(codes));return h,rows,{c:r for c,r in zip(codes,rows[1:])}
def lookup(rows,c):
 a,z=1,len(rows)-1
 while a<=z:
  m=(a+z)//2;v=int.from_bytes(rows[m][22:24],'little')
  if v==c:return rows[m]
  if v<c:a=m+1
  else:z=m-1
 return None
def chunks(b,a,z):
 result=[]
 while a<z:
  assert a+12<=z;k,n,v=struct.unpack_from('<III',b,a);e=a+12+n;assert e<=z;result.append((k,a,e,v));a=e
 assert a==z;return result
def native(b,fam):
 top=chunks(b,0,len(b));assert len(top)==1 and top[0][0]==21
 children=chunks(b,12,len(b));assert [x[0]for x in children]==[1,3] and children[-1][2]-children[-1][1]==12
 assert struct.unpack_from('<I',b,24)[0]==5 and b[32:64].split(b'\0')[0]==('fe_font_'+fam).encode()
 assert struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,2048,32,1,4,15,1048576)
 assert len(b)==1048704;return b[116:-12]
def decode_bc3(data):
 # Independent direct BC3 block decoder; compare entire RGBA result with Pillow.
 assert len(data)==512*2048;dst=bytearray(512*2048*4)
 for off in range(0,len(data),16):
  block=data[off:off+16];a0,a1=block[:2];ap=[a0,a1]
  if a0>a1:ap += [((7-i)*a0+i*a1)//7 for i in range(1,7)]
  else:ap += [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255]
  ab=int.from_bytes(block[2:8],'little');c0,c1,cb=struct.unpack_from('<HHI',block,8)
  def rgb(c):
   x,y,z=(c>>11)&31,(c>>5)&63,c&31;return (x*8+x//4,y*4+y//16,z*8+z//4)
  c,d=rgb(c0),rgb(c1);pal=[c,d,tuple((2*x+y)//3 for x,y in zip(c,d)),tuple((x+2*y)//3 for x,y in zip(c,d))]
  blockid=off//16;bx=blockid%128;by=blockid//128
  for row in range(4):
   scan=bytearray()
   for col in range(4):
    i=row*4+col;scan.extend((*pal[(cb>>(i*2))&3],ap[(ab>>(i*3))&7]))
   start=((by*4+row)*512+bx*4)*4;dst[start:start+16]=scan
 return bytes(dst)
def support(r):
 u,v,U,V=struct.unpack_from('<4f',r);assert all(math.isfinite(t)and 0<=t<=1 for t in (u,v,U,V))and u<U and v<V
 return (max(0,math.floor(u*512-.5)),max(0,math.floor(v*2048-.5)),min(512,math.floor(U*512-.5)+2),min(2048,math.floor(V*2048-.5)+2))
def fields(r):
 u,v,U,V,a,b,c,cp=struct.unpack('<4f3hH',r);return {'uv':[u,v,U,V],'left':a,'bitmap_width':b,'advance':c,'codepoint':cp}
def diffplan(a,b):
 runs=[];start=None
 for i in range(max(len(a),len(b))+1):
  changed=i<max(len(a),len(b))and(i>=len(a)or i>=len(b)or a[i]!=b[i])
  if changed and start is None:start=i
  if not changed and start is not None:runs.append({'offset':start,'source_hex':a[start:i].hex(),'output_hex':b[start:i].hex()});start=None
 return {'source_sha256':H(a),'output_sha256':H(b),'source_bytes':len(a),'output_bytes':len(b),'changed_bytes':sum(max(len(x['source_hex']),len(x['output_hex']))//2 for x in runs),'runs':runs}
def validate_plan(a,b,p):
 t=bytearray(a);end=0
 for x in p['runs']:
  off=x['offset'];old=bytes.fromhex(x['source_hex']);new=bytes.fromhex(x['output_hex']);assert off>=end and bytes(t[off:off+len(old)])==old;t[off:off+len(old)]=new;end=off+len(new)
 assert bytes(t)==b
 t=bytearray(b)
 for x in reversed(p['runs']):
  off=x['offset'];old=bytes.fromhex(x['source_hex']);new=bytes.fromhex(x['output_hex']);assert bytes(t[off:off+len(new)])==new;t[off:off+len(new)]=old
 assert bytes(t)==a
freeze=j(B+'PACKAGE_FREEZE.json','edb71e94f232db5c1c18d11541a39464d0597cf865a16467f501b1525792cc0b')
for p,e in freeze['files'].items():assert len(read(B+p,e['sha256']))==e['bytes']
binding=j(B+'input_binding.json');profiles=j(B+'profiles.json')
for p,h in binding['pins'].items():read(p,h)
font_bytes=read(binding['font'],binding['font_sha256']);tt=TTFont(io.BytesIO(font_bytes));cmap=tt.getBestCmap();assert cmap.get(0xc99d)not in (None,'.notdef');assert any('Open Font License'in n.toUnicode()for n in tt['name'].names if n.nameID in (13,14));tt.close()
font_reports={};font_data={};plans={};tests=[]
for family,slot in [('simple',775),('ornate',387)]:
 base=binding['bases'][family]+'/';candidate=B+'assets/'+family+'/';pr=profiles[family]
 oldabc=read(base+f'fe_font_{family}.abc');abc=read(candidate+f'fe_font_{family}.abc');oh,old,om=parse_abc(oldabc);nh,new,nm=parse_abc(abc)
 assert set(nm)-set(om)=={0xc99d}and set(om)-set(nm)==set()and old[0]==new[0]and all(nm[c]==r for c,r in om.items())
 assert len(new)==len(old)+1 and len(abc)==len(oldabc)+24 and oldabc[:24]==abc[:24]and nh[:6]==oh[:6]
 assert oh[6]==(997 if family=='simple'else 611)
 for c in range(65536):assert lookup(new,c)==nm.get(c)and (c==0xc99d or lookup(old,c)==lookup(new,c))
 x=(slot%pr['cols'])*pr['cw'];y=pr['oldh']+(slot//pr['cols'])*pr['ch'];w,h=pr['cw'],pr['ch'];cell=(x,y,x+w,y+h)
 expected=struct.pack('<4f3hH',x/511,y/2047,(x+w-1)/511,(y+pr['sh']-1)/2047,0,w-2,w-2,0xc99d);assert nm[0xc99d]==expected
 oldpix=read(base+'atlas.bc3');pix=read(candidate+'atlas.bc3');before=Image.frombytes('RGBA',(512,2048),oldpix,'bcn',3);after=Image.frombytes('RGBA',(512,2048),pix,'bcn',3)
 assert decode_bc3(oldpix)==before.tobytes() and decode_bc3(pix)==after.tobytes()
 assert before.crop(cell).getchannel('A').getbbox()is None
 # Every encoded block outside the exact new cell and every decoded outside pixel must be unchanged.
 allowed=set()
 for yy in range(y//4,(y+h)//4):
  for xx in range(x//4,(x+w)//4):allowed.update(range((yy*128+xx)*16,(yy*128+xx+1)*16))
 assert all(a==b or i in allowed for i,(a,b)in enumerate(zip(oldpix,pix)))
 delta=ImageChops.difference(before,after);delta.paste((0,0,0,0),cell);assert all(ch.getbbox()is None for ch in delta.split())
 allsupports=[]
 for r in old:
  box=support(r);assert not(box[0]<cell[2]and cell[0]<box[2]and box[1]<cell[3]and cell[1]<box[3]);assert before.crop(box).tobytes()==after.crop(box).tobytes();allsupports.append({'codepoint':fields(r)['codepoint'],'support':box,'rgba_sha256':H(before.crop(box).tobytes())})
 out(f'{family}_inherited_supports.json',allsupports)
 # Independently reproduce the adopted Galmuri raster and compression for this single glyph.
 font=ImageFont.truetype(io.BytesIO(font_bytes),pr['size']);canvas=Image.new('RGBA',(w*3,h*3),(255,255,255,0));ImageDraw.Draw(canvas).text((w+2,h+5),chr(0xc99d),font=font,fill='white');bb=canvas.getchannel('A').getbbox();assert bb
 relative=[bb[0]-w,bb[1]-h,bb[2]-w,bb[3]-h];assert 0<relative[0]<relative[2]<w and 0<relative[1]<relative[3]<pr['sh'];tile=canvas.crop((w,h,2*w,2*h));assert tile.tobytes()==read(candidate+'new_source_rasters.rgba')
 compressed=io.BytesIO();tile.save(compressed,format='DDS',pixel_format='DXT5');payload=compressed.getvalue()[128:];assert len(payload)==w*h
 for yy in range(h//4):assert pix[((y//4+yy)*128+x//4)*16:((y//4+yy)*128+x//4+w//4)*16]==payload[yy*w*4:(yy+1)*w*4]
 decoded=after.crop(cell);src_a=tile.getchannel('A').tobytes();dst_a=decoded.getchannel('A').tobytes();assert all(bool(a)==bool(b)for a,b in zip(src_a,dst_a));err=max(abs(a-b)for a,b in zip(src_a,dst_a));assert err<=64
 box=support(nm[0xc99d]);extra=after.crop(box).getchannel('A');extra.paste(0,(max(0,x-box[0]),max(0,y-box[1]),min(box[2]-box[0],x+w-box[0]),min(box[3]-box[1],y+h-box[1])));assert extra.getbbox()is None
 oldnative=read(base+f'fe_font_{family}.native_texture.bin');newnative=read(candidate+f'fe_font_{family}.native_texture.bin');assert native(oldnative,family)==oldpix and native(newnative,family)==pix and oldnative[:116]==newnative[:116]and oldnative[-12:]==newnative[-12:]
 for name,a,b in [('abc',oldabc,abc),('bc3',oldpix,pix),('native',oldnative,newnative)]:p=diffplan(a,b);validate_plan(a,b,p);plans[family+'_'+name]=p
 gm=j(base+'glyph_map.json');ngm=j(candidate+'glyph_map.json');assert ngm[:-1]==gm and len(ngm)==len(gm)+1 and ngm[-1]['slot']==slot and ngm[-1]['codepoint']==0xc99d
 font_reports[family]={'status':'PASS_INDEPENDENT_STATIC_COMPONENT','old_records':len(old),'new_records':len(new),'slot':slot,'allocation':cell,'abc_sha256':H(abc),'native_sha256':H(newnative),'native_bytes':len(newnative),'atlas_dimensions':[512,2048],'old_lookup_results_preserved':65535,'full_key_lookups_checked':65536,'old_raw_records_and_rgba_supports_preserved':len(old),'new_record':fields(expected),'alpha_mask_exact':True,'max_alpha_error':err,'new_raster_source_sha256':H(tile.tobytes()),'no_outside_cell_encoded_or_decoded_change':True,'source_font_cmap':cmap[0xc99d]}
 font_data[family]=(nh,nm,after,om)
 # Independent negative cases, never modifying an input.
 bad=bytearray(abc);bad[24]^=1
 try:parse_abc(bytes(bad));raise RuntimeError('negative accepted')
 except AssertionError:tests.append(family+': incorrect ABC count rejected')
 assert lookup(new,0xc99d)==expected and lookup(old,0xc99d)is None;tests.append(family+': missing old lookup does not fall back')
 bad=bytearray(newnative);bad[100]^=1
 try:native(bytes(bad),family);raise RuntimeError('negative accepted')
 except AssertionError:tests.append(family+': native header mutation rejected')
out('font_write_plans.json',plans)
# Rebind actual current012 archive and immutable original, never use current as construction input.
plan=j('build/poc_integrated_1010_012/expected_writes.json');iso=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
with iso.open('rb')as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4';e=plan['expected_filesystem']['global_en.group'];f.seek(e['offset']);curgroup=f.read(e['size'])
assert H(curgroup)==plan['selected_inputs']['global_en.group'][1]
def member(b,name):
 u=lambda x:struct.unpack_from('<I',b,x)[0];assert b[:4]==b'JAM1'and u(4)==4096 and u(544)==58
 for i in range(58):
  p=556+i*28;n=p+u(p+4);z=b.index(0,n,4096)
  if b[n:z].decode()==name:a=u(p+8)*2048;return b[a:a+u(p+12)]
 raise KeyError(name)
sourcegroup=read('extracted/disc/global_en.group','eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8')
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb')as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2';f.seek(230103040);assert f.read(len(sourcegroup))==sourcegroup
current=member(curgroup,'strings.inf');source=member(sourcegroup,'strings.inf');assert source==read('extracted/jam/global_en/strings.inf')
for fam in font_reports:
 assert member(curgroup,f'fe_font_{fam}.abc')==read(binding['bases'][fam]+f'/fe_font_{fam}.abc')
 oldnative=read(binding['bases'][fam]+f'/fe_font_{fam}.native_texture.bin');txd=member(curgroup,'global_en.txd');assert txd.count(oldnative)==1
# Independent strict raw record parser, preserving byte ranges and all delimiters.
def parse_inf(b):
 assert b[:2]==b'\xff\xfe';s=b[2:].decode('utf-16le');header='[strings]\r\n';assert s.startswith(header);offset=2+len(header.encode('utf-16le'));rows=[]
 for line in s[len(header):].splitlines(keepends=True):
  match=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line);assert match
  raw=line.encode('utf-16le');rows.append({'id':'global_en:'+match[1],'key':match[1],'text':match[3],'prefix':match[1]+match[2],'suffix':match[4],'line_offset':offset,'line_size':len(raw),'raw':raw});offset+=len(raw)
 assert offset==len(b)and len(rows)==1115 and len({r['id']for r in rows})==1115;return rows
sr=parse_inf(source);cr=parse_inf(current);smap={r['id']:r for r in sr};cmaprows={r['id']:r for r in cr}
audit=j('work/analysis/ui_font_requirements_018.json','a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55');catalog=j('workspace/text/reports/draft_worklist_017.json','85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8');route={e['id']:e for e in audit['entries']};sel={e['id']:e['draft_text']for e in catalog['records']if route[e['id']]['required_font_families']};assert len(sel)==1010
for e in catalog['records']:
 s=smap[e['id']];assert H(s['raw'])==e['source_line_sha256']and s['text']==e['source_text'];assert e['draft_text']==route[e['id']]['draft_text']
 if e['id']in sel:assert not route[e['id']]['unknown_route']and cmaprows[e['id']]['text']==sel[e['id']]
held=set(smap)-set(sel);assert len(held)==105 and all(cmaprows[k]['raw']==smap[k]['raw']for k in held)
draft=j('workspace/text/translation/lifeup_term_revision_draft_001.json','1732a2d90b39ca9a91f7289a72ea82c03030f6560ece71faa4bc0efbb6dc7c66');allow={'global_en:IDS_INSTRUCT_VAR_CHIKI_3','global_en:STAT_LIVES_GAINED'};assert {e['id']for e in draft['entries']}==allow
oldreview=j('work/lifeup_term_revision_review_001/review.json','0583b8bb5baaa7ed76aaf7ba2ed4a93e1b5d6f6001b1e71336729f2696802d3d');frozenreview=j('work/lifeup_term_revision_review_001/PACKAGE_FREEZE.json')
for p,h in frozenreview['files'].items():read('work/lifeup_term_revision_review_001/'+p,h['sha256'])
rows=[];override=[]
for e in draft['entries']:
 id=e['id'];old=e['previous_selected_korean'];new=e['draft_text'];assert sel[id]==old and smap[id]['text']==e['source_text']and H(smap[id]['raw'])==e['source_line_sha256']and H(cmaprows[id]['raw'])==e['previous_current_line_sha256']
 assert re.findall(r'\\.',old)==re.findall(r'\\.',new)==re.findall(r'\\.',e['source_text'])
 shape=lambda s:[(not a,len(a)-len(a.lstrip(' ')),len(a)-len(a.rstrip(' ')))for a in s.split(r'\n')];assert shape(old)==shape(new)==shape(e['source_text'])
 if id.endswith('CHIKI_3'):assert old.split(r'\n')[:-1]==new.split(r'\n')[:-1]and old.split(r'\n')[-1]=='라이프 업 보상을 모아 체력을 늘려라!'and new.split(r'\n')[-1]=='생명 증가 보상을 모아 체력을 늘려라!'
 else:assert old=='라이프 업'and new=='생명 증가'
 profile_results=[]
 for styleid in e['styles']:
  st=audit['style_evidence'][str(styleid)];fam=st['font'].removeprefix('FONT_').lower();hdr,g,atlas,oldg=font_data[fam];scale=f32(st['scale']);spacing=f32(st['line_spacing']);metrics=[];inkboxes=[]
  for n,line in enumerate(new.split(r'\n')):
   total=0;pen=0.;bounds=[]
   for c in line:
    assert ord(c)in g,'Missing glyph';rr=fields(g[ord(c)]);total+=rr['left']+rr['advance'];pen=f32(pen+f32(rr['left']*scale));box=support(g[ord(c)]);alpha=atlas.crop(box).getchannel('A');ink=alpha.getbbox()
    if ink:
     u,v,U,V=rr['uv'];x0,y0,x1,y1=u*512,v*2048,U*512,V*2048
     bb=[max(0,(ink[0]+box[0]-.5-x0)/(x1-x0))*rr['bitmap_width'],max(0,(ink[1]+box[1]-.5-y0)/(y1-y0))*hdr[1],min(1,(ink[2]+box[0]+.5-x0)/(x1-x0))*rr['bitmap_width'],min(1,(ink[3]+box[1]+.5-y0)/(y1-y0))*hdr[1]]
     bounds.append([pen+bb[0]*scale,n*hdr[1]*scale*spacing+bb[1]*scale,pen+bb[2]*scale,n*hdr[1]*scale*spacing+bb[3]*scale])
    pen=f32(pen+f32(rr['advance']*scale))
   width=f32(total*scale);oldline=old.split(r'\n')[n];oldwidth=f32(sum(fields(oldg[ord(c)])['left']+fields(oldg[ord(c)])['advance']for c in oldline)*scale);assert width==oldwidth
   union=[min(b[0]for b in bounds),min(b[1]for b in bounds),max(b[2]for b in bounds),max(b[3]for b in bounds)]if bounds else None
   metrics.append({'row':n+1,'text':line,'width':width,'old_width':oldwidth,'iterative_float32_pen':pen,'ink_support':union});inkboxes.extend(bounds)
  height=float(hdr[1])
  for _ in metrics[1:]:height=f32(height+hdr[1]*spacing)
  height=f32(height*scale);profile_results.append({'style':styleid,'family':fam,'scale':scale,'spacing':spacing,'rows':metrics,'max_width':max(r['width']for r in metrics),'height':height,'nominal_metric_delta_from_current012':0,'all_required_glyphs_exist':True,'full_widget_fit':'NOT_PROVEN','runtime':False})
 rows.append({'id':id,'old':old,'new':new,'semantic_review':'PASS_BOUNDED_DEVELOPMENT_NOT_HUMAN_APPROVAL','controls_and_paragraphs_exact':True,'profiles':profile_results})
 override.append({'id':id,'source_line_sha256':e['source_line_sha256'],'current_line_sha256':e['previous_current_line_sha256'],'old_exact_text':old,'new_exact_text':new,'state':'independently_reviewed_development_only','human_approved':False,'distribution_eligible':False})
# The adapter does not mutate the frozen generator policy; it adopts its pure source-first compositor.
adopted='work/expanded_text_resources_006/build.py';generator=module(adopted)
policy={'schema_version':1,'policy':'EXPLICIT_TWO_ID_DEVELOPMENT_OVERRIDE_002','construction_source_sha256':H(source),'catalog017_sha256':PINS['workspace/text/reports/draft_worklist_017.json'],'audit018_sha256':PINS['work/analysis/ui_font_requirements_018.json'],'draft_input_sha256':PINS['workspace/text/translation/lifeup_term_revision_draft_001.json'],'adopted_recompose_path':adopted,'adopted_recompose_sha256':PINS[adopted],'allowlist':sorted(allow),'selected_count':1010,'held_count':105,'fonts':font_reports,'entries':override,'human_approved':False,'release_candidate':False,'distribution_eligible':False,'runtime_verified':False}
out('development_overrides.json',policy)
noop,_=generator.recompose(source,sr,{});assert noop==source
baseline,_=generator.recompose(source,sr,sel);assert baseline==current
chosen=dict(sel)
for e in override:
 assert e['id']in chosen and chosen[e['id']]==e['old_exact_text'];chosen[e['id']]=e['new_exact_text']
assert len(chosen)==1010
candidate,spans=generator.recompose(source,sr,chosen)
# Second serializer, no generator import and no current-INF construction.
independent=source[:sr[0]['line_offset']]+b''.join((r['prefix']+chosen[r['id']]+r['suffix']).encode('utf-16le')if r['id']in chosen else r['raw']for r in sr)
assert candidate==independent
nr=parse_inf(candidate);nmap={r['id']:r for r in nr};changed=[r['id']for r in nr if r['raw']!=cmaprows[r['id']]['raw']];assert set(changed)==allow
assert all(nmap[id]['raw']==cmaprows[id]['raw']for id in set(smap)-allow);assert all(nmap[id]['raw']==smap[id]['raw']for id in held)
for r in nr:assert r['prefix']==smap[r['id']]['prefix']and r['suffix']==smap[r['id']]['suffix']
assert len(candidate)==len(current)
infplan=diffplan(current,candidate);validate_plan(current,candidate,infplan);sourceplan=diffplan(source,candidate);validate_plan(source,candidate,sourceplan)
out('inf_current012_delta.json',infplan);out('inf_source_first_write_plan.json',sourceplan);out('strings.inf',candidate)
# Fail-closed override validation cases against in-memory input.
def override_guard(es):
 check(len(es)==2 and {e['id']for e in es}==allow,'exact override IDs')
 for e in es:check(e['old_exact_text']==sel[e['id']]and e['source_line_sha256']==H(smap[e['id']]['raw'])and e['current_line_sha256']==H(cmaprows[e['id']]['raw']),'source/current identity')
for label,es in [('extra ID',override+override[:1]),('missing ID',override[:1]),('wrong old value',[dict(override[0],old_exact_text='x'),override[1]]),('wrong source hash',[dict(override[0],source_line_sha256='0'*64),override[1]])]:
 try:override_guard(es);raise RuntimeError('negative accepted')
 except ValueError:tests.append('INF '+label+' rejected')
override_guard(override)
# Diagnostic specimens: actual candidate atlas samples, not system-font Korean.
def draw_line(dst,text,fam,scale,x,y,color):
 hdr,g,atlas,_=font_data[fam];pen=float(x)
 for c in text:
  rr=fields(g[ord(c)]);pen+=rr['left']*scale;u,v,U,V=rr['uv'];bw=rr['bitmap_width'];gh=hdr[1]
  if bw>0:
   # Bilinear sampled UV-to-quad approximation, not Xbox GPU/Wonk rendering.
   glyph=atlas.transform((bw*4,gh*4),Image.Transform.EXTENT,(u*512,v*2048,U*512,V*2048),Image.Resampling.BILINEAR)
   mask=glyph.getchannel('A').resize((max(1,round(bw*scale)),max(1,round(gh*scale))),Image.Resampling.LANCZOS)
   dst.paste(color,(round(pen),round(y)),mask)
  pen+=rr['advance']*scale
for entry in rows:
 for pr in entry['profiles']:
  canvas=Image.new('RGB',(640,480),'#eeeeee');draw=ImageDraw.Draw(canvas);draw.text((8,8),'STATIC ACTUAL-ATLAS DIAGNOSTIC | NOT RUNTIME OR APPROVAL',fill='black');draw.text((8,24),entry['id']+' style '+str(pr['style']),fill='black')
  basey=220.8-pr['height']/2 if pr['style']in (23,26)else 120
  for line in pr['rows']:draw_line(canvas,line['text'],pr['family'],pr['scale'],320-line['width']/2,basey+(line['row']-1)*font_data[pr['family']][0][1]*pr['scale']*pr['spacing'],(30,30,30))
  bio=io.BytesIO();canvas.save(bio,format='PNG');out('specimen_style'+str(pr['style'])+'_STATIC_ONLY.png',bio.getvalue())
# Bind controls/consumer evidence used by the prior review without inventing tighter bounds.
for p in ['docs/instruction_text_consumer_001.md','work/analysis/instruction_text_consumer_001.json','work/results_statistics_context_001/context.json','work/results_statistics_context_001/value_trace/adjunct_001.json','docs/lifeup_shared_fallback_decision_001.json']:read(p)
report={'status':'PASS_STATIC_COMPONENT_REVIEW_AND_SOURCE_FIRST_DEV_INF','human_approved':False,'runtime_verified':False,'distribution_eligible':False,'current_iso_sha256':'dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4','source_iso_sha256':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','both_iso_full_hashes_fresh':True,'font_results':font_reports,'entries':rows,'inf':{'source_sha256':H(source),'baseline_sha256':H(current),'candidate_sha256':H(candidate),'bytes':len(candidate),'size_delta_from_current012':len(candidate)-len(current),'changed_byte_count_from_current012':infplan['changed_bytes'],'changed_records':changed,'other1113_raw_records_exact':True,'held105_exact_source':True,'selected1010_unchanged_count':True,'source_noop_roundtrip':True,'source_selected1010_reproduces_exact_current012':True,'adopted_compositor_equals_independent_source_serializer':True,'source_and_current_inverse_write_plans_pass':True},'negative_tests':tests,'input_pins':PINS,'limits':['Component candidates only; no dictionary/JAM/ISO integration or selection.','Full widget clipping/neighbor/animation/Wonk/shadow/overscan fit remains unproven. Static nominal dimensions exactly equal prior wording at all four consumer styles.','SIMPLE23/26 single slot:640x480 rectangle at rest[0,-19.2,640,460.8], anchor320,220.8; no wrapping or shrink. Statistics28/29 source proves font styles, not finite safe label width.','Specimens use actual decoded candidate UV samples with Pillow bilinear approximation, not Xbox execution.','The development adapter explicitly authorizes only these two individually authored overrides. Frozen original generator build policy/catalog are unchanged.']}
out('review.json',report)
for p,h in PINS.items():q=pathlib.Path(p);q=q if q.is_absolute()else R/p;assert H(q.read_bytes())==h,('input drift',p)
read(str(pathlib.Path(__file__)))
if '--verify'in sys.argv:
 for p,b in OUTPUTS.items():assert (W/p).read_bytes()==b,('output drift',p)
else:
 assert not any((W/p).exists()for p in OUTPUTS)
 for p,b in OUTPUTS.items():
  with(W/p).open('xb')as f:f.write(b)
  assert(W/p).read_bytes()==b
print(json.dumps({'status':report['status'],'inf':report['inf'],'font_changed_bytes':{k:v['changed_bytes']for k,v in plans.items()}},ensure_ascii=False))
