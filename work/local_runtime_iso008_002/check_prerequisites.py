import pathlib,json,hashlib,datetime,urllib.request
r=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_002'); old=r.parent/'local_runtime_iso008_001'
before=json.loads((old/'original_before.json').read_text()); result=[]
for b in before:
 p=pathlib.Path(b['path']); s=p.stat()
 with p.open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
 e=p.stat(); result.append(dict(path=str(p),size=e.st_size,mtime_ns=e.st_mtime_ns,sha256=h,matches_001_before=h==b['sha256'],stable_during_read=(s.st_mtime_ns,s.st_size)==(e.st_mtime_ns,e.st_size)))
(r/'original_before.json').write_text(json.dumps(dict(recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=result),indent=2))
url='https://raw.githubusercontent.com/xemu-project/xemu/v0.8.136/config_spec.yml'
s=urllib.request.urlopen(url).read().decode(); lines=s.splitlines()
indices=[i for i,l in enumerate(lines) if 'auto_bind' in l]
excerpt='\n\n'.join('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-5),min(len(lines),i+8))) for i in indices)
(r/'auto_bind_source.txt').write_text(url+'\n'+excerpt,encoding='utf-8')
print(json.dumps({'originals':result,'source_excerpt':excerpt},indent=2))
