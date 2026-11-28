"""Read ONLY newly prepared destination inputs. Never reads recorded source paths."""
from pathlib import Path
import json,hashlib,struct,tomllib
ROOT=Path(__file__).resolve().parents[2]/'work/isolated_en_trial_002'
ready=json.loads((ROOT/'READINESS.json').read_text());assets=json.loads((ROOT/'PREPARED_ASSETS.json').read_text())
instance=Path(ready['paths']['root']);identities=set();rows=[]
for item in assets:
 p=Path(item['destination']);assert p.parent==instance
 for a in (p,*p.parents):assert not a.lstat().st_file_attributes&0x400
 before=p.stat();assert before.st_nlink==1
 assert (before.st_dev,before.st_ino)==(item['device'],item['destination_file_id'])
 assert (before.st_dev,before.st_ino) not in identities;identities.add((before.st_dev,before.st_ino))
 assert bool(before.st_file_attributes&1)==item['readonly']
 assert before.st_size==item['size']
 with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 after=p.stat();assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns)
 assert digest==item['sha256'];assert item.get('source_file_id')!=before.st_ino
 rows.append({'destination_name':p.name,'bytes':before.st_size,'sha256':digest,'distinct_normal_file':True})
with (instance/'hdd.qcow2').open('rb') as f:h=f.read(104)
assert h[:4]==b'QFI\xfb';assert struct.unpack_from('>Q',h,8)[0]==0;assert struct.unpack_from('>I',h,16)[0]==0;assert struct.unpack_from('>I',h,60)[0]==0
cfg=tomllib.loads((instance/'xemu.toml').read_text())
for k,n in [('bootrom_path','bootrom'),('flashrom_path','bios'),('hdd_path','hdd'),('eeprom_path','eeprom'),('dvd_path','iso')]:assert cfg['sys']['files'][k]==ready['paths'][n]
assert not cfg['net']['enable'] and not cfg['general']['updates']['check'] and not cfg['perf']['cache_shaders']
assert cfg['audio']['volume_limit']==0 and not cfg['input']['auto_bind'] and not cfg['input']['background_input_capture']
assert all(v=='' for v in cfg['input']['bindings'].values())
for folder in (ROOT,instance):
 for n in ('CURRENT_AUTHORIZATION.json','ATTEMPT_STARTED.json','CONTROLLER_ENTERED.json','CONSUMED.json'):assert not (folder/n).exists()
for n in ('games','screenshots'):assert list((instance/n).iterdir())==[]
assert {p.name for p in instance.iterdir() if p.is_file()}=={Path(a['destination']).name for a in assets}
result={'status':'NEW_PREPARED_INPUTS_VERIFIED_NOT_RUN','source_paths_read':False,'authorized':False,'rows':rows,'no_authorization_or_attempt_markers':True}
(Path(__file__).resolve().parent/'INPUT_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
