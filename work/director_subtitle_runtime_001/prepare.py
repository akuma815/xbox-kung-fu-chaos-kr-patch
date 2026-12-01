"""Prepare a disposable xemu instance for a manual (user-played) ISO019 subtitle check. Does NOT launch.
Copies: xemu.exe/BIOS/MCPX (from H:\\xemu-win-release, same pinned files as earlier trials), fresh dashboard-free HDD
and disposable synthetic EEPROM (work/dashboard_free_hdd_candidate_001), ISO019. Writes an authored xemu.toml.
Never reads the user's HDD, EEPROM, saves or xemu.toml.
usage: python -B prepare.py [--audio] [--input keyboard|auto]"""
import sys, hashlib, shutil, stat, json, tomllib
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = HERE.parents[1]
I = HERE / (sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else 'instance')
audio = '--audio' in sys.argv
inp = sys.argv[sys.argv.index('--input') + 1] if '--input' in sys.argv else 'auto'
BUILD = sys.argv[sys.argv.index('--build') + 1] if '--build' in sys.argv else 'poc_director_intro_sub_019'
ISO = P / 'build' / BUILD / 'KungFuChaos_Integrated1014_DirectorIntroSub_Dev_019.iso'
ISO_SHA = {'poc_director_intro_sub_019': 'ab3fcac2866cc1734183bb466b7093a6e8356a2d33e4c7f8c581eec6a3dc765c', 'poc_director_intro_sub_019b': '55c8fa1e608497ed9b24619ca4221fac07bcc991b7c8e7f6218c293091ed9890', 'poc_director_intro_sub_019c': 'c384ecef98006282270f92be8af6c551cd9c8e113e25de26478578fa78454b64', 'poc_director_intro_sub_019d': '513312f76a62cf2685aeb583b3ed8ef391d9ccb3a38e17eeaa4f8ec049d435f3', 'poc_director_intro_sub_019e': '6ecac26b12cec30d11680ad1cd71ad72380463b2e86ebad216fbb43e384082af', 'poc_director_intro_sub_019f': '74527283ac6bba098d127438acb97da09b5d095d0dca4a385940efc7de6dabec', 'poc_director_intro_sub_019g': 'ed2842aa7a0860799245fc0d0ea9b5502b082f99c83e9816d3b1285782c53b7c', 'poc_director_intro_sub_019h': '4f42be21ada3410529880de631a50fc16c6f5cf3d5c70cbd298c91b993339b3d', 'poc_director_intro_sub_019i': '0e72b91999cf7a80c71edcfaec362e88b719ee684c75756a872c933e9dc95a22', 'poc_director_intro_sub_019j': 'dc9705cc47901e69bbb6dcc7b38f8d300d65eaaffdd2f0a1c8ab9b5982fc69a8', 'poc_director_intro_sub_019k': '01c98292d86ce6c316936849d4733ec54842a8fa29054c44386e40e883eb6dbc', 'poc_director_intro_sub_019l': '8ce73ff7e9aed850fad0135e0096182dc6a1a017f2f51a7e4b761d9a8149bf93', 'poc_director_intro_sub_019m': 'd06779e41bc04323580a5c506e0087279965996b42f81ef2128ad1629c9223a2', 'poc_director_intro_sub_019n': '6c1e9b809615358f7dd88e5dc24b53924ec1a7e22184b74e5d0fbedc0b938c40', 'poc_director_intro_sub_019o': '81a38c04d3a3cfcd781a872cb9ebdb0b1c17b4fcd9d5ab1b5e7802ec6a119b31', 'poc_director_intro_sub_019p': '2a5a727867015abe9903e5716e0ebd95078578efbdc7de5357697e8bc0e252ab', 'kfc_kr_v1.0': '6c79b1fd4ae186759a192ea50e33cabf8a83fd18ae49f8dfeb95253a3fadde46'}[BUILD]
ASSETS = [
    (Path(r'H:\xemu-win-release\xemu.exe'), 'xemu.exe', '7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7', True),
    (Path(r'H:\xemu-win-release\bios_retail_4627.bin'), 'bios.bin', '3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c', True),
    (Path(r'H:\xemu-win-release\mcpx_1.0.bin'), 'mcpx.bin', 'e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335', True),
    (ISO, 'iso019.iso', ISO_SHA, True),
    (P / 'work/dashboard_free_hdd_candidate_001/xbox_hdd_no_dashboard.qcow2', 'hdd.qcow2', '032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d', False),
    (P / 'work/dashboard_free_hdd_candidate_001/test_eeprom_r1_disposable.bin', 'eeprom.bin', '05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62', False),
]
for bad in ('xbox_hdd.qcow2', 'eeprom.bin', 'xemu.toml'):
    assert not any(str(s).lower() == str(Path(r'H:\xemu-win-release') / bad).lower() for s, *_ in ASSETS), 'protected file'


