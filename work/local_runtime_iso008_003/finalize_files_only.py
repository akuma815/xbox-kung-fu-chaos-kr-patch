import pathlib,json,hashlib,datetime
r=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_003'); a=json.loads((r/'prepared_inputs.json').read_text()); items=a['originals']+[a['source_002_hdd']]
c=r.parent/'cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2'
items.append(dict(path=str(c),sha256='5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd'))
o=[]
for e in items:
 p=pathlib.Path(e['path']); s=p.stat()
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 t=p.stat(); o.append(dict(path=str(p),size=t.st_size,mtime_ns=t.st_mtime_ns,sha256=h,matches_expected=h==e['sha256'],stable_during_read=(s.st_size,s.st_mtime_ns)==(t.st_size,t.st_mtime_ns)))
(r/'protected_files_check.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='Read-only protected originals and preserved baselines only; no live003 media parsed or hashed',files=o),indent=2))
print(json.dumps({'all_match':all(e['matches_expected'] for e in o),'files':len(o)}))
