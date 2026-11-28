"""Exact017 approval gate; immutable build_v2 and all sealed media evidence pinned."""
import sys
import build_v2 as b
b.ck(sys.argv[1:]==['--emit'],'Only exact scoped emission invocation allowed')
APP=b.R/'workspace/text/translation/nc_intro_iso017_development_selection_001.json'
SHA='28562710f26a9bbb9aa45c23bc1c0363b38a37b85b8457a3b22d15033af8484d'
b.pin(APP,SHA);approval=b.J(APP)
b.pin(b.W/'build_v2.py','906824dd7be3c2b00ac7df4a50bb946b41f5156c393ece266a00bf8345510ca9')
b.pin(b.R/'work/next_video_source_rebuild_001/PACKAGE_FREEZE.json','a4f556734e72d007e523973e6aaba3c92ed9b2c29e2d841092a7baffb01c8e28')
for path,digest in approval['independent_evidence'].items():b.pin(b.R/path,digest)
for name in ['nc_intro_asf_compatibility_001','nc_intro_asf_state_independent_001']:
 package=b.R/'work'/name
 for item in b.J(package/'PACKAGE_FREEZE.json')['files']:
  path=b.R/item['path'] if 'path' in item else package/item['name']
  b.pin(path,item['sha256']);b.ck(path.stat().st_size==item['bytes'],'sealed evidence size')
b.pin(b.pathlib.Path(__file__),b.fh(b.pathlib.Path(__file__)))
sys.argv=[sys.argv[0],'--approval',str(APP),'--approval-sha256',SHA,'--emit','--report','build_result_v2.json']
b.main()
# Recheck only the exact unavailable output policy; never recreate it.
b.historical_pin(b.PREVIOUS015,b.TH)
retired=b.J(b.W/'RETENTION_POLICY.json')['retired_paths']
b.ck(len(retired)==15 and all(not b.pathlib.Path(p).exists() for p in retired),'retired post-build absence')
