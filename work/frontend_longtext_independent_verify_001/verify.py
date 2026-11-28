"""Independent source-first verifier. Only writes create-only reports beside this script."""
from pathlib import Path
import json,hashlib,re,struct,sys,math,subprocess,capstone
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;PROD=ROOT/'work/frontend_longtext_candidate_001'
sys.dont_write_bytecode=True
PINS={};TESTS=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p;b=p.read_bytes();PINS[p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)]=sha(b);return b
def js(p):return json.loads(read(p))
def ck(v,m):
 if not v:raise ValueError(m)
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def parse(b):
 ck(b[:2]==b'\xff\xfe','BOM');t=b[2:].decode('utf-16le');ck(t.endswith('\r\n') and not re.search(r'(?<!\r)\n|\r(?!\n)|\x00',t),'CRLF/NUL');rows=[];off=2;templates={};style=None
 for n,s in enumerate(t[:-2].split('\r\n'),1):
  m=re.match(r'\{[^}]+\}',s);ctrl=m[0] if m else '';body=s[len(ctrl):];ck(not any(c in body for c in '{}\\<>'),'body controls')
  if ctrl:
   if re.fullmatch(r'\{t\d\}',ctrl):style=templates[int(ctrl[2])]
   else:
    m=re.fullmatch(r'\{h[lc] f([02]) s([\d.]+) r[\d.]+ +g[\d.]+ +b[\d.]+ +T(\d)\}',ctrl);ck(m is not None,'style declaration');style=(int(m[1]),f32(float(m[2])),ctrl);templates[int(m[3])]=style
  ck(style is not None,'style missing');raw=(s+'\r\n').encode('utf-16le');rows.append(dict(n=n,off=off,raw=raw,text=s,body=body,ctrl=ctrl,style=style,emitted=bool(body) or not ctrl));off+=len(raw)
 ck(off==len(b),'complete parse');return rows
