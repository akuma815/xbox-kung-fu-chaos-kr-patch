"""Independent static readback. Does not import candidate builders."""
from pathlib import Path
import hashlib,json,struct,math,bisect,io,subprocess,sys,time
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]
O=R/'work/font_expanded_candidates_002'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def js(p):return json.loads(p.read_text(encoding='utf8'))
def need(x,msg):
 if not x:raise AssertionError(msg)
def recs(b):
 n=struct.unpack_from('<I',b,24)[0];need(len(b)==28+24*n,'ABC length');return [b[28+i*24:52+i*24] for i in range(n)]
def cp(b):return struct.unpack_from('<H',b,22)[0]
def f(b,i):return struct.unpack_from('<f',b,i)[0]
def snap(ps):return {str(p.relative_to(R)).replace('\\','/'):{'sha256':digest(p),'size':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for p in ps}
v=js(O/'verification.json');d=js(R/'work/analysis/ui_font_requirements_006.json')
need(digest(O/'verification.json')=='da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79','report identity')
need(v['candidate_version']=='expanded_002' and v['draft_entries']==170 and v['status']=='STATIC_ONLY_UNAPPROVED_ENGINEERING_CANDIDATE','report version and policy')
need(digest(R/'work/analysis/ui_font_requirements_006.json')=='490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74','demand identity')
need(d['unique_draft_count']==len(d['entries'])==170 and len({x['id'] for x in d['entries']})==170,'scope')
identities={}
for group in ('inputs','builder_hashes','dependency_hashes'):
 for p,h in v[group].items():
  q=Path(p);q=q if q.is_absolute() else R/q
  need(digest(q)==h,'identity '+p);identities[str(q)]=h
for p,h in d['source_hashes'].items():need(digest(R/p)==(h['sha256'] if isinstance(h,dict) else h),'demand source '+p)
for e in d['entries']:need(digest(R/e['draft_path'])==e['draft_sha256'],'draft identity')
for p,h in v['payload_hashes'].items():need(digest(O/p)==h,'payload '+p)
need(sorted(str(p.relative_to(O)).replace('\\','/') for p in O.rglob('*') if p.is_file())==v['expected_writes'],'output inventory')
# This fixed inventory was captured before candidate002 build, not after it.
preservation_file=R/'qa/logs/expanded_font_candidates_002_preservation_before.json'
before=js(preservation_file)
protected_paths=[R/p for p in before]
need(before==snap(protected_paths),'pre-build protected inventory changed')
need(digest(R/'original/ Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'.replace('/ ','/'))=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','immutable original ISO')
for version in ('001','002','003'):
 manifest=js(R/f'build/poc_menu_{version}/verification.json')
 need(digest(R/f'build/poc_menu_{version}/KungFuChaos_UI63_Dev_{version}.iso')==manifest['output_sha256'],'historical UI63 ISO '+version)
need(digest(R/'build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso')=='193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd','historical glyph PoC ISO')
fontpath=Path(v['font']['path']);need(digest(fontpath)=='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f','font identity')
with TTFont(fontpath) as tt:
 cmap=tt.getBestCmap();license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
 need(hashlib.sha256(license_text.encode()).hexdigest()==v['font']['license_metadata_sha256'],'license metadata')
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
# Independently traverse the dictionary's RenderWare chunk stream, not builder offsets.
def chunks(buf,start,end):
 while start<end:
  typ,n,ver=struct.unpack_from('<III',buf,start);need(start+12+n<=end,'chunk bounds');yield typ,start,n;start+=12+n
 need(start==end,'chunk endpoint')
need(struct.unpack_from('<I',txd)[0]==22,'dictionary type')
natives={}
for typ,pos,n in chunks(txd,12,len(txd)):
 if typ==21:natives[txd[pos+32:pos+64].split(b'\0')[0].decode()]=txd[pos:pos+12+n]
families={}
for family,oh,nh,metric,cw,ch,size,added in [('ornate',512,1024,31,28,36,24,143),('simple',256,1024,23,20,28,16,261),('system',256,512,26,20,28,16,78)]:
 src=(R/f'extracted/jam/global_en/fe_font_{family}.abc').read_bytes();out=(O/family/f'fe_font_{family}.abc').read_bytes();old=recs(src);new=recs(out)
 need(len(old)==225 and [cp(x) for x in old[1:]]==list(range(32,256)),'original repertoire')
 need(struct.unpack_from('<III',out,4)==(metric,512,nh),'ABC geometry')
 codes=[cp(x) for x in new[1:]];need(codes==sorted(set(codes)),'ordered search')
 required={int(x[2:],16) for x in d['per_font_requirements']['FONT_'+family.upper()]['demand']['codepoints']}
 need(required==set(map(ord,d['per_font_requirements']['FONT_'+family.upper()]['demand']['characters'])),'demand chars')
 extra=required-set(range(32,256));need(len(extra)==added and set(codes)==set(range(32,256))|extra,'exact repertoire')
 header=bytearray(src[:28]);header[12:16]=struct.pack('<I',nh);header[22:24]=struct.pack('<H',max(codes));header[24:28]=struct.pack('<I',len(new));need(out[:28]==header,'header allowlist')
 prior=recs((R/f'work/font_expanded_candidates_001/{family}/fe_font_{family}.abc').read_bytes())
 delta=set(codes)-set(cp(r) for r in prior[1:]);need(len(delta)=={'ornate':14,'simple':16,'system':0}[family],'version delta')
 need(delta==set(int(c[2:],16) for c in d['per_font_requirements']['FONT_'+family.upper()]['missing_from_current']['codepoints']),'delta demand')
 if family=='system':
  for name in v['families'][family]['outputs']:need((O/family/name).read_bytes()==(R/'work/font_expanded_candidates_001'/family/name).read_bytes(),'SYSTEM byte identity')
 nsrc=natives['fe_font_'+family];native=(O/family/f'fe_font_{family}.native_texture.bin').read_bytes();pixels=(O/family/'atlas.bc3').read_bytes()
 need(len(pixels)==512*nh and len(native)==len(pixels)+128,'native sizes')
 need(struct.unpack_from('<IHHHHBBBBI',native,96)==(1280,1,0,512,nh,32,1,4,15,len(pixels)),'native format')
 expect=bytearray(nsrc[:116]);struct.pack_into('<I',expect,4,len(pixels)+116);struct.pack_into('<I',expect,16,len(pixels)+92);struct.pack_into('<H',expect,106,nh);struct.pack_into('<I',expect,112,len(pixels))
 need(native[:116]==expect and native[-12:]==nsrc[-12:] and native[116:-12]==pixels,'native exact changes')
 need(pixels[:512*oh]==nsrc[116:-12],'BC3 original blocks')
 im=Image.frombytes('RGBA',(512,nh),pixels,'bcn',3);orig=Image.frombytes('RGBA',(512,oh),nsrc[116:-12],'bcn',3)
 need(im.crop((0,0,512,oh)).tobytes()==orig.tobytes(),'upper pixels');need(Image.open(O/family/'atlas_preview.png').convert('RGBA').tobytes()==im.tobytes(),'preview')
 cropdiff=[];endpoints=[];maxsupport=0
 for i,(a,b) in enumerate(zip(old,new)):
  expect=bytearray(a)
  for off in (4,12):
   struct.pack_into('<f',expect,off,f(a,off)*oh/nh)
   need(f(a,off)*oh==f(b,off)*nh and struct.pack('<f',f(a,off)*oh)==struct.pack('<f',f(b,off)*nh),'exact H V')
   endpoints.append({'record':i,'offset':off,'old_hex':a[off:off+4].hex(),'new_hex':b[off:off+4].hex(),'texel':f(a,off)*oh})
  need(bytes(expect)==b,'old record byte allowlist')
  if [round(f(a,x)*(oh-1)) for x in (4,12)]!=[round(f(b,x)*(nh-1)) for x in (4,12)]:cropdiff.append(i)
  for k in range(33):
   t=k/32;need(oh*((1-t)*f(a,4)+t*f(a,12))==nh*((1-t)*f(b,4)+t*f(b,12)),'affine interpolation')
  low=max(0,math.floor(min(f(a,4),f(a,12))*oh-.5));high=max(0,math.floor(max(f(a,4),f(a,12))*oh-.5)+1)
  need(high<oh and im.crop((0,low,512,high+1)).tobytes()==orig.crop((0,low,512,high+1)).tobytes(),'linear support');maxsupport=max(maxsupport,high)
 need(len(cropdiff)==(47 if family=='simple' else 0),'diagnostic count')
 lookup_hits=0;explicit_codes=set(codes)
 for c in range(65536):
  lo,hi=1,len(new)-1;result=new[0]
  while lo<=hi:
   m=(lo+hi)//2
   if cp(new[m])==c:result=new[m];break
   if c<cp(new[m]):hi=m-1
   else:lo=m+1
  idx=bisect.bisect_left(codes,c);expected=new[idx+1] if idx<len(codes) and codes[idx]==c else new[0]
  need(result==expected,'lookup');lookup_hits+=c in explicit_codes
 font=ImageFont.truetype(str(fontpath),size);maps=js(O/family/'glyph_map.json');need([x['codepoint'] for x in maps]==sorted(extra),'glyph mapping')
 glyphchecks=[]
 for i,(r,m) in enumerate(zip(new[225:],maps)):
  c=cp(r);need(c in cmap and cmap[c]!='.notdef' and c==m['codepoint'],'cmap actual coverage')
  x=(i%(512//cw))*cw;y=oh+(i//(512//cw))*ch;sh=metric+2
  need(m['allocation']==[x,y,cw,ch] and m['sample']==[x,y,cw,sh],'allocation')
  expected=struct.pack('<4f3hH',x/511,y/(nh-1),(x+cw-1)/511,(y+sh-1)/(nh-1),0,cw-2,cw-2,c)
  need(r==expected,'new record profile')
  # Oversized raster catches ink that would have been clipped by a small tile.
  canvas=Image.new('RGBA',(cw*3,ch*3));ImageDraw.Draw(canvas).text((cw+2,ch+5),chr(c),font=font,fill='white')
  bb=canvas.getchannel('A').getbbox();box=[bb[0]-cw,bb[1]-ch,bb[2]-cw,bb[3]-ch]
  need(box==m['ink_bbox'] and 0<box[0]<box[2]<cw and 0<box[1]<box[3]<sh,'unclipped full glyph')
  db=im.crop((x,y,x+cw,y+sh)).getchannel('A').getbbox();need(db is not None and list(db)==box,'decoded nonempty and preserved ink bounds');need(im.crop((x,y+sh,x+cw,y+ch)).getchannel('A').getbbox() is None,'no ink below sample')
  glyphchecks.append({'codepoint':c,'ink_bbox':box,'decoded_bbox':db})
 families[family]={'additional_vs_001':sorted(delta),'additional_count_vs_001':len(delta),'records':len(new),'original_records':225,'added':added,'hangul':sum(0xac00<=c<=0xd7a3 for c in extra),'other_additions':[c for c in extra if not 0xac00<=c<=0xd7a3],'atlas':[512,nh],'native_bytes':len(native),'abc_bytes':len(out),'capacity':(512//cw)*((nh-oh)//ch),'lookup_inputs':65536,'explicit_hits':lookup_hits,'fallback_inputs':65536-lookup_hits,'demand_missing':[],'rounded_crop_difference_indices':cropdiff,'linear_support_max':maxsupport,'affine_checks':225*33,'endpoint_checks':endpoints,'new_glyph_checks':glyphchecks}
print('Independent artifact checks passed',flush=True)
testfiles=sorted(list((R/'workspace/tests').glob('test_*.py'))+list((R/'tests').glob('test_*.py')));testbefore=snap(testfiles);tests={}
for name,root in [('workspace','workspace/tests'),('root','tests')]:
 run=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',root,'-p','test_*.py','-v'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 log=R/f'qa/logs/expanded_font_independent_002_{name}_tests.log';log.write_bytes(run.stdout);text=run.stdout.decode('utf8',errors='replace')
 import re
 count=int(re.search(r'Ran (\d+) tests?',text).group(1));need(run.returncode==0,'test failure '+name)
 lines=[x for x in text.splitlines() if re.search(r'\.\.\. (ok|skipped|FAIL|ERROR)',x)]
 tests[name]={'count':count,'exit':run.returncode,'skipped':len([x for x in lines if '... skipped' in x]),'test_results':lines,'log_sha256':digest(log)}
 need(len(lines)==count,'test enumeration')
need(testbefore==snap(testfiles),'test inventory stable');need(before==snap(protected_paths),'protected inventory changed')
for p,h in identities.items():need(digest(Path(p))==h,'final input identity')
report={'status':'STATIC_PASS_WITH_LIMITS','runtime':'NOT_RUN','design_approved':False,'distribution_eligible':False,'verification_sha256':digest(O/'verification.json'),'demand_sha256':digest(R/'work/analysis/ui_font_requirements_006.json'),'scope':170,'additional_unique_hangul':len(set(c for f in families.values() for c in f['additional_vs_001'])),'families':families,'payload_hashes':{p:digest(O/p) for p in v['payload_hashes']},'checked_identities':identities,'protected_before_after':before,'preservation_baseline_sha256':digest(preservation_file),'test_files_before_after':testbefore,'tests':tests,'tests_total':sum(x['count'] for x in tests.values()),'skipped_total':sum(x['skipped'] for x in tests.values()),'method':'Independent parser, chunk traversal, byte allowlists, float32 invariants and lookup oracle; shared Pillow decoder/font rasterizer; no builder imported. Regression suites themselves import builders.','limits':['No runtime or GPU observation','New-glyph endpoint-denominator profile and sample appearance not validated by old-glyph proof','No design approval or integration selection','No memory/loader/residency proof','Fixed170 prose demand excludes complete corpus and dynamic values; controls/icons are separate resources','Protected equality is this audit before/after, not historical no-write provenance']}
report['new_glyph_decoded_bounds_equal_raster_and_no_ink_below_sample']=sum(len(x['new_glyph_checks']) for x in families.values())
report['checker_sha256']=digest(Path(__file__))
(R/'qa/logs/expanded_font_independent_002.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS',report['tests_total'],'tests;',report['skipped_total'],'skipped; protected',len(before),flush=True)