def sha(p):
    with open(p, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


I.mkdir(exist_ok=False); (I / 'screenshots').mkdir(); (I / 'games').mkdir()
rec = []
for src, name, h, ro in ASSETS:
    assert sha(src) == h, 'identity ' + str(src)
    dst = I / name
    with open(src, 'rb') as f, open(dst, 'xb') as o: shutil.copyfileobj(f, o, 8 << 20)
    assert sha(dst) == h, 'copy ' + name
    if ro: dst.chmod(stat.S_IREAD)
    rec.append(dict(source=str(src), dest=name, sha256=h))
q = lambda p: str(p).replace('\\', '/')
binding = "port1 = 'keyboard'" if inp == 'keyboard' else "port1 = ''"
cfg = f"""[general]
show_welcome = false
screenshot_dir = '{q(I / 'screenshots')}'
games_dir = '{q(I / 'games')}'
skip_boot_anim = true
[general.updates]
check = false
[input]
auto_bind = {'false' if inp == 'keyboard' else 'true'}
allow_vibration = false
background_input_capture = false
[input.bindings]
{binding}
[display]
renderer = 'OPENGL'
[display.window]
startup_size = '1280x960'
fullscreen_on_startup = false
[audio]
volume_limit = {'1.0' if audio else '0.0'}
[net]
enable = false
[sys]
mem_limit = '64'
[sys.files]
bootrom_path = '{q(I / 'mcpx.bin')}'
flashrom_path = '{q(I / 'bios.bin')}'
eeprom_path = '{q(I / 'eeprom.bin')}'
hdd_path = '{q(I / 'hdd.qcow2')}'
dvd_path = '{q(I / 'iso019.iso')}'
[perf]
cache_shaders = false
"""
tomllib.loads(cfg)
(I / 'xemu.toml').write_text(cfg, encoding='utf-8')
if '--with-original' in sys.argv:   # release QA: run the English original first on the same fresh HDD (fills the HDD cache)
    osrc, osha = P / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso', '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
    assert sha(osrc) == osha, 'original identity'
    with open(osrc, 'rb') as f, open(I / 'en.iso', 'xb') as o: shutil.copyfileobj(f, o, 8 << 20)
    assert sha(I / 'en.iso') == osha, 'copy en.iso'
    (I / 'en.iso').chmod(stat.S_IREAD)
    ecfg = cfg.replace(q(I / 'iso019.iso'), q(I / 'en.iso')); assert ecfg != cfg; tomllib.loads(ecfg)
    (I / 'xemu_en.toml').write_text(ecfg, encoding='utf-8')
    rec.append(dict(source=str(osrc), dest='en.iso', sha256=osha))
(I.parent / ('PREPARED_' + I.name + '.json')).write_text(json.dumps(dict(status='PREPARED_NOT_RUN', audio=audio, input=inp, assets=rec,
    launch=[q(I / 'xemu.exe'), '-config_path', q(I / 'xemu.toml')]), indent=1) + '\n', encoding='utf-8')
print('prepared', I)
