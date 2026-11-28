from pathlib import Path
import json,hashlib,struct,re,sys,capstone,importlib.util
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
TARGETS='IDS_TRAIN_WOOD_SUB IDS_ACTION_TITLE IDS_INSTRUCT_TITLE IDS_C_RESULTS_LIFE_STAR STAT_TOTAL_TIME_STINKY STAT_NUM_TIMES_STINKY COMBAT_RULE_STINKY_SUB IDS_INSTRUCT_COMBAT_NINJA_TEAM'.split()
inputs={}
def read(p):
 b=(ROOT/p).read_bytes();inputs[p]={'size':len(b),'sha256':hashlib.sha256(b).hexdigest()};return b
def jr(p):return json.loads(read(p))
def parse(raw,l):
 out={};offset=2
 assert raw[:2]==b'\xff\xfe'
 for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
  bb=line.encode('utf-16le');m=re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line,re.S)
  if m:out[m['key']]={'id':f'global_{l}:'+m['key'],'key':m['key'],'line_offset':offset,'raw_line_hex':bb.hex(),'raw_value':m['value'],'prefix':m['prefix'],'suffix':m['suffix'],'controls':re.findall(r'\\.|<[^>]*>',m['value'])}
  offset+=len(bb)
 assert len(out)==1115 and offset==len(raw);return out
src=jr('workspace/text/source/global_en_strings.json');cat=jr('workspace/text/reports/draft_worklist_016.json');read('workspace/text/translation/ko_strings.json')
langs={l:parse(read(f'extracted/jam/global_{l}/strings.inf'),l) for l in ['en','fr','de']}
assert len(src['records'])==1115 and len(cat['records'])==1025
assert not set('global_en:'+k for k in TARGETS)&set(x['id'] for x in cat['records'])
for r in src['records']:assert langs['en'][r['key']]['raw_line_hex']==r['raw_line_hex']
b=read('extracted/disc/default.xbe');assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda a:struct.unpack_from('<I',b,a)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v,n):
 s=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];assert n>0 and len(s)==1;return s[0][3]+v-s[0][1]
def blob(v,n):o=off(v,n);return b[o:o+n]
def va(o):
 s=[s for s in ss if s[3]<=o<s[3]+s[4]];return hex(s[0][1]+o-s[0][3]) if len(s)==1 else None
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def capture(a,z):
 bb=blob(a,z-a);ds=list(md.disasm(bb,a));assert sum(i.size for i in ds)==z-a
 return {'start':hex(a),'end_exclusive':hex(z),'file_offset':off(a,z-a),'raw_hex':bb.hex(),'instructions':[{'va':hex(i.address),'raw_hex':i.bytes.hex(),'asm':i.mnemonic+' '+i.op_str} for i in ds]}
ranges={'mode_factory_dispatch':(0x161c80,0x161cc3),'stinky_factory_case':(0x161d11,0x161d37),'stinky_constructor':(0x1971b0,0x1971ff),'enable_stats':(0x197220,0x197290),'acquire_transfer_callback':(0x1972d0,0x1975e5),'transfer_callback':(0x1975f0,0x197666),'owner_update':(0x197670,0x197a03),'score_initialization':(0x197af0,0x197b31),'stinkrate_parser':(0x71da6,0x71de7)}
evidence={k:capture(*v) for k,v in ranges.items()}
prior_paths=['work/combat_training_context_001/combat_training_context_001.json','work/combat_training_context_erratum_001/erratum.json','work/analysis/dynamic_training_text_001.json','work/settings_control_context_001/context.json','work/results_statistics_context_001/context.json','work/results_statistics_context_001/value_trace/report.json','work/results_statistics_context_001/value_trace/adjunct_001.json','work/remaining_frontend_context_001/context.json']
prior={p:jr(p) for p in prior_paths}
# Exact source and complete supporting semantic families, not reconstructed snippets.
support=[k for k in langs['en'] if k in TARGETS or k.startswith(('IDS_TRAIN_WOOD','IDS_ACTION_','IDS_INSTRUCT_COMBAT_','IDS_FAIL_COMBAT_WOOD','IDS_WIN_COMBAT_WOOD','COMBAT_RULE_','CHAMP_CLOSE_'))]
records=[{'key':k,'primary':k in TARGETS,'languages':{l:langs[l][k] for l in langs}} for k in support]
scan=[];hits={k:[] for k in TARGETS};screens={}
for f in sorted((ROOT/'extracted').rglob('*')):
 if not f.is_file() or f.suffix.lower() not in ['.fes','.txt']:continue
 rel=f.relative_to(ROOT).as_posix();raw=read(rel);t=raw.decode('utf-16') if raw[:2] in [b'\xff\xfe',b'\xfe\xff'] else raw.decode('latin1');scan.append(rel)
 for k in TARGETS:
  if re.search(r'(?<!\w)'+re.escape(k)+r'(?!\w)',t):hits[k].append(rel)
 if f.suffix.lower()=='.fes' and (f.name in ['controlleroptions.fes','pausecontrolleroptions.fes','battleinstructions.fes','champinstructions.fes','champresultsclosing.fes','battledetails.fes','champdetails.fes','trainingintrocombat.fes','trainingintrofree.fes']):screens[rel]={'raw_hex':raw.hex(),'text':t}
lookup={k:{'ascii_nul':[{'offset':m.start(),'va':va(m.start())} for m in re.finditer(re.escape(k.encode()+b'\0'),b)],'utf16le_nul_offsets':[m.start() for m in re.finditer(re.escape(k.encode('utf-16le')+b'\0\0'),b)],'fes_txt_exact_token':hits[k]} for k in TARGETS}
stat=prior[prior_paths[5]]
vt=[{'slot':hex(i*4),'target':hex(struct.unpack('<I',blob(0x2dc0a8+i*4,4))[0])} for i in range(0x98//4)]
factory=[hex(struct.unpack('<I',blob(0x162050+i*4,4))[0]) for i in range(25)]
assert factory[2]=='0x161d11' and vt[2]['target']=='0x1972d0' and vt[3]['target']=='0x1975f0' and vt[0x94//4]['target']=='0x197670'
assert struct.unpack('<f',blob(0x30a99c,4))[0]==1
result={'schema':1,'source_only':True,'runtime_verified':False,'target_keys':TARGETS,'source_records':records,'complete_related_screens':screens,'source_only_catalog_count':len(cat['records']),'literal_scan':lookup,'scan_domain':scan,'bounded_disassembly':evidence,'stinky_vtable':vt,'factory_25_cases':factory,'stat_rows':[r for r in stat['rows'] if r['index'] in [32,33]],'constant_one':{'va':'0x30a99c','raw_hex':blob(0x30a99c,4).hex()},'prior_evidence_paths':prior_paths,'inputs':inputs}
for p,guard in inputs.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==guard['sha256']
encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if '--write' in sys.argv:
 with (HERE/'evidence.json').open('xb') as f:f.write(encoded)
else:assert (HERE/'evidence.json').read_bytes()==encoded
print(json.dumps({'ok':True,'targets':len(TARGETS),'support_records':len(records),'new_ranges':len(evidence),'scanned_files':len(scan),'complete_screens':len(screens),'stat_rows':result['stat_rows'],'lookup':lookup}))
