"""Source-only reproducible warning audit. Run: python -B analyze.py [check]."""
import sys
sys.dont_write_bytecode=True
from inspect import R,O,b,off,va,refs
import capstone,hashlib,json,re,struct
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
def read(p):
 raw=p.read_bytes();return raw,raw.decode('utf-16' if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else 'cp1252')
keys=['IDS_CONTROL_DISCONNECT_'+str(i)+suffix for suffix in ('','_GAME') for i in range(1,5)]+['IDS_CONTROL_DISCONNECT_ALL','IDS_WARNING_LOAD']
related=['IDS_PRESS_START','IDS_ATTRACT_BUTTON','IDS_ATTRACT_CONTROLLER','IDS_CHAR_SUBTITLE_ADD_PLAYER','IDS_CHAR_SUBTITLE_INSERT','IDS_CHAR_SUBTITLE_ADD_CPU']
ranges=[('frontend_selector',0x148b30,0x148c3b),('game_selector',0x1a1eb0,0x1a1f99),('game_dispatch',0x1a1abb,0x1a1aea),('mask_setter',0x1489c0,0x148a9f),('warning_loader',0x148aa0,0x148ae9),('parser_entry',0x14d120,0x14d133),('load_parse_join',0x14e640,0x14e65d),('warning_input_dispatch',0x147520,0x147600),('automatic_reconnect',0x14bf70,0x14bfdc),('positive_handler',0x1510c0,0x1511df),('controller_producer',0x173670,0x17375d),('input_normalization',0x1737a0,0x1738af),('device_open_port',0x2cda02,0x2cda58),('device_state_copy',0x2cdc42,0x2cdcae)]
# Reuse only explicitly identified construction evidence, checking against source bytes.
prior=json.loads((R/'work/analysis/storage_warning_consumers_001.json').read_text(encoding='utf-8'))
assert prior['source_xbe_sha256']==sha(b)
for e in prior['evidence']:
 if e['id'] in ['static_tag','static_constructor','base_constructor','base_key','style_override','style_numeric','style_slot','base_create','text_factory','constructor_flag','newline_gate','input_start','input_positive_mask','input_secondary']:
  a,z=int(e['va_start'],16),int(e['va_end'],16)
  assert b[off(a):off(a)+z-a].hex()==e['bytes_hex'];ranges.append(('construction_'+e['id'],a,z))
