"""Freeze verified producer package. Requires completed read-only recheck evidence."""
import pathlib,json,hashlib
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1];B=R/'build/poc_integrated_1010_012'
def H(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while x:=f.read(8*1024*1024):h.update(x)
 return h.hexdigest()
def put(p,b):
 with p.open('xb') as f:f.write(b)
def js(p):return json.loads(p.read_bytes())
v=js(B/'verification.json');m=js(B/'manifest.json');t=js(B/'fault_tests.json');iso=B/m['artifact']
assert H(iso)==v['output_sha256']==m['sha256']
assert ('READ_ONLY_PASS '+m['sha256']) in (W/'read_only_stdout.txt').read_text('utf-8-sig')
assert js(B/'frozen_before.json')==js(B/'frozen_after.json')
text='''# Image012 producer result

PASS_STATIC_DEVELOPMENT_ONLY. Final independent full-image review PENDING.

Artifact: {artifact}
SHA256: {sha}
Bytes: {size}

Cumulative source-first construction from immutable original. Exactly eleven new natives: LIFEUP and DONKEY composed atomically in global_en.group, plus nine candidate002 biography FILM introductory overlays in dojo_deleted_scene_en.group. 3899 changed blocks /50259 changed bytes versus011. All82 affected-group native structs re-extracted and checked, including71 unchanged global siblings. Actual parsed file tree: {files} files /{dirs} directories. Changed from original: {changed}; unchanged: {unchanged}. Changed from011: {delta}. All filesystem metadata, prior adopted assets, XBE, fallback PNG, signatures and media remain011; no append growth.

Complete final prefix and append comparison against original-source reconstruction passes. Full original-prefix inverse SHA256 equals immutable original; removal of existing cumulative append bytes recovers original length. Complete012-to011 inverse hash matches5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56. Separate segment-stream reconstruction produces the same image hash. {faults} in-memory fault controls reject overlapping/stale/omitted writes, whole-component HUD loss, headers/protected regions, siblings, padding, XBE, PNG, media, directory descriptor and EOF corruption. Persisted read-only replay passes; inputs match before/after.

The completed primary graph was fully replayed once and frozen. Later product runs revalidate its pinned inputs, complete plan, source applicability and source-reconstructed assets rather than repeating investigation. PREPARED_GRAPH_FREEZE.json preserves the original preparation code/checklist snapshots and all input identities. Final build.py, composition.py, fault_tests.py and RUNTIME_CHECKLIST.md are separately pinned by the product run.

Runtime NOT_RUN. Human artwork approval false. NON_DISTRIBUTABLE_DEVELOPMENT. Dojo-specific cache/source identity and actual mode6 early animated overlay remain unverified. Prior three-file exclusions do not establish this group's identity. See RUNTIME_CHECKLIST.md for exact established FES/code route, unknown entry conditions and representative long/ampersand/short-name tests. No runtime/UI/focus/input/xemu/HDD/EEPROM/title/upload actions were taken. Current project selection/docs were not changed.
'''.format(artifact=str(iso.relative_to(R)),sha=m['sha256'],size=m['bytes'],files=v['files'],dirs=v['directories'],changed=v['changed_files_from_source'],unchanged=v['unchanged_files_from_source'],delta=', '.join(v['changed_files_from_011']),faults=t['controls'])
put(W/'FINAL_REPORT.md',text.encode('utf-8'))
files={str(p.relative_to(R)).replace('\\','/'):H(p) for folder in [W,B] for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='PACKAGE_FREEZE.json'}
freeze=dict(status='FROZEN_PRODUCER_PASS',classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',human_artwork_approval=False,independent_final_image_review='PENDING',files=files)
put(W/'PACKAGE_FREEZE.json',(json.dumps(freeze,indent=2)+'\n').encode())
print(json.dumps(dict(artifact=str(iso),sha256=m['sha256'],bytes=m['bytes'],changed_from_original=v['changed_files_from_source'],unchanged_from_original=v['unchanged_files_from_source'],fault_controls=t['controls'],freeze_sha256=H(W/'PACKAGE_FREEZE.json'),report_sha256=H(W/'FINAL_REPORT.md'))))
