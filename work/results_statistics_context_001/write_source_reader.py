"""Readable complete source companion from the fixed context, create-only/check."""
from pathlib import Path
import hashlib,json,sys
p=Path(__file__).resolve().parent
b=(p/'context.json').read_bytes()
assert hashlib.sha256(b).hexdigest()=='e1e30cc85b6589d46b408dd88da0f2176ff054e7da7ac9ae59d1858493c1fdd2'
d=json.loads(b)
out=['# Complete source reader: result/statistics context001','',
 'Exact source text only. Literal backslash controls are shown as stored. No Korean draft or source correction.',
 'Context SHA256: '+hashlib.sha256(b).hexdigest(),'','## All primary and supporting source rows']
for e in d['entries']+d['supporting_source_records']:
 out+=['','### '+e['key']]
 for lang,row in e['languages'].items():
  if row is None:out.append(lang.upper()+': source key absent');continue
  out += [lang.upper()+': '+row['raw_value'], 'Source '+row['source_path']+' byte '+str(row['line_offset'])+' / SHA256 '+row['raw_line_sha256']]
out+=['','## Complete functional screens']
for f in d['full_functional_screens']:
 out+=['','### '+f['path'],'SHA256 '+f['sha256'],'```text',f['text'],'```']
out+=['','## Complete source font style definitions']
for lang,styles in d['source_fontstyles'].items():
 for s in styles:out+=['','### '+lang.upper()+': '+s['name'],'Source '+s['source_path']+' byte '+str(s['byte_offset']),'```text',s['text'],'```']
out+=['','## Exact Forest Hard source configuration','```text',d['forest_denominator_resolution']['source_configuration']['text'].replace('\\r\\n','\n'),'```','']
raw='\n'.join(out).encode('utf-8');q=p/'source_reader.md'
if '--check' in sys.argv:assert q.read_bytes()==raw
else:
 with q.open('xb') as f:f.write(raw)
assert q.read_bytes()==raw
print(json.dumps(dict(path=str(q),size=len(raw),sha256=hashlib.sha256(raw).hexdigest())))
