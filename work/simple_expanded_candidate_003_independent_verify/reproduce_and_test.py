"""Exercise frozen builder without writing any candidate or existing output."""
import hashlib,io,json,sys,time,unittest
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
CAND=HERE.parent/'simple_expanded_candidate_003'
sys.path.insert(0,str(CAND))
import build_candidate as builder
import test_contracts

def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,data):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:f.write(data)

start=time.time()
stream=io.StringIO()
result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(test_contracts.Contracts))
write('builder_tests.log',stream.getvalue())
report={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'success':result.wasSuccessful(),'synthetic_deep_fixture':test_contracts.DEEP_REPORT}
write('builder_tests.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(stream.getvalue(),flush=True)
assert result.wasSuccessful() and result.testsRun==30
payloads,manifest=builder.build_data()
assert len(payloads)==12
assert set(payloads)=={p.name for p in (CAND/'assets').iterdir()}
rows=[]
for n,b in sorted(payloads.items()):
    current=(CAND/'assets'/n).read_bytes()
    assert b==current,n
    rows.append({'name':n,'bytes':len(b),'sha256':sha(b),'byte_exact':True})
write('reproduction.json',json.dumps({'status':'PASS','reproduced_files':rows,'output_assets_written':False,'reconstructed_in_memory':True,'frozen_code':builder.frozen_inputs(),'elapsed_seconds':round(time.time()-start,2)},ensure_ascii=False,indent=2)+'\n')
print('PASS: all12 frozen assets independently rerun and byte-identical;30 builder contract tests passed.',flush=True)