evidence=[]
m=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ii=list(m.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),n
 evidence.append(dict(id=n,va_start=hex(a),va_end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
files=[];strings=[];related_tags=[];absence=[]
for lang in ('en','fr','de'):
 p=R/f'extracted/jam/global_{lang}/strings.inf';raw,t=read(p)
 lines=t.splitlines(keepends=True);pos=2
 for num,line in enumerate(lines,1):
  for key in keys+related:
   if re.match(r'\s*'+key+r'\s*=',line):strings.append(dict(language=lang,key=key,path=str(p.relative_to(R)),file_sha256=sha(raw),line=num,byte_offset=pos,raw_line_hex=line.encode('utf-16le').hex(),source_line=line.rstrip('\r\n')))
  pos+=len(line.encode('utf-16le'))
 files.append(dict(path=str(p.relative_to(R)),sha256=sha(raw)))
 for p in sorted((R/f'extracted/jam/global_{lang}').glob('warn*.fes')):
  raw,t=read(p)
  if not any(key in t for key in keys):continue
  tags=[]
  for q in re.finditer(r'<(\w+)\s+([^>]+)>',t):tags.append(dict(tag=q[1],line=t[:q.start()].count('\n')+1,attributes=dict(re.findall(r'(\w+)="([^"]*)"',q[2]))))
  st=[x for x in tags if x['tag']=='STATIC'];assert len(st)==1 and st[0]['attributes']['textstyle']=='STYLE_SYSTEM'
  files.append(dict(path=str(p.relative_to(R)),sha256=sha(raw),raw_hex=raw.hex(),tags=tags))
 for p in sorted((R/f'extracted/jam/front_end_{lang}').glob('*.fes')):
  raw,t=read(p)
  for q in re.finditer(r'<(\w+)\s+([^>]+)>',t):
   if any(k in q[0] for k in related):related_tags.append(dict(path=str(p.relative_to(R)),sha256=sha(raw),line=t[:q.start()].count('\n')+1,tag=q[1],attributes=dict(re.findall(r'(\w+)="([^"]*)"',q[2]))))
 assert sum(x['language']==lang and x['key'] in keys for x in strings)==10
 p=R/f'extracted/jam/global_{lang}/fontstyle.txt';raw,t=read(p);block=re.search(r'CFontStyleTemplate STYLE_SYSTEM\s*\{[^}]+}',t)[0];assert 'FONT_SYSTEM' in block
 files.append(dict(path=str(p.relative_to(R)),sha256=sha(raw),system_style=block))
# Corpus search means absence only in this declared source population, never unused.
for key in ['IDS_PRESS_START','IDS_WARNING_LOAD','warnload.fes']:
 hits=[]
 for p in sorted((R/'extracted/jam').rglob('*')):
  if p.is_file() and p.suffix.lower() in ('.fes','.inf'):
   raw,t=read(p)
   if key in t:hits.append(dict(path=str(p.relative_to(R)),sha256=sha(raw)))
 absence.append(dict(term=key,source_population='all extracted/jam/**/*.fes and *.inf',source_hits=hits,xbe_ascii_present=key.lower().encode() in b.lower(),xbe_utf16le_present=key.lower().encode('utf-16le') in b.lower()))
selectors=[]
for addr,names in [(0x148c3c,[f'warncontroller{i}.fes' for i in range(1,5)]),(0x1a1f9c,[f'warncontroller{i}game.fes' for i in range(1,5)])]:
 raw=b[off(addr):off(addr)+16];targets=struct.unpack('<4I',raw)
 selectors.append(dict(va=hex(addr),file_offset=off(addr),raw_hex=raw.hex(),entries=[dict(controller_index=i,branch_va=hex(v),file=names[i]) for i,v in enumerate(targets)]))
filename_literals=[]
for p in [f'warncontroller{i}{s}.fes' for s in ('','game') for i in range(1,5)]+['warncontrollerall.fes']:
 pos=b.index(p.encode()+b'\0');v=va(pos);filename_literals.append(dict(text=p,va=hex(v),file_offset=pos,raw_hex=b[pos:pos+len(p)+1].hex(),raw_pointer_occurrences=refs(v)))
result=dict(scope='source-only; no runtime or interaction verification',source_xbe_sha256=sha(b),files=files,strings=strings,related_tags=related_tags,search_boundaries=absence,selectors=selectors,filename_literals=filename_literals,evidence=evidence,construction=dict(style=31,font=3,escape_disable_flag=0),unresolved=['Disc warning selector/trigger and effect of mismatched thisscreen remain unproved.', 'Physical START/A/B/Back labels need verified device ABI/header or runtime evidence; numeric masks alone are not labels.', 'GAME dismissal route accepts both helper 0x10 and 0x100 calls upstream; exact final option acceptance/reconnect sequencing is not exhaustively established.', 'IDS_PRESS_START absent in declared source population; do not invent an alias or classify unused.', 'Join prompt producer and full mode/player semantics not traced; recorded source tags are context only.'])
out=O/'evidence.json'
if len(sys.argv)>1 and sys.argv[1]=='check':assert json.loads(out.read_text(encoding='utf-8'))==result
else:out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert (R/'extracted/disc/default.xbe').read_bytes()==b
print(json.dumps(dict(status='PASS',warning_records=len([s for s in strings if s['key'] in keys]),fes_files=len([f for f in files if 'tags' in f]),ranges=len(evidence),related_source_tags=len(related_tags),source_unchanged=True)))
