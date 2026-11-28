from pathlib import Path
import json,hashlib,shutil,struct
R=Path(__file__).resolve().parent;I=R/'instance';S=R.parent/'dashboard_free_hdd_candidate_001'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(p):
 for a in [p,*p.parents]:
  if a.exists() and a.lstat().st_file_attributes & 0x400:raise ValueError('Reparse '+str(a))
 if p.is_file() and p.stat().st_nlink!=1:raise ValueError('Hardlink '+str(p))
manifest=json.loads((R/'PREPARED_ASSETS.json').read_text())
for sn,dn,expected,size in [('xbox_hdd_no_dashboard.qcow2','hdd.qcow2','032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d',4521984),('test_eeprom_r1_disposable.bin','eeprom.bin','05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62',256)]:
 src=S/sn;dst=I/dn;safe(src);safe(dst);assert src.stat().st_size==size and digest(src)==expected
 # EEPROM destination is the package's own unrun synthetic copy, same bytes.
 if dst.exists():assert dn=='eeprom.bin' and digest(dst)==expected
 else:
  with src.open('rb') as f,dst.open('xb') as o:shutil.copyfileobj(f,o)
 safe(dst);assert digest(dst)==expected and src.stat().st_ino!=dst.stat().st_ino
 manifest=[x for x in manifest if x['destination']!=str(dst)]
 manifest.append(dict(source=str(src),destination=str(dst),sha256=expected,size=size,hardlinks=dst.stat().st_nlink,source_file_id=src.stat().st_ino,destination_file_id=dst.stat().st_ino))
h=(I/'hdd.qcow2').read_bytes()[:104];assert h[:4]==b'QFI\xfb';assert struct.unpack_from('>Q',h,8)[0]==0 and struct.unpack_from('>I',h,16)[0]==0;assert struct.unpack_from('>I',h,60)[0]==0
(R/'PREPARED_ASSETS.json').write_text(json.dumps(manifest,indent=2));ready=json.loads((R/'READINESS.json').read_text());ready['blockers']=ready['blockers'][1:];ready['storage']='Dedicated verified byte copies; no backing and no snapshots; boot/locking compatibility not runtime tested.';(R/'READINESS.json').write_text(json.dumps(ready,indent=2))
print('Final storage copied/verified. No emulator or live APIs invoked.')
