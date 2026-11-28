import sys, pathlib, importlib.util,struct,json,hashlib
O=pathlib.Path(__file__).resolve().parent; P=O.parents[1]
spec=importlib.util.spec_from_file_location('prior_inspect',P/'work/closing_speech_path_001/inspect.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(m.b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
calls=[]
for a,s,f,z in m.secs:
 for o in range(f,f+z-5):
  if m.b[o]==0xe8 and a+o-f+5+struct.unpack_from('<i',m.b,o+1)[0]==0xb5fe0:calls.append(a+o-f)
ranges=[]
for a,z in [(0xb5fe0,0xb6067)]+[(0x12d5c0,0x12d67b)]:
 raw=m.b[m.off(a):m.off(z)];ranges.append(dict(va=hex(a),end_va=hex(z),file_offset=m.off(a),hex=raw.hex(),sha256=sha(raw),disassembly=m.dis(a,z)))
rows=[]
for v in range(0x364910,0x364c10,32):
 raw=m.b[m.off(v):m.off(v)+32];words=struct.unpack('<8I',raw);names=[]
 if words[0]==0xffffffff:
  sentinel=dict(va=hex(v),hex=raw.hex());break
 for ptr in words[4:]:
  names.append(m.b[m.off(ptr):].split(b'\0')[0].decode() if ptr else None)
 rows.append(dict(va=hex(v),hex=raw.hex(),words=words,names=names))
assert sum(r['words'][:2]==(2,1) for r in rows)==1
jump=m.b[m.off(0x12da20):m.off(0x12da20)+28]
e=dict(sentinel=sentinel,jump_table=dict(va='0x12da20',hex=jump.hex(),targets=[hex(x) for x in struct.unpack('<7I',jump)]),xbe_sha256=sha(m.b),direct_E8_candidates=[hex(x) for x in calls],ranges=ranges,table_rows=rows,limit='Raw E8 candidate scan, not exhaustive indirect calls or runtime reachability.')
(O/'consumer_evidence.json').write_text(json.dumps(e,indent=2));print(json.dumps(e,indent=2))
