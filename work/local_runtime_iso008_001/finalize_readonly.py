import pathlib,json,hashlib,datetime
r=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_001')
before=json.loads((r/'original_before.json').read_text())
results=[]
for entry in before:
 p=pathlib.Path(entry['path'])
 try:
  s0=p.stat()
  with p.open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
  s1=p.stat()
  results.append(dict(path=str(p),size=s1.st_size,mtime_ns=s1.st_mtime_ns,sha256=h,same_sha256=h==entry['sha256'],same_size=s1.st_size==entry['size'],same_mtime=s1.st_mtime_ns==entry['mtime_ns'],stable_during_read=s0.st_size==s1.st_size and s0.st_mtime_ns==s1.st_mtime_ns))
 except Exception as e: results.append(dict(path=str(p),error=str(e)))
(r/'original_after.json').write_text(json.dumps(dict(recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='Read-only file hashing; no process query or GUI interaction',files=results),indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
