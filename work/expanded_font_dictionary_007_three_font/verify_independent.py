"""Separate final-byte reconstruction with a frozen independent parser; no producer imports."""
from pathlib import Path
import hashlib,importlib.util,json,struct,sys
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def run():
 p=R/'work/expanded_font_dictionary_004_parent_verify/verify_dictionary.py'
 assert H(p.read_bytes())=='428c548beaef6d45b75d49e2e8b1d74dfe3899fea06af7e3e20ca6ca22d1b6e1'
 sp=importlib.util.spec_from_file_location('independent',p);v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
 binding=json.loads((D/'input_binding.json').read_bytes())
 for path,h in binding['inputs'].items():assert H((R/path).read_bytes())==h,path
 src=(R/'extracted/jam/global_en/global_en.txd').read_bytes();dst=(D/'assets/global_en.txd').read_bytes()
 top,body,names=v.dictionary(src)
 roundtrip=struct.pack('<III',22,sum(len(c[2]) for c in body),top[0][1])+b''.join(c[2] for c in body)
 assert roundtrip==src
 repl={};abcs=[]
 for fam,base in binding['families'].items():
  name='fe_font_'+fam;repl[name]=(R/base/(name+'.native_texture.bin')).read_bytes()
  abc=(R/base/(name+'.abc')).read_bytes();assert (D/'assets'/(name+'.abc')).read_bytes()==abc
  abcs.append(dict(name=name+'.abc',sha256=H(abc),bytes=len(abc),records=struct.unpack_from('<I',abc,24)[0]))
 result=v.verify_pair(src,dst,repl);assert result['unchanged_count']==70
 assert any('number' in n for n in result['unchanged_names'])
 failures=v.negative_checks(src,dst,repl)
 assert all((D/'assets'/p.name).read_bytes()==p.read_bytes() for p in (D/'reproduce').iterdir())
 plan=json.loads((D/'assets/write_plan.json').read_bytes());a=z=0
 for w in plan:
  assert w['source_offset']==a and w['output_offset']==z
  assert H(src[a:a+w['source_size']])==w['source_sha256']
  assert H(dst[z:z+w['output_size']])==w['output_sha256']
  a+=w['source_size'];z+=w['output_size']
 assert a==len(src) and z==len(dst)
 # Full positional diff, including appended tail, classified by predeclared output writer.
 diffs=[];start=None
 for i in range(max(len(src),len(dst))):
  changed=i>=len(src) or i>=len(dst) or src[i]!=dst[i]
  if changed and start is None:start=i
  if not changed and start is not None:diffs.append([start,i]);start=None
 if start is not None:diffs.append([start,max(len(src),len(dst))])
 report=dict(status='PASS_INDEPENDENT_STATIC_DICTIONARY_BYTES',result=result,matching_ABC=abcs,source_roundtrip_sha256=H(roundtrip),source_roundtrip_bytes=len(src),source_roundtrip_textures=73,negative_checks=failures,full_diff_intervals=diffs,full_diff_changed_bytes=sum(b-a for a,b in diffs),planned_source_bytes=a,planned_output_bytes=z,deterministic_replay=True,verifier_sha256=H(Path(__file__).read_bytes()),runtime_verified=False,selected_for_game_build=False,limits=['Static dictionary and exact ABC binding only. No text selection, JAM, ISO or runtime integration. GPU 2048 acceptance and residency remain unverified.'])
 return J(report)
if __name__=='__main__':
 raw=run();p=D/'independent_verification.json'
 if sys.argv[1:]==['--write']:
  with p.open('xb') as f:f.write(raw)
 elif sys.argv[1:]==['--check']:assert p.read_bytes()==raw
 else:raise SystemExit('Use --write or --check')
 print('PASS',H(raw))
