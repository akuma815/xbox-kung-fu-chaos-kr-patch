"""Read-only verifier correcting tuple/list JSON comparison in frozen producer CLI."""
import sys,json
sys.dont_write_bytecode=True
import build
pins,assets,fs,plan=build.prepare()
build.ck(json.loads((build.B/'expected_writes.json').read_bytes())==json.loads(build.enc(plan)),'persisted write plan differs')
report=build.verify(build.B/'KungFuChaos_Integrated1010_Spacing2_Dev_005.iso',assets,fs,plan)
build.ck(json.loads((build.B/'verification.json').read_bytes())==json.loads(build.enc(report)),'persisted verification differs')
print('READ_ONLY_COMPLETE_VERIFICATION_PASS '+report['output_sha256'],flush=True)
