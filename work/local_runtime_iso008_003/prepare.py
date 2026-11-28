import pathlib,json,hashlib,shutil,datetime
r=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_003'); p=r.parent.parent; x=pathlib.Path(r'H:\xemu-win-release')
def pin(f):
 s=f.stat()
 with f.open('rb') as z:h=hashlib.file_digest(z,'sha256').hexdigest()
 return dict(path=str(f),size=s.st_size,mtime_ns=s.st_mtime_ns,sha256=h)
src=r.parent/'local_runtime_iso008_002/hdd.runtime.qcow2'; a=pin(src); assert a['sha256']=='3e7df4e53dcc0f6db5239269d2721e6562436b02d322b09a938b087601a14dea'
dst=r/'hdd.runtime.qcow2'; assert not dst.exists(); shutil.copy2(src,dst); b=pin(dst); assert a['sha256']==b['sha256']
ee=r/'eeprom.local.bin'; shutil.copy2(x/'eeprom.bin',ee); assert pin(ee)['sha256']==pin(x/'eeprom.bin')['sha256']
iso=p/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'; t=pin(iso); assert t['size']==3482644480 and t['sha256']=='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56'
for d in ['screenshots','temp']:(r/d).mkdir()
c=(r.parent/'local_runtime_iso008_002/prepare_run.py').read_text()
cfg=f'''[general]
show_welcome = false
screenshot_dir = '{r / 'screenshots'}'
skip_boot_anim = true
[general.updates]
check = false
[input]
auto_bind = false
background_input_capture = false
[input.bindings]
port1_driver = 'usb-xbox-gamepad'
port1 = '0300fa675e0400008e02000010017801'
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
vsync = false
[audio]
use_dsp = true
[sys]
mem_limit = '128'
[sys.files]
bootrom_path = '{x / 'mcpx_1.0.bin'}'
flashrom_path = '{x / 'bios_retail_4627.bin'}'
eeprom_path = '{ee}'
hdd_path = '{dst}'
dvd_path = '{iso}'
[perf]
cache_shaders = false
'''
(r/'xemu.toml').write_text(cfg)
originals=[pin(x/n) for n in ['xemu.exe','xemu.toml','xbox_hdd.qcow2','eeprom.bin','mcpx_1.0.bin','bios_retail_4627.bin']]
(r/'prepared_inputs.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_002_hdd=a,runtime_copy=b,iso=t,eeprom_copy=pin(ee),config=pin(r/'xemu.toml'),originals=originals),indent=2))
print('Prepared003 fullcopy and full ISO008 hash verified; source002 preserved.')
