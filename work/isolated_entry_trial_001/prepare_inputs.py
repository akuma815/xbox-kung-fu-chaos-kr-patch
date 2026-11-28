from pathlib import Path
import ast,hashlib,json,shutil,stat,struct,tomllib
R=Path(__file__).resolve().parent; W=R.parent; I=R/'instance'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(p):
 for a in (p,*p.parents):
  if a.exists() and a.lstat().st_file_attributes & 0x400:raise ValueError('Reparse: '+str(a))
 if p.exists() and p.is_file() and (p.stat().st_nlink!=1 or not stat.S_ISREG(p.stat().st_mode)):raise ValueError('Not regular unique file')
def write(n,v):(R/n).write_text(json.dumps(v,indent=2),encoding='utf-8')
assert not I.exists(); safe(R)
old=json.loads((W/'isolated_xemu_launch_003/PREPARED_ASSETS.json').read_text())
assets=[]
for x in old[:4]:
 src=Path(x['destination']);safe(src);s=src.stat()
 assert s.st_ino==x['destination_file_id'] and s.st_file_attributes & 1 and s.st_size==x['size']
 assert sha(src)==x['sha256'];assets.append((src,src.name,x['sha256'],True))
base=W/'dashboard_free_hdd_candidate_001'
assets += [(base/'xbox_hdd_no_dashboard.qcow2','hdd.qcow2','032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d',False),(base/'test_eeprom_r1_disposable.bin','eeprom.bin','05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62',False)]
for src,name,h,ro in assets:safe(src);assert sha(src)==h
free=shutil.disk_usage(R).free;size=sum(x[0].stat().st_size for x in assets)
assert free-size>20*1024**3,(free,size)
I.mkdir();(I/'screenshots').mkdir();(I/'games').mkdir();records=[]
for src,name,h,ro in assets:
 dst=I/name
 with src.open('rb') as f,dst.open('xb') as o:shutil.copyfileobj(f,o,8*1024*1024)
 if ro:dst.chmod(stat.S_IREAD)
 safe(dst);assert sha(dst)==h and dst.stat().st_ino!=src.stat().st_ino
 records.append(dict(source=str(src),destination=str(dst),sha256=h,size=dst.stat().st_size,readonly=ro,source_file_id=src.stat().st_ino,destination_file_id=dst.stat().st_ino,device=dst.stat().st_dev,hardlinks=1))
with (I/'hdd.qcow2').open('rb') as f:h=f.read(104)
assert h[:4]==b'QFI\xfb' and not struct.unpack_from('>Q',h,8)[0] and not struct.unpack_from('>I',h,16)[0] and not struct.unpack_from('>I',h,60)[0]
source=W/'isolated_xemu_launch_001/prepare_config.py';assert sha(source)=='ca3d08bd0c470548e322287ca52b6fb383b8da2a71bc7a7512f10cc412e1cb59'
paths=dict(root=str(I),executable=str(I/'xemu.exe'),config=str(I/'xemu.toml'),hdd=str(I/'hdd.qcow2'),eeprom=str(I/'eeprom.bin'),iso=str(I/'selected017.iso'),bios=str(I/'bios.bin'),bootrom=str(I/'mcpx.bin'),log=str(I/'xemu.log'))
node=next(n.value for n in ast.parse(source.read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cfg' for t in n.targets))
cfg=eval(compile(ast.Expression(node),str(source),'eval'),{'__builtins__':{}},{'I':I,'paths':paths});tomllib.loads(cfg)
(I/'xemu.toml').write_text(cfg,encoding='utf-8');p=I/'xemu.toml';records.append(dict(source='Pinned prepare_config.py cfg AST only; no original script execution',destination=str(p),sha256=sha(p),size=p.stat().st_size,readonly=False,destination_file_id=p.stat().st_ino,device=p.stat().st_dev,hardlinks=1))
write('PREPARED_ASSETS.json',records)
producer=W/'entry_identity_probe_001';assert sha(producer/'PACKAGE_FREEZE.json')=='9c2f5152a056e0da239065b3e04e10b7c9807a37575f44f5c371f32684414e2f'
frozen=json.loads((producer/'PACKAGE_FREEZE.json').read_text())['files']
for n in ('owner_controller.py','windows_owned_transport.py','discovery_adapter.py','entry_probe.py','input_pins.json'):
 b=(producer/n).read_bytes();assert hashlib.sha256(b).hexdigest()==frozen[n];(R/n).write_bytes(b)
write('READINESS.json',dict(status='FILE_PREPARED_NOT_RUN_NO_AUTHORITY',paths=paths,port=43217,blockers=[],activation_conditions=['Independent preparation binding PASS and exact review digest supplied by trusted caller','Real current task-scope verifier with actual message ID and transcript; no live CLI'],ui='A real SDL/OpenGL window may appear and take focus. No hidden/headless or noninterference claim.',audio='Guest gain 0 only; no device/system-sound guarantee.',input='All Xbox ports empty; auto-bind/background capture/vibration off. No user input actions.'))
write('PREPARATION_FACTS.json',dict(runtime_executed=False,free_bytes_before=free,copy_bytes=size,free_bytes_after=shutil.disk_usage(R).free,config_source=str(source),config_source_sha256=sha(source),immutable_source_after_sha256={str(s):sha(s) for s,_,_,_ in assets},fresh_instance=True))
print('Prepared fresh unused inputs; no runtime. Free after:',shutil.disk_usage(R).free)
