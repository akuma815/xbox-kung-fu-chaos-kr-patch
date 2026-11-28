from pathlib import Path
import sys, json, hashlib, struct, re, capstone
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prepare_translation_context import parse_fes,validate_baseline
from analyze_storage_warning_consumers import b,off,va,R
sha=lambda x:hashlib.sha256(x).hexdigest()
src=R/'workspace/text/source/global_en_strings.json'; sb=src.read_bytes();assert sha(sb)=='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
j=json.loads(sb); rows=validate_baseline(j,(R/j['source_path']).read_bytes())
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
selected=[r for r in rows if any(x in r['key'] for x in ['FINALCUT','IDS_FC_','REPLAY_PAUSE','CONFIRM_FC','SAVE_FC','VIEW_FC','DEL_FC','BUTTON_DELETE','FINAL_CUT_SEPERATOR'])]
keys={r['key'] for r in selected};refs={k:[] for k in keys};files=[];screens=[]
man=json.loads((R/'work/analysis/jam_containers.json').read_bytes()); manifest={m['extracted_path'].replace('\\','/'):m['sha256'] for c in man['containers'] for m in c['members']}
for group in ['front_end_en','global_en','global_common']:
 for p in sorted((R/'extracted/jam'/group).iterdir()):
  if p.suffix not in ['.fes','.txt']:continue
  raw=p.read_bytes();rel=p.relative_to(R).as_posix();assert sha(raw)==manifest[rel]
  s=raw.decode('ascii'); hits=[k for k in keys if re.search(r'(?<![A-Z0-9_])'+k+r'(?![A-Z0-9_])',s)]
  relevant=hits or (p.suffix=='.fes' and any(t in s for t in ['<FINALCUTLOAD','<SAVE ']))
  if not relevant:continue
  files.append(dict(path=rel,sha256=sha(raw)))
  if p.suffix=='.fes':
   tags=parse_fes(raw);screens.append(dict(path=rel,sha256=sha(raw),tags=tags))
   for tag in tags:
    for a,v in tag['attributes'].items():
     if v in keys:refs[v].append(dict(path=rel,sha256=sha(raw),attribute=a,**tag))
  else:
   for k in hits:
    for m in re.finditer(r'(?<![A-Z0-9_])'+k+r'(?![A-Z0-9_])',s): refs[k].append(dict(path=rel,sha256=sha(raw),byte_offset=m.start(),line=s.count('\n',0,m.start())+1,kind='lexical_TXT_only',line_text=s.splitlines()[s.count('\n',0,m.start())]))
entries=[]
for row in selected:
 k=row['key'];kr=[]
 for enc in ['ascii','utf-16le']:
  needle=k.encode(enc);p=0
  while (p:=b.find(needle,p))>=0:
   try:v=va(p)
   except StopIteration:p+=1;continue
   xs=[];q=0
   while (q:=b.find(struct.pack('<I',v),q))>=0:
    try:xs.append(dict(file_offset=q,va=hex(va(q)),kind='raw_pointer_occurrence_not_automatically_code'))
    except StopIteration:pass
    q+=1
   kr.append(dict(encoding=enc,file_offset=p,va=hex(v),pointer_occurrences=xs));p+=1
 value=row['raw_value'];entries.append(dict(source_record=row,source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),trailing_spaces=len(value)-len(value.rstrip(' ')),newline_tokens=value.count('\\n'),leading_scale=value[:5] if re.match(r'<0\.[0-9]>',value) else None,references=refs[k],xbe_key_occurrences=kr))
ranges=[('name_build',0x13a62e,0x13a6fc),('save_success_label',0x13a752,0x13a79b),('blocks_label',0x13a841,0x13a855),('blocks_numeric',0x13a8ff,0x13a94c),('blocks_cap',0x13aa99,0x13aae5),('none_factory',0x15b4f3,0x15b51d),('delete_label',0x15b697,0x15b739),('subtitle_choice',0x15c670,0x15c69e),('play_selection',0x15c6a0,0x15c762),('confirm_setup',0x15c770,0x15c815),('delete_callback',0x15c820,0x15c927),('callback_registration',0x14bb00,0x14bb1a),('confirm_dispatch',0x1510fa,0x151132),('lock_binding',0x103ae6,0x103b0b),('wide_concat_copy',0x208882,0x2088c8),('decimal_conversion',0x208a37,0x208a62),('text_factory',0x137fd0,0x138055)]
m=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);evidence=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ii=list(m.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),name
 evidence.append(dict(id=name,start=hex(a),end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
result=dict(id='finalcut_consumers_001',source_sha256=sha(sb),xbe_sha256=sha(b),scope='English front_end_en/global_en and global_common FES/TXT; selected IDs only. Static evidence, no runtime.',entries=entries,source_files=files,screens=screens,evidence=evidence,format_literals=[dict(va=hex(a),bytes_hex=b[off(a):off(a)+n].hex()) for a,n in [(0x2eed00,4),(0x2eed04,23),(0x2dbd38,4)]],limitations=['IDS_FC_SAVE_NAME has no exact ASCII or UTF16 key occurrence in this XBE; not proved unused by this negative search.','Confirmation first-option virtual predicate and disk-delete implementation not fully joined; no runtime deletion verification.','All physical buttons, runtime residency, Korean metrics and capacity remain unverified.','No translation authored or approved.'])
out=R/'work/analysis/finalcut_consumers_001.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert json.loads(out.read_bytes())==result
assert src.read_bytes()==sb and (R/'extracted/disc/default.xbe').read_bytes()==b
print(json.dumps(dict(entries=len(entries),files=len(files),screens=len(screens),ranges=len(evidence),report_sha256=sha(out.read_bytes()))))
