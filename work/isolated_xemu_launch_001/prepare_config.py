from pathlib import Path
import json,hashlib,shutil,os,stat,tomllib,struct
R=Path(__file__).resolve().parent;I=R/'instance';P=R.parent.parent
paths=dict(root=str(I),executable=str(I/'xemu.exe'),config=str(I/'xemu.toml'),hdd=str(I/'hdd.qcow2'),eeprom=str(I/'eeprom.bin'),iso=str(I/'selected017.iso'),bios=str(I/'bios.bin'),bootrom=str(I/'mcpx.bin'),log=str(I/'xemu.log'))
cfg=f'''[general]
show_welcome = false
screenshot_dir = '{I / 'screenshots'}'
games_dir = '{I / 'games'}'
skip_boot_anim = false
[general.updates]
check = false
[general.snapshots.shortcuts]
f5 = ''
f6 = ''
f7 = ''
f8 = ''
[input]
auto_bind = false
allow_vibration = false
background_input_capture = false
[input.bindings]
port1 = ''
port2 = ''
port3 = ''
port4 = ''
[display]
renderer = 'OPENGL'
setup_nvidia_profile = false
[display.window]
startup_size = '640x480'
fullscreen_on_startup = false
fullscreen_exclusive = false
[display.ui]
hide_cursor = false
[audio]
volume_limit = 0.0
[net]
enable = false
[sys]
mem_limit = '128'
[sys.files]
bootrom_path = '{paths['bootrom']}'
flashrom_path = '{paths['bios']}'
eeprom_path = '{paths['eeprom']}'
hdd_path = '{paths['hdd']}'
dvd_path = '{paths['iso']}'
[perf]
cache_shaders = false
'''
tomllib.loads(cfg)
(I/'xemu.toml').write_text(cfg,encoding='utf-8');(I/'games').mkdir(exist_ok=True)
# Only synthetic EEG source, never the installed/user EEPROM.
src=P/'work/disposable_eeprom_offline_001/test_eeprom_r1.bin';data=src.read_bytes();assert hashlib.sha256(data).hexdigest()=='05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62'
with (I/'eeprom.bin').open('xb') as f:f.write(data)
for name in ['selected017.iso','bios.bin','mcpx.bin']:(I/name).chmod(stat.S_IREAD)
manifest=json.loads((R/'PREPARED_ASSETS.json').read_text())
for name in ['xemu.toml','eeprom.bin']:
 f=I/name;manifest.append(dict(destination=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),size=f.stat().st_size,hardlinks=f.stat().st_nlink,source=str(src) if name=='eeprom.bin' else 'authored isolated configuration'))
(R/'PREPARED_ASSETS.json').write_text(json.dumps(manifest,indent=2))
readiness=dict(status='FILE_PREPARATION_ONLY_NOT_RUN',paths=paths,port=43217,blockers=['Final dashboard-free storage derivative and validation report pending','Independent final controller/preparation review pending','Current runtime scope covering visible UI, VM pause and own-instance termination must be established by parent; no approval fabricated'],ui='Real SDL/OpenGL window expected; foreground/dialog potential remains. No hide/minimize/headless claim.',audio='Source-grounded guest stream gain 0; device initialization and system/error sound noninterference are not guaranteed.',input='No bound Xbox ports; auto-bind and background input disabled. SDL GUI can still receive focused input; no user input actions by controller.')
(R/'READINESS.json').write_text(json.dumps(readiness,indent=2))
records=[]
for f in (R/'source').iterdir():records.append(dict(file=f.name,url='https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/'+f.name.replace('__','/'),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(R/'SOURCE_PINS.json').write_text(json.dumps(records,indent=2))
print('Config parsed. Synthetic EEPROM copied exclusively. ISO copy read-only. No runtime.')
