import pathlib,hashlib,json,shutil,datetime
r=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_002'); p=r.parent.parent; x=pathlib.Path(r'H:\xemu-win-release')
for d in ['screenshots','temp']: (r/d).mkdir(exist_ok=True)
def pin(f):
 s=f.stat()
 with f.open('rb') as z:h=hashlib.file_digest(z,'sha256').hexdigest()
 return dict(path=str(f),size=s.st_size,mtime_ns=s.st_mtime_ns,sha256=h)
src=p/'work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2'; dst=r/'hdd.runtime.qcow2'; ee=r/'eeprom.local.bin'; cfg=r/'xemu.toml'
assert not any(z.exists() for z in [dst,ee,cfg]),'Will not overwrite prepared files'
a=pin(src); assert a['size']==1542979584 and a['sha256']=='5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd'
shutil.copy2(src,dst); b=pin(dst); assert a['sha256']==b['sha256']
shutil.copy2(x/'eeprom.bin',ee); e=pin(ee); assert e['sha256']==pin(x/'eeprom.bin')['sha256']
iso=p/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
c=f'''[general]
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
cfg.write_text(c,encoding='utf-8')
(r/'prepared_inputs.json').write_text(json.dumps(dict(prepared_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),candidate=a,runtime_copy=b,eeprom_copy=e,config=pin(cfg),status='PREPARED_NOT_LAUNCHED_WAITING_FOR_INDEPENDENT_PASS'),indent=2),encoding='utf-8')
print('Runtime HDD copy, EEPROM copy and supported isolated config prepared. No emulator launch.')
