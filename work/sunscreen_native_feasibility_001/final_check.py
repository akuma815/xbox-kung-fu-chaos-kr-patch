from pathlib import Path
import hashlib,json,subprocess,sys
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
paths=sorted(list(O.glob('mip*.png'))+list(O.glob('mip*.bc3')))
before={p.name:H(p.read_bytes()) for p in paths}
subprocess.run([sys.executable,'-B',str(O/'verify_and_test.py')],check=True,capture_output=True)
after={p.name:H(p.read_bytes()) for p in paths};assert before==after
p=R/'build/poc_integrated_1014_014/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_Dev_014.iso'
st=p.stat();h=hashlib.sha256()
with p.open('rb') as f:
 while block:=f.read(8*1024*1024):h.update(block)
assert h.hexdigest()=='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307'
assert (st.st_size,st.st_mtime_ns)==(p.stat().st_size,p.stat().st_mtime_ns)
e=dict(repeat_count=2,all_repeated_artifacts_identical=True,repeated_artifact_count=len(paths),artifact_hashes=after,current014_whole_sha256=h.hexdigest(),current014_size=st.st_size,current014_mtime_ns=st.st_mtime_ns,source_whole_iso_hash_recomputed=False,complete_native_emitted=False,selected=False)
(O/'final_verification.json').write_text(json.dumps(e,indent=2),encoding='utf8')
manifest={p.name:H(p.read_bytes()) for p in O.iterdir() if p.is_file() and p.name not in ['artifact_manifest.json','run_stdout.json']}
(O/'artifact_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
assert all(H((O/p).read_bytes())==h for p,h in manifest.items())
print(json.dumps(dict(repeated=len(paths),current014=h.hexdigest(),manifest_sha256=H((O/'artifact_manifest.json').read_bytes()),report_sha256=H((O/'REPORT.md').read_bytes()))))
