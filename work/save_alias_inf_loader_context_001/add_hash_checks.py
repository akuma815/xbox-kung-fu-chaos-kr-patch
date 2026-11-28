from pathlib import Path
import json
P=Path(__file__).resolve().parent
f=P/'analyze.py';s=f.read_text(encoding='utf8')
s=s.replace("# Preserve source alias byte evidence regardless of field naming.","""hash_checks=[]
for rel,pin in list(inputs.items()):
 if not rel.endswith('/strings.inf'):continue
 keys=[x.split('=')[0].strip() for x in (R/rel).read_bytes()[2:].decode('utf-16le').splitlines() if '=' in x]
 collision=[k for k in keys if kh(words(k))==kh(words('KRSC1'))]
 assert not collision
 hash_checks.append({'input':rel,'key_count':len(keys),'KRSC1_collisions':collision})
# Preserve source alias byte evidence regardless of field naming.""")
s=s.replace("'synthetic_parser_tests':results", "'hash_checks':hash_checks,'synthetic_parser_tests':results")
f.write_text(s,encoding='utf8')
