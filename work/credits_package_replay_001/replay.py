"""Read-only bounded replay of credits_package_001; never edit its frozen code."""
from pathlib import Path
import hashlib,json,types,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
OLD=ROOT/'work/credits_package_001'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def check(v,msg):
 if not v:raise ValueError(msg)
CONTEXT_SHA='28c57851e67f167d680389e2289e5117aef5f4be64f6a065044591c9ef3ef096'
CODE_SHA='c54ff2345e824c7f9bddce594982fb76e19459412cae171c9a729394c62d8309'
OLD_BLOCK=" for p in (ROOT/'workspace/text').rglob('*'):\n  if p.is_file():protected[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())"
NEW_BLOCK=" for rel,h in FIXED_INPUTS.items():\n  check(sha((ROOT/rel).read_bytes())==h,'fixed protected input '+rel);protected[rel]=h"
def validate_inputs(binding,read):
 for rel,h in binding.items():
  path=Path(rel)
  check(not path.is_absolute() and '..' not in path.parts,'unsafe binding')
  try:b=read(rel)
  except (FileNotFoundError,KeyError):raise ValueError('missing fixed input '+rel)
  check(sha(b)==h,'changed fixed input '+rel)
 return len(binding)
def synthetic_tests(binding):
 # No writes: a virtual file store contains the actual bytes of the fixed baseline.
 virtual={rel:(ROOT/rel).read_bytes() for rel in binding};calls=[]
 def reader(rel):calls.append(rel);return virtual[rel]
 validate_inputs(binding,reader);check(calls==list(binding),'fixed input iteration order')
 extra='workspace/text/catalog/synthetic_unrelated_catalog015.json';check(extra not in binding,'synthetic path collision');virtual[extra]=b'new unrelated catalog'
 calls.clear();validate_inputs(binding,reader);check(extra not in calls and calls==list(binding),'new unrelated file ignored')
 results=[dict(test='new unrelated workspace/text file',result='PASS ignored; reader never requested it')]
 target=next(iter(binding));original=virtual[target]
 def reject(name):
  try:validate_inputs(binding,reader)
  except ValueError as e:results.append(dict(test=name,result='PASS rejected',diagnostic=str(e)));return
  raise ValueError('accepted mutation '+name)
 virtual[target]=original+b'\x00';reject('existing fixed input modified')
 del virtual[target];reject('existing fixed input missing')
 virtual[target]=original;validate_inputs(binding,reader)
 return results

def replay():
 original_files={p.name:sha(p.read_bytes()) for p in OLD.iterdir() if p.is_file()}
 context_bytes=(OLD/'context.json').read_bytes();check(sha(context_bytes)==CONTEXT_SHA,'frozen context')
 binding=json.loads(context_bytes)['protected_inputs'];validate_inputs(binding,lambda rel:(ROOT/rel).read_bytes())
 code_bytes=(OLD/'serialize.py').read_bytes();check(sha(code_bytes)==CODE_SHA,'frozen serializer')
 code=code_bytes.decode('utf-8-sig').replace('\r\n','\n')
 check(code.count(OLD_BLOCK)==1,'expected exact discovery block')
 patched=code.replace(OLD_BLOCK,NEW_BLOCK,1)
 check(patched.replace(NEW_BLOCK,OLD_BLOCK,1)==code,'sole reversible code adaptation')
 module=types.ModuleType('bounded_credits_replay')
 module.__file__=str(OLD/'serialize.py');module.FIXED_INPUTS=binding
 exec(compile(patched,str(OLD/'serialize.py')+' [in-memory bounded-input adapter]','exec'),module.__dict__)
 reproduced,context=module.outputs()
 for name,data in reproduced.items():check((OLD/name).read_bytes()==data,'byte-exact replay '+name)
 check(context['scope']['unchanged_raw_rows']==293,'293 source-only rows')
 check(context['scope']['physical_rows']==373 and context['scope']['emitted_slots']==366,'row/slot counts')
 # outputs() reconstructs the candidate in memory, reparses it, and reruns all18 contracts.
 tests=synthetic_tests(binding)
 check(original_files=={p.name:sha(p.read_bytes()) for p in OLD.iterdir() if p.is_file()},'001 modified')
 validate_inputs(binding,lambda rel:(ROOT/rel).read_bytes())
 return binding,dict(status='PASS',original_package_unchanged=True,original_package_hashes=original_files,fixed_input_count=len(binding),bound_context_sha256=CONTEXT_SHA,bound_serializer_sha256=CODE_SHA,adaptation=dict(kind='single exact reversible in-memory code-block substitution',removed=OLD_BLOCK,inserted=NEW_BLOCK,changes_to_prose_controls_names_rows_metrics_flags_or_output_serialization=False),reproduced_outputs={n:sha(b) for n,b in reproduced.items()},candidate_in_memory_only=context['candidate_in_memory_only'],unchanged_raw_rows=293,physical_rows=373,emitted_slots=366,original_mutation_tests=18,synthetic_tests=tests)

def main():
 binding,report=replay()
 readme='''# Fixed-input replay for credits package 001\n\nThis directory adds a read-only replay tool without modifying any existing package, source, catalog, font or game asset.\n\nCommand from the project root:\npython -B work/credits_package_replay_001/replay.py --verify\n\nThe original work/credits_package_001/serialize.py --verify dynamically enumerates workspace/text and can fail after an unrelated catalog is added. Its frozen code remains unchanged. Use this new command to reproduce the original outputs against their fixed baseline.\n\nThe original context.json SHA256 and serializer SHA256 are pinned in replay.py. fixed_inputs.json is the exact protected_inputs mapping from that pinned context. Every listed path and hash is checked before and after replay. Unlisted files are not discovered or consumed. Existing listed files that change or disappear cause rejection.\n\nThe tool compiles the original frozen serializer in memory, replacing exactly one asserted directory-discovery block with bounded iteration over the pinned input mapping. Reversing this sole substitution must recover the entire original source string. All parsing, authored prose, names, controls, whitespace, metrics, flags, candidate reconstruction, tests and output serialization remain the original code. The original module file identity is retained for original code-freeze reproduction. No modified serializer or candidate credits file is written.\n\nAll original deterministic outputs, including draft.json, context.json and README.md, must reproduce byte-for-byte. Original18 mutation contracts run again. In-memory source preservation verifies293 unchanged rows among373 physical rows and366 emitted slots. The original glyph/layout limitations remain unchanged.\n\nSynthetic virtual-file tests add an unrelated catalog, mutate an existing fixed input and remove an existing fixed input. Only the first case succeeds, and the reader never requests the extra path. No real user file is added, changed or removed by these tests.\n\nWithout --verify, creates fixed_inputs.json, report.json and this README only when all are absent. --verify compares these files byte-for-byte with freshly derived results and writes nothing.\n'''
 out={'fixed_inputs.json':enc(binding),'report.json':enc(report),'README.md':readme.encode()}
 if '--verify' in sys.argv:
  for n,b in out.items():check((OUT/n).read_bytes()==b,'replay artifact verification '+n)
 else:
  check(not any((OUT/n).exists() for n in out),'create-only')
  for n,b in out.items():
   with (OUT/n).open('xb') as f:f.write(b)
   check((OUT/n).read_bytes()==b,'final write '+n)
 print(json.dumps(dict(status='PASS',fixed_input_count=len(binding),byte_exact_original_outputs=len(report['reproduced_outputs']),unchanged_rows=293,synthetic_tests=3,verify='--verify' in sys.argv)))
if __name__=='__main__':main()
