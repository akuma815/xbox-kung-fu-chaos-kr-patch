"""Source-only fixed-revision credits context. Writes only this new work directory.
Run: python -B work/credits_context_001/build_context.py [--verify]
"""
from pathlib import Path
import json,re,struct,hashlib,difflib,sys,collections
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
f32=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf8')
protected={}
def read(p):
 b=(ROOT/p).read_bytes();protected[p]=sha(b);return b
xbe=read('extracted/disc/default.xbe');assert sha(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',xbe,o)[0]
secs=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(a):
 s=next(s for s in secs if s[1]<=a<s[1]+s[4]);return s[3]+a-s[1]
def data(a,n):return xbe[off(a):off(a)+n]
prior=json.loads(read('work/analysis/character_bio_consumer_001.json'))
for e in prior['evidence']:assert data(int(e['va_start'],16),len(bytes.fromhex(e['bytes_hex'])))==bytes.fromhex(e['bytes_hex'])
source_raw=read('workspace/text/source/frontend_en_longtext_001.json');assert sha(source_raw)=='d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f'
source=json.loads(source_raw);asset=next(x for x in source['assets'] if x['name']=='credits.inf')
fonts={}
for n in (0,2):
 names=[]
 for table in (0x3608d0,0x3608c0):
  a=struct.unpack('<I',data(table+n*4,4))[0];names.append(xbe[off(a):].split(b'\0',1)[0].decode())
 raw=read('extracted/jam/global_en/'+names[0]);count=struct.unpack_from('<I',raw,24)[0];assert len(raw)==28+count*24
 metrics={}
 for i in range(1,count):
  bearing,width,advance,code=struct.unpack_from('<hhhH',raw,28+i*24+16);metrics[code]=dict(bearing=bearing,width=width,advance=advance)
 fonts[n]=dict(abc=names[0],texture=names[1],height=struct.unpack_from('<I',raw,4)[0],metrics=metrics)

# Editorial role vocabulary is deliberately explicit; other parentheses are proper names/affiliations.
roles={'Senior Programmer','Lead Artist','Lead Animator','Drums','Bass Guitar','Rhythm Guitar','Trumpet','Trombone','Tenor Sax','Violin','Viola','Cello','Erhu-Chinese Violin','Dizi-Chinese Flute','Guzheng-Harp & Yangqin-Dulcimer','Art Lead','Audio Lead','User Experience Lead','User Testing Lead','Test Lead','Dev Lead','Design Lead','Studio Manager','Group Program Manager','Test Manager','Lead'}
def classify(body,slot):
 if not body.strip():return 'layout_only',[],[]
 if slot==3:return 'protected_legal_attribution',[],[body]
 if slot==1 or body=='Special Thanks':return 'translatable_heading',[body],[]
 if body=='Kung Fu Chaos':return 'protected_title_name_pending_title_scope',[],[body]
 trans=[m[1] for m in re.finditer(r'\(([^()]*)\)',body) if m[1] in roles]
 if trans:
  keep=body
  for t in trans:keep=keep.replace('('+t+')','(<ROLE>)')
  return 'mixed_name_and_role',trans,[keep]
 for start,end in [('Other instruments performed by ','Bob & Barn'),('Music Mastered by ','Mike Brown at Lansdowne.')]:
  if body.startswith(start):return 'mixed_prose_and_proper_names',[start],[end]
 if body=="Criterion Software Ltd's RenderWare Platform":return 'mixed_platform_attribution',["'s",'Platform'],['Criterion Software Ltd','RenderWare']
 return 'protected_proper_name_or_location',[],[body]

def parse(raw,lang):
 assert raw[:2]==b'\xff\xfe' and len(raw)%2==0
 text=raw[2:].decode('utf-16le');assert '\x00' not in text and not re.search(r'(?<!\r)\n|\r(?!\n)',text)
 chunks=text.splitlines(keepends=True);assert ''.join(chunks)==text
 rows=[];slots={};state={};slot=None;y=0;display=0;offset=2
 for i,chunk in enumerate(chunks):
  ending='\r\n' if chunk.endswith('\r\n') else '';s=chunk[:-2] if ending else chunk
  m=re.match(r'^\{([^}]+)\}',s);control=m[0] if m else '';body=s[len(control):]
  if control:
   if re.fullmatch(r'\{t[0-6]\}',control):slot=int(control[2]);state=slots[slot].copy()
   else:
    assert re.fullmatch(r'\{hc f[02] s[0-9.]+ r[0-9.]+ +g[0-9.]+ +b[0-9.]+ +T[0-6]\}',control),control
    state={'font':int(re.search(r'f([02])',control)[1]),'scale':f32(float(re.search(r's([0-9.]+)',control)[1])),'horizontal':'center','rgb':[int(float(re.search(c+r'([0-9.]+)',control)[1])*255) for c in 'rgb']}
    slot=int(re.search(r'T([0-6])',control)[1]);slots[slot]=state.copy()
  assert not any(c in body for c in '{}\\<>')
  emitted=bool(body) or not control
  units=len(body.encode('utf-16le'))//2
  assert units<=79
  metrics=fonts[state['font']]['metrics'];missing=sorted(set(ord(c) for c in body if ord(c) not in metrics))
  width=sum(metrics[ord(c)]['bearing']+metrics[ord(c)]['advance'] for c in body if ord(c) in metrics)*state['scale']
  kind,tr,keep=classify(body,slot) if lang=='en' else ('comparison_context_only',[],[])
  row=dict(id=f'front_end_{lang}/credits.inf@{offset:08x}',line=i+1,offset=offset,size=len(chunk.encode('utf-16le')),raw_hex=chunk.encode('utf-16le').hex(),source_text=s,line_ending=ending,control=control,body=body,style_slot=slot,style=state.copy(),emitted=emitted,display_slot=display if emitted else None,utf16_units=units,y_before=y,metric_width=width,missing_glyphs=missing,within_width_490=width<=490,classification=kind,translatable_fragments=tr,protected_fragments=keep)
  rows.append(row);offset+=row['size']
  if emitted:display+=1;y=f32(y+20*state['scale'])
 assert display<=512 and offset==len(raw)
 assert b'\xff\xfe'+b''.join(bytes.fromhex(r['raw_hex']) for r in rows)==raw
 return dict(language=lang,sha256=sha(raw),size=len(raw),bom_hex='fffe',physical_rows=len(rows),display_slots=display,nonempty_display_rows=sum(bool(r['body'].strip()) for r in rows),style_slots=slots,total_extent=y,max_scroll=y-480,max_payload_units=max(r['utf16_units'] for r in rows),max_metric_width=max(r['metric_width'] for r in rows),missing_glyph_rows=[r['line'] for r in rows if r['missing_glyphs']],overflow_rows=[r['line'] for r in rows if not r['within_width_490']],rows=rows)

outputs={};languages={};fes={}
for lang in ('en','fr','de'):
 raw=read(f'extracted/jam/front_end_{lang}/credits.inf');languages[lang]=parse(raw,lang)
 container=read(f'extracted/disc/front_end_{lang}.group');positions=[m.start() for m in re.finditer(re.escape(raw),container)];assert len(positions)==1
 languages[lang]['container_offset']=positions[0];languages[lang]['container_sha256']=sha(container)
 outputs[f'credits_{lang}.source.bin']=raw
 fr=read(f'extracted/jam/front_end_{lang}/specialcredits.fes');block=re.search(rb'<SCROLLY\b[\s\S]*?</SCROLLY>',fr)[0]
 fes[lang]={'sha256':sha(fr),'raw_hex':fr.hex(),'source':fr.decode('ascii'),'scrolly_offset':fr.index(block),'attributes_in_order':re.findall(r'(\w+)="([^"]*)"',block.decode())}
assert languages['en']['sha256']==asset['sha256']
assert b'\xff\xfe'+b''.join(bytes.fromhex(r['raw_hex']) for r in asset['rows'])==outputs['credits_en.source.bin']
assert languages['en']['container_offset']==asset['container_offset']
# Contiguous nonblank groups give context, not automatic translation entry boundaries.
units=[];group=[]
for row in languages['en']['rows']:
 if row['body'].strip():group.append(row)
 elif group:
  units.append(group);group=[]
if group:units.append(group)
semantic=[dict(id=g[0]['id'],source_lines=[r['line'] for r in g],source_row_ids=[r['id'] for r in g],text='\n'.join(r['body'] for r in g),classification_counts=dict(collections.Counter(r['classification'] for r in g)),warning='Context group only. Keep each row, style, names and hard breaks. No Korean or reflow approved.') for g in units]
comparisons={}
for lang in ('fr','de'):
 a=[r['source_text'] for r in languages['en']['rows']];b=[r['source_text'] for r in languages[lang]['rows']]
 diff='\n'.join(difflib.unified_diff(a,b,fromfile='EN credits.inf',tofile=lang.upper()+' credits.inf',lineterm=''))+'\n'
 outputs[f'en_{lang}_complete.diff.txt']=diff.encode('utf8')
 comparisons[lang]=[dict(tag=t,en_lines=[i+1,j],other_lines=[k+1,l],en=a[i:j],other=b[k:l]) for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes()]
constant=struct.unpack('<f',data(0x30aa04,4))[0]
context=dict(schema_version=1,id='credits_context_001',scope='Full original EN credits, complete FR/DE comparison; source only, no Korean prose or canonical edits.',runtime_verified=False,distribution_eligible=False,protected_inputs=protected,fonts={str(k):{q:v for q,v in val.items() if q!='metrics'} for k,val in fonts.items()},fes=fes,languages=languages,semantic_context_groups=semantic,comparisons=comparisons,classification_counts=dict(collections.Counter(r['classification'] for r in languages['en']['rows'])),consumer={'line_parser':'0x152E80','markup_parser':'0x138600','loader':'0x153080','constructor':'0x152500','attribute_handler':'0x152880','initializer':'0x152840','update':'0x152A70','draw':'0x152DE0','width':490,'leftmargin':100,'rightmargin':50,'linespacing':0,'row_base_height':20,'max_display_slots':512,'max_payload_units':79,'userinput':0,'timeout':185,'fes_requested_scrollpos':-380,'minimum_scroll':0,'timing_constant_0x30aa04':constant,'speed_formula':'max_scroll/(185*constant); update adds dt*constant*speed then clamps [0,max_scroll]','markup_contract':'One leading brace block only; h then one l/c/r; f then one digit; s/r/g/b/T/t scan digits and dots. T saves and t restores persistent style. Source slots 0..6. Preserve exact blocks, order, spaces, CRLF, blank rows. No arbitrary syntax authorized.'},evidence=prior['evidence'],data_tables=prior['data_tables'],source_discrepancies=['FR/DE add ten localized voice-actor rows with a heading and blank; these do not imply Korean voice actors exist.','EN Peter G. Kim (Volt) is absent in FR and DE. Do not remove from EN.','Jason Evans moves after Laura Kippax in FR/DE. Preserve EN order.','FR localized voice credits spell Captin Won Ton and Candi, while the English cast has Captain Won Ton and Candi Roll. Preserve source spelling as evidence, do not silently normalize.','EN Music Mastered by Mike Brown at Lansdowne. followed by Mastering, London, United Kingdom. has ambiguous punctuation/line continuation. FR/DE are contextual evidence, not authority to repair EN.','French expands RenderWare attribution to two rows; legal wording and wrapping differ in each language. Preserve full original EN legal attribution.'],limits=['No UI/emulator/runtime observation; static timing model is not visible end reachability proof.','Runtime original glyph repertoire differs from Korean requirements. ORNATE f0 title and SIMPLE f2 headings/bodies both need target planning.','No translated prose or asset modification. Translatable fragment labels are context proposals, not product approval. Legal/name lines are preserved.','Physical rows are consumer storage, not semantic paragraphs. Semantic groups may contain several roles and people.','Unsupported malformed controls, oversized rows or numbers, extra braces, backslashes, leading angle-prefix syntax, NUL and surrogates are not approved authoring.'])
outputs['context.json']=enc(context)
reader=['CREDITS SOURCE READER 001','Source-only. No Korean translation. Every physical row, including blank/control-only rows, follows.','Quoted rows use JSON escaping: trailing spaces are visible before the closing quote; CRLF is separately preserved in context.json/raw copies.','Row numbers are 1-based. Byte offsets include BOM. Semantic grouping is context only.','']
for lang,v in languages.items():
 reader += [f'=== {lang.upper()} COMPLETE SOURCE: {v["size"]} bytes / SHA256 {v["sha256"]} ===']
 for r in v['rows']:reader.append(f'{r["line"]:03} @0x{r["offset"]:04x} '+json.dumps(r['source_text'],ensure_ascii=False))
 reader.append('')
reader+=['=== EN SEMANTIC CONTEXT GROUPS ===']
for g in semantic:reader += [f'Lines {g["source_lines"]}: {g["id"]}',g['text'],'']
outputs['source_reader.txt']=('\n'.join(reader)+'\n').encode('utf8')
summary=['# Credits source context 001','', 'Source-only context; no Korean prose, source/game edits, canonical updates, runtime or release claims.','', '## Population and actual consumer','', 'specialcredits.fes SCROLLY textfile=credits.inf -> attribute handler 0x152880 -> loader 0x153080 -> line parser 0x152E80 -> leading markup 0x138600 -> per-row text factory 0x1380E0. Evidence instruction bytes were checked directly against the fixed original XBE; see context.json.', '', 'Unlike biographies, credits uses default left/right margins 100/50 (490-wide), no added line spacing, automatic scrolling and seven style templates. f0 selects ORNATE for the title; f2 selects SIMPLE for other rows. T0 and T4 are declared but not restored by source. The T5 definition has one trailing space, which emits a real spacer row. The final {t1} emits no row. Preserve both distinctions.', '', 'Only one brace block at physical row start is interpreted. T saves and t restores; style persists. CR is discarded and LF closes a row. No soft wrap. Source BOM is skipped by loader, not validated. Record capacity is 512 with 79 UTF-16 payload units plus terminator. The game does not check these bounds. Preserve all controls, whitespace, row order and hard breaks.', '', '## Static layout and timing','']
for lang,v in languages.items():summary.append(f'- {lang.upper()}: {v["physical_rows"]} physical rows, {v["display_slots"]} emitted slots, {v["nonempty_display_rows"]} nonblank body rows, {v["max_payload_units"]} maximum payload units, extent {v["total_extent"]:.3f}, max scroll {v["max_scroll"]:.3f}, max summed metric width {v["max_metric_width"]:.3f}; missing-glyph rows {v["missing_glyph_rows"]}, width-overflow rows {v["overflow_rows"]}.')
summary+=['','FES textfile precedes scrollpos=-380 and timeout=185. Initialization derives speed from computed max scroll / (185 * timing constant). Update clamps to minimum zero, so -380 is not a proven lasting introductory offset. Countdown separately requests return after 185 seconds. Target row-count/scale edits change speed and timing; runtime visibility/end reachability remains unverified.','', '## Editorial boundaries','', 'Headings and explicit role/instrument annotations can be translated after review. People, organizations, affiliations, cast character names, title and locations are protected here. Role parentheses are distinguished from company parentheses such as (Volt), (Aditi), (Weird Music), and from character casting parentheses. Every legal/copyright/music licensing row is protected verbatim. The original authorship must not be replaced by fan patch authorship. Mixed prose retains named parties; do not mistake all t2 rows for names or all parentheses for roles.','',str(context['classification_counts']),'',f'{len(semantic)} contiguous nonblank context groups are supplied; these are not {len(semantic)} approved translation entries. Legal blocks retain wrapped row boundaries; associated headings and names remain together in reader context.','', '## Cross-language discrepancies','']
summary+=['- '+s for s in context['source_discrepancies']]
summary+=['','## Deliverables and checks','','- source_reader.txt: complete EN/FR/DE readable rows and EN context groups.','- context.json: exact offsets/raw bytes, controls, styles, classification, full comparisons, FES chain, metrics, protected hashes and bounded XBE instruction evidence.','- credits_en/fr/de.source.bin: byte-exact preservation copies, local research only.','- en_fr_complete.diff.txt / en_de_complete.diff.txt: complete comparison, no truncation.','- build_context.py --verify: deterministic reproduction from originals; no writes in verify mode.','- Independent verification report is under independent/.','','All generated output is confined to work/credits_context_001. Source bytes and prior evidence are rechecked. No personal saves read.']
outputs['README.md']=('\n'.join(summary)+'\n').encode('utf8')
for rel,h in protected.items():assert sha((ROOT/rel).read_bytes())==h
if '--verify' in sys.argv:
 for name,b in outputs.items():assert (OUT/name).read_bytes()==b,('Reproduction mismatch',name)
else:
 for name,b in outputs.items():
  with (OUT/name).open('xb') as f:f.write(b)
  assert (OUT/name).read_bytes()==b
print(json.dumps({'status':'PASS','verify':'--verify' in sys.argv,'files':len(outputs),'classification':context['classification_counts'],'languages':{k:{q:v[q] for q in ('physical_rows','display_slots','max_payload_units','max_metric_width','missing_glyph_rows','overflow_rows')} for k,v in languages.items()}}))
