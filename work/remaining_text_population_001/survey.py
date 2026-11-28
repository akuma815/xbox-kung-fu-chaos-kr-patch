import pathlib,json,re,hashlib,collections,sys,struct
sys.dont_write_bytecode=True
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/remaining_text_population_001'
s=json.loads((P/'work/analysis/text_population_survey_001.json').read_text()); inv=json.loads((P/'work/analysis/disc_inventory.json').read_text()); iso=P/s['source']['path']
files=[e for e in inv['entries'] if e['kind']=='file']; rows=[]; literals=[]; probes=[]; blobs={}
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def process(path,off,b,kind):
 bom=b.startswith(b'\xff\xfe'); enc='utf-16-le' if bom else 'ascii'
 try: txt=b[2:].decode(enc) if bom else b.decode(enc)
 except UnicodeDecodeError: txt=None
 r=dict(path=path,iso_offset=off,bytes=len(b),sha256=sha(b),encoding=enc if txt is not None else 'binary/unresolved',kind=kind)
 rows.append(r);blobs[path]=b
 if txt is None:return
 (O/'readers'/path.replace('/','__')).write_text(txt,encoding='utf8',newline='')
 for m in re.finditer(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"\r\n]*)"',txt):
  val=m[2]; rel=(2 if bom else 0)+len(txt[:m.start(2)].encode(enc))
  literals.append(dict(path=path,attribute=m[1],value=val,offset=rel,iso_offset=off+rel,line=txt[:m.start()].count('\n')+1,spaced_words=bool(re.search('[A-Za-z][A-Za-z]+ [A-Za-z]',val))))
(O/'readers').mkdir()
with iso.open('rb') as f:
 def read(off,n):
  assert 0<=off<=off+n<=iso.stat().st_size
  f.seek(off);b=f.read(n);assert len(b)==n;return b
 for c in sorted(s['candidates'],key=lambda c:c['iso_offset']):
  b=read(c['iso_offset'],c['size']);assert sha(b)==c['sha256']
  if c['name'].endswith(('.fes','.txt','.inf')) and not c['container'].endswith(('_de.group','_fr.group')):process(c['container']+'/'+c['name'],c['iso_offset'],b,'JAM candidate')
 # Additional tiny JAM members previously not candidates
 for c in s['containers']:
  for m in c['members']:
   if m['name'].endswith(('.ini','.bin')):process(c['container']+'/'+m['name'],m['iso_offset'],read(m['iso_offset'],m['size']),'additional JAM member')
 for e in files:
  path=e['path']
  if (not '/' in path and pathlib.Path(path).suffix in ('.txt','.ini')) or path=='cdxmedia/cdx.inx':process(path,e['offset'],read(e['offset'],e['size']),'disc text/config')
 # Explicitly bounded main executable only, not SDK demo executables.
 e=next(e for e in files if e['path']=='default.xbe'); b=read(e['offset'],e['size']); assert b==(P/'extracted/disc/default.xbe').read_bytes()
 exe=[]
 for enc,rx in [('ascii',rb'[\x20-\x7e]{4,}\x00'),('utf-16-le',rb'(?:[\x20-\x7e]\x00){4,}\x00\x00')]:
  for m in re.finditer(rx,b):
   raw=m[0][:-1 if enc=='ascii' else -2];txt=raw.decode(enc)
   exe.append(dict(offset=m.start(),iso_offset=e['offset']+m.start(),encoding=enc,text=txt,prose_candidate=bool(re.search('[A-Za-z][A-Za-z]+ [A-Za-z]',txt))))
 save('xbe_strings.json',dict(path='default.xbe',bytes=len(b),sha256=sha(b),method='Complete bounded main XBE read; ASCII and ASCII-range UTF16LE NUL-terminated candidates, minimum 4 characters. Pattern candidates are not display/consumer proof.',strings=exe))
 # All previously excluded disc files have explicit disposition; stream prefixes only.
 for e in files:
  if pathlib.Path(e['path']).suffix=='.streams':
   b=read(e['offset'],min(e['size'],4096));probes.append(dict(path=e['path'],bytes=e['size'],prefix_bytes=len(b),prefix_hex=b[:32].hex(),signature=b[:4].decode('ascii',errors='backslashreplace')))
save('content_inventory.json',rows);save('quoted_attributes.json',literals);save('stream_prefixes.json',probes)
save('disc_scope.json',files)
print('rows',len(rows),'literal records',len(literals),'XBE candidates',len(exe),'prose candidates',sum(x['prose_candidate'] for x in exe))
print('SPACED LITERALS')
for r in literals:
 if r['spaced_words'] and not r['path'].endswith('strings.inf'): print(r['path'],r['attribute'],r['value'][:250])
print('XBE PROSE')
for r in exe:
 if r['prose_candidate']:print(hex(r['offset']),r['encoding'],r['text'])
