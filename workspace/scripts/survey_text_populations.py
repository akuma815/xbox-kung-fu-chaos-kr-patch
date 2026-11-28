"""Bounded read-only JAM1 population survey; no extraction or runtime operations."""
import hashlib,json,re,struct
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
EXPECTED='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
MAX_HEADER=16*1024*1024

def digest_file(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()

def read_at(f,base,size,off,n):
 if min(base,size,off,n)<0 or off+n>size:raise ValueError('read outside container')
 f.seek(base+off);b=f.read(n)
 if len(b)!=n:raise ValueError('short read')
 return b

def parse_metadata(b,total):
 if len(b)<0x22c or b[:4]!=b'JAM1':raise ValueError('unknown signature or short header')
 start,length=struct.unpack_from('<II',b,4)
 if start%2048 or start<0x22c or start+length!=total or start>MAX_HEADER or len(b)!=start:raise ValueError('invalid header/payload equation')
 count=struct.unpack_from('<I',b,0x220)[0]
 end=0x22c+28*count
 if end>start:raise ValueError('table beyond header')
 out=[]
 for i in range(count):
  o=0x22c+28*i;v=struct.unpack_from('<7I',b,o);ns=o+v[1]
  if not end<=ns<start:raise ValueError('name outside name table')
  ne=b.find(b'\0',ns,start)
  if ne<0:raise ValueError('unterminated name')
  name=b[ns:ne].decode('ascii')
  if not name or any(c in name for c in '/\\:') or name in ('.','..'):raise ValueError('unsafe or empty member name')
  pos=v[2]*2048;size=v[3]
  if not start<=pos<=total or pos+size>total:raise ValueError('member out of bounds')
  out.append(dict(index=i,name=name,record_offset=o,name_offset=ns,raw_fields=list(v),offset=pos,size=size))
 cursor=start
 for e in sorted(out,key=lambda x:(x['offset'],x['size'])):
  if e['size'] and e['offset']<cursor:raise ValueError('overlapping members')
  cursor=max(cursor,e['offset']+e['size'])
 return start,length,out

def classify(name):
 ext=Path(name).suffix.lower()
 if ext in ('.inf','.fes','.abc','.str','.txt'):return 'named_extension_candidate'
 if re.search(r'string|font|subtitle|message|dialog|locali',name,re.I):return 'name_heuristic_candidate'
 return None

def inspect_candidate(f,base,total,e):
 h=hashlib.sha256();prefix=b'';remaining=e['size'];off=e['offset']
 while remaining:
  b=read_at(f,base,total,off,min(1024*1024,remaining));h.update(b)
  if len(prefix)<1024*1024:prefix+=b[:1024*1024-len(prefix)]
  remaining-=len(b);off+=len(b)
 d=dict(sha256=h.hexdigest(),prefix_hex=prefix[:64].hex(),scanned_prefix_bytes=len(prefix),full_content_scanned=len(prefix)==e['size'])
 d['ascii_IDS_reference_candidates']=sorted(set(x.decode() for x in re.findall(rb'IDS_[A-Za-z0-9_]+',prefix)))
 if prefix.startswith(b'\xff\xfe'):
  try:
   s=prefix[2:len(prefix)//2*2].decode('utf-16-le');d['encoding_candidate']='UTF-16LE BOM';d['string_assignment_line_candidates']=len(re.findall(r'^\w+\s*=\s*"',s,re.M))
  except UnicodeDecodeError:d['encoding_candidate']='UTF-16LE BOM, decode failed'
 if e['name'].lower().endswith('.abc') and len(prefix)>=28:
  n=struct.unpack_from('<I',prefix,24)[0];d['abc_28_plus_24n_matches']=28+24*n==e['size'];d['abc_record_count_candidate']=n
 return d

def main():
 invp=ROOT/'work/analysis/disc_inventory.json';oldp=ROOT/'workspace/scripts/analyze_jam.py';mp=ROOT/'work/analysis/extraction_manifest.json'
 inputs={str(p.relative_to(ROOT)):digest_file(p) for p in (invp,oldp,mp)}
 inv=json.loads(invp.read_text(encoding='utf-8'));manifest=json.loads(mp.read_text(encoding='utf-8'))
 isos=list((ROOT/'original').glob('*.iso'))
 if len(isos)!=1:raise ValueError('expected one source ISO')
 iso=isos[0];before=iso.stat();source_hash=digest_file(iso)
 if source_hash!=EXPECTED or inv['source_sha256']!=EXPECTED or manifest['source_sha256']!=EXPECTED:raise ValueError('unsupported source hash')
 previously={e['member'] for e in manifest['files']}
 targets=[e for e in inv['entries'] if e['kind']=='file' and '/' not in e['path'] and '\\' not in e['path'] and Path(e['path']).suffix.lower() in ('.group','.level')]
 reports=[];candidates=[];extensions=Counter()
 with iso.open('rb') as f:
  for e in targets:
   base,total=e['offset'],e['size']
   if base<0 or total<0 or base+total>before.st_size:raise ValueError('inventory extent beyond ISO')
   # Independently verify each source directory record rather than trusting inventory alone.
   f.seek(e['directory_entry_offset']);raw=f.read(14)
   if len(raw)!=14:raise ValueError('short directory record')
   sector,size=struct.unpack_from('<II',raw,4);name=f.read(raw[13]).decode('ascii')
   if sector*2048!=base or size!=total or name!=e['path']:raise ValueError('inventory/directory disagreement')
   pre=read_at(f,base,total,0,min(total,0x22c))
   r=dict(container=e['path'],iso_offset=base,size=total,directory_entry_offset=e['directory_entry_offset'],previously_extracted=e['path'] in previously,signature_hex=pre[:4].hex())
   try:
    if len(pre)<12 or pre[:4]!=b'JAM1':raise ValueError('unknown signature')
    start=struct.unpack_from('<I',pre,4)[0]
    if start>MAX_HEADER:raise ValueError('metadata exceeds safety cap')
    header=read_at(f,base,total,0,start);start,length,members=parse_metadata(header,total)
    r.update(status='enumerated_metadata',header_sha256=hashlib.sha256(header).hexdigest(),header_bytes_read=start,payload_start=start,payload_length=length,member_count=len(members),members=members)
    for m in members:
     m['iso_offset']=base+m['offset'];extensions[Path(m['name']).suffix.lower()]+=1
     reason=classify(m['name'])
     if reason:
      c=dict(container=e['path'],previously_extracted_container=r['previously_extracted'],reason=reason,**m)
      c.update(inspect_candidate(f,base,total,m));candidates.append(c)
   except (ValueError,UnicodeDecodeError,struct.error) as err:r.update(status='unknown',reason=str(err))
   reports.append(r)
 after_hash=digest_file(iso);after=iso.stat()
 if after_hash!=source_hash or before.st_size!=after.st_size or before.st_mtime_ns!=after.st_mtime_ns:raise ValueError('source changed during survey')
 if any(digest_file(ROOT/p)!=h for p,h in inputs.items()):raise ValueError('analysis input changed during survey')
 summary=dict(container_count=len(reports),container_extensions=dict(Counter(Path(x['container']).suffix for x in reports)),statuses=dict(Counter(x['status'] for x in reports)),previously_extracted=sum(x['previously_extracted'] for x in reports),member_extension_counts=dict(sorted(extensions.items())),candidate_count=len(candidates),additional_candidate_count=sum(not x['previously_extracted_container'] for x in candidates),candidate_extensions=dict(Counter(Path(x['name']).suffix for x in candidates)))
 out=dict(schema_version=1,source=dict(path=str(iso.relative_to(ROOT)),size=before.st_size,sha256_before=source_hash,sha256_after=after_hash,unchanged=True),input_sha256=inputs,scope='All root .group and .level; cdx/ demos and all other extensions excluded from this survey only, not established non-text.',method='JAM1 existing analyze_jam layout, exhaustive bounded name/extent enumeration; candidate content hashes and first 1 MiB structural/pattern probes. Other payloads not scanned. No extraction or runtime verification.',limits=['Names and pattern hits are candidates, not confirmed displayed strings.','No whole-game text completeness, runtime reachability, compression interpretation or translation workload claim.','All noncandidate payloads and other root extensions remain outside this investigation; embedded literals and graphics text may remain.'],summary=summary,containers=reports,candidates=candidates)
 jp=ROOT/'work/analysis/text_population_survey_001.json';doc=ROOT/'docs/text_population_survey_001.md'
 md='# Text population metadata survey 001\n\n'+json.dumps(summary,ensure_ascii=False,indent=2)+'\n\nSource SHA-256: '+source_hash+' (full before/after hashes equal).\n\nAll 176 root .group/.level targets are included; cdx/ demos are excluded. Existing extraction status is based on extraction_manifest.json. No original asset extraction or GUI/runtime operation was performed.\n\n## Candidate inventory\n\n|Container|Member|ISO offset|Bytes|Previously extracted container|\n|---|---|---:|---:|---|\n'
 for c in candidates:md+=f"|{c['container']}|{c['name']}|0x{c['iso_offset']:X}|{c['size']}|{c['previously_extracted_container']}|\n"
 md+='\n## Claim limits\n\n'+''.join('- '+x+'\n' for x in out['limits'])+'\nSee JSON for per-container header hashes, all member names, record/name/payload offsets, raw table fields, candidate hashes, and probe coverage. Bounds checks establish static metadata consistency, not loader semantics. Existing inputs were hashed and rechecked. No existing analysis files were written.\n'
 for p,data in [(jp,json.dumps(out,ensure_ascii=False,indent=2)+'\n'),(doc,md)]:
  with p.open('x',encoding='utf-8',newline='\n') as w:w.write(data)
  if p.read_text(encoding='utf-8')!=data:raise ValueError('output readback failed')
 print(json.dumps(summary,indent=2))

def probe_level_text(data,known_keys,unresolved):
 tokens=list(re.finditer(rb'(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])',data))
 hits=[]
 for m in tokens:
  key=m[0].decode('ascii')
  if key in known_keys or key.startswith(('IDS_','LOCK_')):
   hits.append(dict(key=key,offset=m.start(),known_key=key in known_keys,unresolved_key=key in unresolved))
 dynamic=[]
 for m in re.finditer(rb'(?:IDS_|LOCK_)[A-Za-z0-9_%]*%[-+0 #]*\d*(?:\.\d+)?[diusxX][A-Za-z0-9_%]*',data):
  dynamic.append(dict(value=m[0].decode('ascii'),offset=m.start()))
 semantic=[]
 for m in re.finditer(rb'[^\r\n]*(?:[Ss]ubtitle|[Tt]utorial|[Ss]tring|[Tt]ext[Ii][Dd]|[Ww][Oo][Oo][Dd])[^\r\n]*',data):
  semantic.append(dict(offset=m.start(),line_preview=m[0][:200].decode('ascii',errors='backslashreplace'),line_bytes=len(m[0]),evidence='heuristic context only; not a key reference'))
 invalid=sum(not (32<=x<=126 or x in (9,10,13)) for x in data)
 return dict(ascii_text_only=invalid==0,nontext_or_nonascii_bytes=invalid,prefix_ascii=data[:64].decode('ascii',errors='backslashreplace'),key_hits=hits,dynamic_key_templates=dynamic,semantic_name_candidates=semantic)

def level_followup():
 jp=ROOT/'work/analysis/text_population_survey_001.json';dp=ROOT/'docs/text_population_survey_001.md';kp=ROOT/'workspace/text/reports/xbe_string_keys_001.json'
 j=json.loads(jp.read_text(encoding='utf-8'));kh=digest_file(kp);k=json.loads(kp.read_text(encoding='utf-8'))
 unresolved={x.split(':',1)[1] for x in k['unresolved_ids']};known={x['key'] for x in k['records']}|unresolved
 iso=ROOT/j['source']['path'];before=digest_file(iso)
 if before!=EXPECTED:raise ValueError('unsupported source')
 targets=[x for x in j['candidates'] if not x['previously_extracted_container']]
 if len(targets)!=52 or any(not re.fullmatch(r'.*_(entity|collision)\.txt',x['name']) for x in targets):raise ValueError('unexpected followup scope')
 reports=[]
 with iso.open('rb') as f:
  for c in targets:
   if c['size']>1024*1024:raise ValueError('candidate larger than declared cap')
   b=read_at(f,0,iso.stat().st_size,c['iso_offset'],c['size'])
   if hashlib.sha256(b).hexdigest()!=c['sha256']:raise ValueError('member hash disagreement')
   r=dict(container=c['container'],name=c['name'],iso_offset=c['iso_offset'],size=c['size'],sha256=c['sha256'],**probe_level_text(b,known,unresolved))
   for field in ('key_hits','dynamic_key_templates','semantic_name_candidates'):
    for hit in r[field]:hit['iso_offset']=c['iso_offset']+hit['offset']
   reports.append(r)
 after=digest_file(iso)
 if before!=after or digest_file(kp)!=kh:raise ValueError('input changed')
 found=sorted({h['key'] for r in reports for h in r['key_hits'] if h['unresolved_key']})
 summary=dict(files=len(reports),total_bytes=sum(r['size'] for r in reports),maximum_bytes=max(r['size'] for r in reports),ascii_text_files=sum(r['ascii_text_only'] for r in reports),exact_key_hit_occurrences=sum(len(r['key_hits']) for r in reports),dynamic_template_occurrences=sum(len(r['dynamic_key_templates']) for r in reports),semantic_candidate_lines=sum(len(r['semantic_name_candidates']) for r in reports),unresolved_input_count=len(unresolved),unresolved_keys_found=found,unresolved_keys_remaining=sorted(unresolved-set(found)))
 j['level_text_followup']=dict(declared_scope='52 previously unextracted *_entity.txt/*_collision.txt; complete byte reads, not whole-level extraction. Exact ASCII identifier boundaries and IDS_/LOCK_ printf-like candidates only.',source_sha256_before=before,source_sha256_after=after,xbe_key_report_sha256=kh,summary=summary,files=reports,limits=['No runtime reachability or consumer proof.','No exact hit does not rule out hashes, numeric references, fragmented names, other encodings or other files.','Semantic candidate lines alone do not link unresolved keys.','No source text translation or protected baseline modification.'])
 payload=json.dumps(j,ensure_ascii=False,indent=2)+'\n';jp.write_text(payload,encoding='utf-8',newline='\n')
 if jp.read_text(encoding='utf-8')!=payload:raise ValueError('readback failed')
 with dp.open('a',encoding='utf-8') as f:
  f.write('\n## Follow-up: complete reads of 52 level text members\n\n'+json.dumps(summary,indent=2)+'\n\nAll source members matched the prior candidate SHA-256. Full ISO SHA-256 was checked before and after again. The XBE key report was read-only and its hash remained unchanged. Exact-key matches and printf-like templates are indexed separately from heuristic context lines, with member and ISO offsets in JSON. No hit is proof of absence or unused text. No runtime claim or translation was produced.\n')
 print(json.dumps(summary,indent=2))

if __name__=='__main__':
 import sys
 level_followup() if '--level-followup' in sys.argv else main()

