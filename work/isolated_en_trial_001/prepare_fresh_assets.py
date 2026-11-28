from pathlib import Path
import hashlib,json,shutil,stat,tomllib
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');R=P/'work/isolated_en_trial_001';I=R/'instance'
I.mkdir();(I/'games').mkdir();(I/'screenshots').mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(p):
 for a in (p,*p.parents):
  if a.exists() and a.lstat().st_file_attributes&0x400:raise ValueError('Reparse '+str(a))
 if p.exists() and p.is_file() and p.stat().st_nlink!=1:raise ValueError('Hardlink '+str(p))
assets=[(Path(r'H:\xemu-win-release\xemu.exe'),'xemu.exe','7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7',True),(Path(r'H:\xemu-win-release\bios_retail_4627.bin'),'bios.bin','3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c',True),(Path(r'H:\xemu-win-release\mcpx_1.0.bin'),'mcpx.bin','e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335',True),(P/'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso','selected017.iso','36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4',True),(P/'work/dashboard_free_hdd_candidate_001/xbox_hdd_no_dashboard.qcow2','hdd.qcow2','032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d',False),(P/'work/dashboard_free_hdd_candidate_001/test_eeprom_r1_disposable.bin','eeprom.bin','05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62',False)]
records=[]
for src,name,expected,readonly in assets:
 safe(src);assert sha(src)==expected;dst=I/name
 with src.open('rb') as f,dst.open('xb') as o:shutil.copyfileobj(f,o,8*1024*1024)
 if readonly:dst.chmod(stat.S_IREAD)
 safe(dst);assert sha(dst)==expected
 s=src.stat();d=dst.stat();assert (s.st_dev,s.st_ino)!=(d.st_dev,d.st_ino)
 records.append(dict(source=str(src),destination=str(dst),sha256=expected,size=d.st_size,source_file_id=s.st_ino,destination_file_id=d.st_ino,device=d.st_dev,hardlinks=d.st_nlink,readonly=readonly))
# Source-bound authored template only, not installed or used config.
source=(P/'work/isolated_xemu_launch_001/prepare_config.py').read_text()
start=source.index("cfg=f'''")+len("cfg=f'''");end=source.index("'''",start)
paths=dict(root=str(I),executable=str(I/'xemu.exe'),config=str(I/'xemu.toml'),hdd=str(I/'hdd.qcow2'),eeprom=str(I/'eeprom.bin'),iso=str(I/'selected017.iso'),bios=str(I/'bios.bin'),bootrom=str(I/'mcpx.bin'),log=str(I/'xemu.log'))
cfg=eval("f'''"+source[start:end]+"'''",{'I':I,'paths':paths});tomllib.loads(cfg)
with (I/'xemu.toml').open('x',encoding='utf-8') as f:f.write(cfg)
d=(I/'xemu.toml').stat();records.append(dict(source='authored from pinned preparation source, never used config',destination=str(I/'xemu.toml'),sha256=sha(I/'xemu.toml'),size=d.st_size,destination_file_id=d.st_ino,device=d.st_dev,hardlinks=d.st_nlink,readonly=False))
(R/'PREPARED_ASSETS.json').write_text(json.dumps(records,indent=2))
ready=dict(status='PREPARING_NOT_RUN',paths=paths,port=43217,blockers=['EN protocol freeze/review and complete owner integration pending','Independent preparation binding review pending','Fresh current user authorization required'],ui='Real SDL/OpenGL window may appear and take focus or show dialogs; hidden launch is not a guarantee.',audio='Guest volume_limit=0.0; device initialization and system/error sounds are not guaranteed silent.',input='No automatic/controller bindings or background input capture; focused GUI may receive user input. No automation input.',launch_total_seconds=90,protocol_max_seconds=65,cleanup_reserve_seconds=10,runtime_authorized=False,runtime_run=False)
(R/'READINESS.json').write_text(json.dumps(ready,indent=2))
(R/'PREPARATION_FACTS.json').write_text(json.dumps(dict(status='FRESH_INPUTS_PREPARED_NOT_RUN',normal_copies=True,used_instance_read=False,original_save_read=False,original_config_read=False,preparation_template_sha256=sha(P/'work/isolated_xemu_launch_001/prepare_config.py'),assets=6,iso017_only=True),indent=2))
print('Fresh assets prepared and verified, no runtime.')
