import pathlib, hashlib, json, shutil, datetime
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); r=p/'work/local_runtime_iso008_001'; x=pathlib.Path(r'H:\xemu-win-release')
def pin(f):
 s=f.stat(); h=hashlib.file_digest(f.open('rb'),'sha256').hexdigest(); return dict(path=str(f),size=s.st_size,mtime_ns=s.st_mtime_ns,sha256=h)
files=[x/n for n in ['xemu.exe','xemu.toml','xbox_hdd.qcow2','eeprom.bin','mcpx_1.0.bin','bios_retail_4627.bin']]
iso=p/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
before=[pin(f) for f in files]; target=pin(iso)
assert target['size']==3482644480 and target['sha256']=='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56'
assert before[4]['sha256']=='e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335'
assert before[5]['sha256']=='3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c'
(r/'original_before.json').write_text(json.dumps(before,indent=2))
(r/'target_identity.json').write_text(json.dumps(target,indent=2))
for src,name in [(x/'xbox_hdd.qcow2','hdd.local.qcow2'),(x/'eeprom.bin','eeprom.local.bin')]:
 shutil.copy2(src,r/name); assert pin(src)['sha256']==pin(r/name)['sha256']
cfg=f'''[general]
show_welcome = false
screenshot_dir = '{r / 'screenshots'}'
skip_boot_anim = true
[general.updates]
check = false
[input.bindings]
port1_driver = 'usb-xbox-gamepad'
port1 = 'keyboard'
port2 = ''
port3 = ''
port4 = ''
[display]
renderer = 'VULKAN'
setup_nvidia_profile = false
[display.vulkan]
preferred_physical_device = 'AMD Radeon RX 9070 XT'
[display.quality]
surface_scale = 1
[display.window]
startup_size = '640x480'
fullscreen = false
vsync = false
[audio]
use_dsp = true
[sys]
mem_limit = '128'
[sys.files]
bootrom_path = '{x / 'mcpx_1.0.bin'}'
flashrom_path = '{x / 'bios_retail_4627.bin'}'
eeprom_path = '{r / 'eeprom.local.bin'}'
hdd_path = '{r / 'hdd.local.qcow2'}'
dvd_path = '{iso}'
[perf]
cache_shaders = false
'''
(r/'xemu.toml').write_text(cfg)
(r/'config_before.json').write_text(json.dumps(pin(r/'xemu.toml'),indent=2))
print(json.dumps({'target':target,'ready':True,'config':str(r/'xemu.toml')}))