def validate(b,expected):
 rows=parse(b);ck(b==expected,'exact source-first reconstruction');em=[r for r in rows if r['emitted']];ck(len(em)<=512,'512 slots');ck(all(len(r['body'].encode('utf-16le'))//2<=79 for r in em),'79 units');return rows
def mutate(label,b,expected):
 try:validate(b,expected)
 except (ValueError,KeyError,UnicodeError):TESTS.append(dict(test=label,rejected=True));return
 raise ValueError('Mutation accepted '+label)
expected_pins={'build.py':'fe4ce6770c3d67a6213f8b4cf4f079b99ac145597d9d78ecf10a76236d50df92','repro.json':'b7ffb1eddacfe12ebe00b654002af754fc9ff0213e21a2d49a7b589bc22db613','verification.json':'77725b6d21ccea989a1f50ff1da38a587ec46d2aae5d7a815c4a4a8e5a0c32bd','write_plan.json':'3d9ecc448b451d772460386d81f9d93307c9c86d20b9f290b5ddd10ab6d6e96c'}
for p,h in expected_pins.items():ck(sha(read(PROD/p))==h,'supplied producer pin '+p)
for p,h in [('work/font_candidates_005_independent_verify/acceptance.json','cb4f8664398e402d58cb6dfec5a1ea17adb6d2553099ef4ce732471111ea8bb8'),('work/text_layout_1017_005/acceptance.json','6864177759371c3ea2cb6c9c5cd1f64a3648f4939bae9378fc0e9797fdc4e33e')]:ck(sha(read(p))==h,'supplied acceptance '+p)
for p,h in js(PROD/'frozen_pins.json').items():ck(sha(read(p))==h,'producer frozen input '+p)
fa=js('work/font_candidates_005_independent_verify/acceptance.json')
for p,h in fa['code_and_input_pins'].items():ck(sha(read('work/font_candidates_005_independent_verify/'+p))==h,'font accepted code/input '+p)
for p,h in js('work/font_candidates_005_independent_verify/accepted_pins.json').items():ck(sha(read(p))==h,'accepted font pin '+p)
for p,h in js('work/text_layout_1017_005/acceptance.json')['files'].items():ck(sha(read('work/text_layout_1017_005/'+p))==h,'layout accepted file '+p)
# Independently decode BC3 alpha, parse ABC records, and derive conservative ink support.
fonts={}
for family in ['simple','ornate']:
 prefix='work/'+family+'_expanded_candidate_005/assets/';abc=read(prefix+'fe_font_'+family+'.abc');bc=read(prefix+'atlas.bc3');h=struct.unpack_from('<7I',abc);_,height,w,ht,_,_,count=h;ck(len(abc)==28+24*count,'ABC extent');ck(len(bc)==w*ht,'BC3 extent')
 alpha=bytearray(w*ht)
 for by in range(ht//4):
  for bx in range(w//4):
   off=(by*(w//4)+bx)*16;a,b=bc[off:off+2];ix=int.from_bytes(bc[off+2:off+8],'little');table=[a,b]+([( (7-i)*a+i*b)//7 for i in range(1,7)] if a>b else [((5-i)*a+i*b)//5 for i in range(1,5)]+[0,255])
   for k in range(16):alpha[(by*4+k//4)*w+bx*4+k%4]=table[(ix>>(3*k))&7]
 im=Image.frombytes('L',(w,ht),bytes(alpha));glyph={}
 for i in range(1,count):
  u,v,u1,v1,left,bw,advance,cp=struct.unpack_from('<4fhhhH',abc,28+24*i);ck(cp not in glyph,'duplicate ABC code');x0,y0,x1,y1=u*w,v*ht,u1*w,v1*ht;crop=(max(0,math.floor(x0-.5)),max(0,math.floor(y0-.5)),min(w,math.ceil(x1+.5)),min(ht,math.ceil(y1+.5)));box=im.crop(crop).getbbox()
  if box:
   a,b,c,d=box;a+=crop[0];c+=crop[0];b+=crop[1];d+=crop[1];box=[max(0,(a-.5-x0)/(x1-x0))*bw,max(0,(b-.5-y0)/(y1-y0))*height,min(1,(c+.5-x0)/(x1-x0))*bw,min(1,(d+.5-y0)/(y1-y0))*height]
  glyph[cp]=(left,advance,box)
 fonts[0 if family=='ornate' else 2]=(height,glyph)
def measure(rows,width,spacing):
 result=[];y=0.
 for r in rows:
  if not r['emitted']:continue
  family,s,_=r['style'];height,g=fonts[family];pen=0.;boxes=[]
  for c in r['body']:
   ck(ord(c) in g,'missing accepted glyph '+str(ord(c)));left,advance,box=g[ord(c)];pen=f32(pen+f32(left*s))
   if box:boxes.append([box[0]*s+pen,box[1]*s,box[2]*s+pen,box[3]*s])
   pen=f32(pen+f32(advance*s))
  ck(pen<=width,'horizontal width');ink=None
  if boxes:
   x=(width-pen)/2 if width==490 else 0;dy=y+(20*s-height*s)/2;ink=[min(b[0] for b in boxes)+x,min(b[1] for b in boxes)+dy,max(b[2] for b in boxes)+x+1.5,max(b[3] for b in boxes)+dy+1.5]
  result.append(dict(line=r['n'],width=pen,y=y,ink=ink));y=f32(y+f32(20*s+spacing))
 pairs=[(a,b) for a,b in zip(result,result[1:]) if a['ink'] and b['ink']];gaps=[b['ink'][1]-a['ink'][3] for a,b in pairs];overlaps=[(a['line'],b['line']) for a,b in pairs if max(a['ink'][0],b['ink'][0])<min(a['ink'][2],b['ink'][2]) and max(a['ink'][1],b['ink'][1])<min(a['ink'][3],b['ink'][3])]
 return dict(rows=result,total_advance=y,max_scroll=y-480,minimum_gap=min(gaps) if gaps else None,overlaps=overlaps)
cat=js('workspace/text/reports/biography_worklist_001.json');plan=js(cat['conditional_layout_plan']);ck(sha(read(cat['conditional_layout_plan']))==cat['conditional_layout_plan_sha256'],'catalog plan identity');consumer=js('work/analysis/character_bio_consumer_001.json');units=[];bios=[];expected_outputs={}
for profile,b in zip(cat['profiles'],plan['biographies']):
 ck(profile['actor']==b['name'] and profile['draft_path']==b['draft_path'],'current profile');d=js(b['draft_path']);ck(sha(read(b['draft_path']))==profile['draft_sha256']==plan['inputs'][b['draft_path']],'current wording');src=read('extracted/jam/front_end_en/'+b['source_asset']);sr=parse(src);byoff={r['off']:r for r in sr};entries={};covered=set();pr={r['proposal_row_id']:r for r in b['proposed_rows']};ck(len(pr)==len(b['proposed_rows']),'unique planned rows');used=[]
 for e,p in zip(d['entries'],b['entries']):
  ck(e['wording_id']==p['wording_id'] and e['draft_prose']==p['draft_prose'],'exact current prose');ck(e['original_row_ids']==p['original_row_ids'],'source mapping');offs=[int(k.split('@')[-1],16) for k in e['original_row_ids']];original=[byoff[o] for o in offs];ck(sha(b''.join(r['raw'] for r in original))==e['source_raw_sha256'],'source unit raw bytes');ck([r['n'] for r in original]==list(range(original[0]['n'],original[-1]['n']+1)),'source contiguous');ck(not covered.intersection(offs),'source overlap');covered.update(offs);selected=[pr[k] for k in p['proposed_row_ids']];used+=p['proposed_row_ids'];ck(''.join(r['text'] for r in selected)==e['draft_prose'],'no dropped duplicated prose');ck(original[0]['ctrl'] and all(not r['ctrl'] for r in original[1:]),'source unit controls');pos=0
  for j,r in enumerate(selected):
   count=len(r['text'].encode('utf-16le'))//2;ck(r['prose_span_utf16']==[pos,pos+count],'UTF16 slice');pos+=count;ck(r['prefix_token']==(original[0]['ctrl'] if j==0 else None),'exact prefix placement');ck(r['style']['font']==original[0]['style'][0] and r['style']['scale']==original[0]['style'][1],'persistent source style');ck(j==len(selected)-1 or r['text'].endswith(' '),'existing space boundary')
  entries[offs[0]]=(offs,selected);units.append(dict(wording_id=e['wording_id'],prose_sha256=sha(e['draft_prose'].encode()),source_sha256=e['source_raw_sha256'],target_rows=p['proposed_row_ids']))
 ck(len(d['entries'])==len(b['entries']),'unit count');ck(covered=={r['off'] for r in sr[3:] if r['body']},'all source prose covered');ck(len(used)==len(set(used)),'no duplicate output units');expected=bytearray(b'\xff\xfe');expected_order=[]
 for r in sr:
  if r['off'] in entries:
   for row in entries[r['off']][1]:expected.extend(((row['prefix_token'] or '')+row['text']+'\r\n').encode('utf-16le'));expected_order.append(row['proposal_row_id'])
  elif r['off'] not in covered:
   expected.extend(r['raw'])
   if r['n']>3:
    blank=[x for x in b['proposed_rows'] if x['blank_spacer'] and x['original_row_ids']==['front_end_en/'+b['source_asset']+'@'+format(r['off'],'08x')]];ck(len(blank)==1,'blank one-to-one');expected_order.append(blank[0]['proposal_row_id'])
 ck(expected_order==[x['proposal_row_id'] for x in b['proposed_rows']],'source-driven order');expected=bytes(expected);name='assets/front_end_en/'+b['source_asset'];candidate=read(PROD/name);tr=validate(candidate,expected);ck([r['ctrl'] for r in sr if r['ctrl']]==[r['ctrl'] for r in tr if r['ctrl']],'all source controls');met=measure(tr,425,4);ck(not met['overlaps'],'biography overlap');expected_outputs[name]=sha(expected);bios.append(dict(name=b['name'],units=len(d['entries']),physical=len(tr),emitted=sum(r['emitted'] for r in tr),metrics=met))
 mutate(b['name']+' BOM',b'\x00\x00'+candidate[2:],expected);mutate(b['name']+' dropped row',candidate[:-4],expected);mutate(b['name']+' duplicated row',candidate+tr[-1]['raw'],expected);mutate(b['name']+' prose',candidate.replace(tr[5]['raw'],('X'+tr[5]['text']+'\r\n').encode('utf-16le'),1),expected);mutate(b['name']+' control',candidate.replace('{t0}'.encode('utf-16le'),'{t1}'.encode('utf-16le'),1),expected)
ck(len(units)==119 and len(bios)==9,'9 / 119')
cd=js('work/credits_package_001/draft.json');auth=js('workspace/text/translation/credits_authored_001.json');ctx=js('work/credits_context_001/context.json');src=read('extracted/jam/front_end_en/credits.inf');sr=parse(src);repls={e['line']:e for e in cd['entries']};ck(len(repls)==len(cd['entries'])==80,'credits 80 unique');ck({e['line']:e['draft_text'] for e in auth['entries']}=={n:e['draft_text'] for n,e in repls.items()},'authored exact credits');expected=bytearray(b'\xff\xfe')
for r in sr:
 if r['n'] in repls:
  e=repls[r['n']];ck(e['source_raw_hex']==r['raw'].hex() and e['source_offset']==r['off'] and e['source_text']==r['text'] and e['control']==r['ctrl'],'credits original identity');expected.extend((e['draft_text']+'\r\n').encode('utf-16le'))
 else:expected.extend(r['raw'])
expected=bytes(expected);candidate=read(PROD/'assets/front_end_en/credits.inf');tr=validate(candidate,expected);ck(len(tr)==373 and sum(r['emitted'] for r in tr)==366,'credits counts');changed=[a['n'] for a,b in zip(sr,tr) if a['raw']!=b['raw']];ck(set(changed)==set(repls),'exact 80 changes');legal=[r['line'] for r in ctx['languages']['en']['rows'] if r['classification']=='protected_legal_attribution'];ck(len(legal)==19 and all(sr[n-1]['raw']==tr[n-1]['raw'] for n in legal),'19 legal');ck(all((a['ctrl'],a['style'],a['emitted'])==(b['ctrl'],b['style'],b['emitted']) for a,b in zip(sr,tr)),'credit controls styles slots');expected_outputs['assets/front_end_en/credits.inf']=sha(expected)
for label,bad in [('BOM',b'\0\0'+candidate[2:]),('drop',candidate[:-4]),('duplicate',candidate+tr[-1]['raw']),('prose',candidate.replace(tr[21]['raw'],('X'+tr[21]['text']+'\r\n').encode('utf-16le'),1)),('legal',candidate.replace(tr[legal[0]-1]['raw'],b'X\0'+tr[legal[0]-1]['raw'],1)),('CRLF',candidate.replace(b'\r\0\n\0',b'\n\0',1))]:mutate('credits '+label,bad,expected)
# Disassemble exact XBE evidence, independently confirm immediate loader/parser chain.
xbe=read('extracted/disc/default.xbe');base=struct.unpack_from('<I',xbe,0x104)[0];n,table=struct.unpack_from('<2I',xbe,0x11c)
def at(va,size):
 for i in range(n):
  _,v,_,o,s=struct.unpack_from('<5I',xbe,table-base+i*56)
  if v<=va and va+size<=v+s:return xbe[o+va-v:o+va-v+size]
 raise ValueError('unmapped address')
for e in ctx['evidence']:
 raw=bytes.fromhex(e['bytes_hex']);ck(xbe[e['file_offset']:e['file_offset']+len(raw)]==raw,'source evidence '+e['id'])
ck(at(0x2eb0b0,12)==b'linespacing\0' and at(0x2eb118,9)==b'textfile\0','attribute names');dis=[];decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for a,size in [(0x152880,0x1e8),(0x152fb2,0x20),(0x153080,0x6c)]:dis.extend(dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in decoder.disasm(at(a,size),a))
byva={r['va']:r for r in dis}
for va,m,o in [(0x1528d1,'call','0x153080'),(0x1530d8,'call','0x152e80'),(0x152a1b,'add','ebp, 0x2288c'),(0x152fc1,'fadd','dword ptr [eax + 0x2288c]')]:ck((byva[hex(va)]['mnemonic'],byva[hex(va)]['operands'])==(m,o),'immediate load and spacing source code')
fes=read('extracted/jam/front_end_en/specialcredits.fes');ck(sha(fes)=='9174025bc7a2d0526f2812b77f83c7e51e2de54a4dfe5469f66ab6151b8980b7','source FES');ck(re.search(rb'timeout\s*=\s*[\"\']?185',fes) is not None,'timeout185');needle=b'textfile="credits.inf"';ck(fes.count(needle)==1 and b'linespacing' not in fes,'unique insertion');variants=[]
for spacing in [1,2]:
 insert=('linespacing="%d" '%spacing).encode();exp=fes.replace(needle,insert+needle);name=f'variants/spacing{spacing}/specialcredits.fes';ck(read(PROD/name)==exp,'FES sole insertion');expected_outputs[name]=sha(exp);met=measure(tr,490,spacing);ck(not met['overlaps'],'credits spacing overlap');ck(abs(met['minimum_gap']-(.052864 if spacing==1 else 1.052864))<.000001,'minimum gap');variants.append(dict(spacing=spacing,metrics=met,seconds=185,pixels_per_second=met['max_scroll']/185,adopted=False))
 for label,bad in [('after textfile',fes.replace(needle,needle+b' '+insert)),('timeout',exp.replace(b'185',b'186')),('other spacing',exp.replace(insert,b'linespacing="4" '))]:ck(bad!=exp,'FES mutation rejected');TESTS.append(dict(test=f'FES {spacing} '+label,rejected=True))
# Supplemental read-only replays; independent reconstruction above does not call producer functions.
replays=[]
for script in ['work/credits_package_replay_001/replay.py','work/frontend_longtext_candidate_001/build.py']:
 run=subprocess.run([sys.executable,'-B',str(ROOT/script),'--verify'],cwd=ROOT,capture_output=True,text=True);ck(run.returncode==0,'read-only replay '+script+' '+run.stderr);replays.append(dict(script=script,returncode=run.returncode,stdout=run.stdout))
for p,h in PINS.items():ck(sha((ROOT/p).read_bytes())==h,'input changed during verification '+p)
flags=dict(candidate_approved=False,release_candidate=False,human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False,product_layout_accepted=False)
report=dict(status='PASS_INDEPENDENT_STATIC_RECONSTRUCTION_ONLY',biographies=bios,semantic_units=units,credits=dict(physical=373,emitted=366,changed=80,unchanged=293,legal_unchanged=19,variants=variants),output_hashes=expected_outputs,mutation_tests=TESTS,replays=replays,consumer_disassembly=dis,limitations=['Independent source-first parsing/reconstruction; no semantic rewrite or new translation approval.','BC3 decoded-alpha conservative static support model only; not Xbox GPU filtering, readability or end visibility.','No integration, runtime, human presentation, product selection or release approval.'],**flags)
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
outputs={'acceptance.json':encode(report),'input_pins.json':encode(PINS),'README.md':b'Independent static source-first verification only. Run verify.py --verify for byte-exact replay. No game integration or runtime/human/product/release approval.\n'}
outputs['repro.json']=encode(dict(verifier_sha256=sha(Path(__file__).read_bytes()),outputs={p:sha(b) for p,b in outputs.items()},**flags))
for name,b in outputs.items():
 p=OUT/name
 if '--verify' in sys.argv:ck(p.read_bytes()==b,'independent report replay '+name)
 else:
  with p.open('xb') as f:f.write(b)
  ck(p.read_bytes()==b,'final write '+name)
print(json.dumps(dict(status=report['status'],bios=9,units=119,credits_changed=80,mutation_rejections=len(TESTS),variants=[dict(spacing=v['spacing'],gap=v['metrics']['minimum_gap'],extent=v['metrics']['total_advance']) for v in variants],acceptance_sha256=sha(outputs['acceptance.json']))))
