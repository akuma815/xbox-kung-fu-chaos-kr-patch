"""Offline binding harness for isolated_en_trial_005 (scratch copy only).
Adapted from the bind004 harness; independent checks added.
Never launches anything; never calls activate(), run_once() or any main();
never spawns the package's runners. Usage: python3 -I harness_005.py <work_review dir>"""
import sys, json, hashlib, types, shutil, os, copy, struct, tomllib, re
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()          # scratch work_review dir
TREE = BASE / 'tree'
PKG = TREE / 'work' / 'isolated_en_trial_005'
P004 = TREE / 'work' / 'isolated_en_trial_004'
FREEZE_SHA = 'df5b55e63df4980740e549998cb681e1f0910c5a9f08e868e825b35aaa469120'
CODE_FREEZE_SHA = 'a61edd2e12ad7dc1b958cc1bab88a16bcc169243cf24b06aa1b79fef298a1e97'
FREEZE_004 = 'e6f1ddc6226f3e3dcde74b49a3ea2fadd5e8347b2d85c7ed426991fdb87fe10a'
FREEZE_003 = '36033c1e811653a3fed3abb6d1b2d1bae7451e547e1ae33ada5c52b93a8aa2ec'
ISO_SHA = '36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4'
ISO_SIZE = 3486926848
WINPROJ = 'G:\\Downloads\\Korean Traslate Project\\Games\\Kung Fu Chaos'
WINROOT = WINPROJ + '\\work\\isolated_en_trial_005\\instance'
APPROVALS_OLD = ['Sentinel_cb39f1077ac48191b52ff709a8e1914e', 'Sentinel_42fd867e35648191b96a095006056c7d',
                 'claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1220KST',
                 'claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1357KST']
SCOPE_005 = ('fresh_iso017_tcg_owned_en_acquisition_once', 'visible_window_possible_no_automated_ui_input',
             'entry_identity_96_bytes_remove_entry_trap_same_channel',
             'retain_existing_seven_selected_registers_and_bounded_control_reply',
             'zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max48_per_run',
             'once_per_txd_stop_0x1947BF_job_name_16_hash_4_max32_then_en_txd_reader_max80',
             'bounded_reader_and_dictionary_breakpoints_metadata_only', 'one_tcp_no_retry_no_reconnect',
             'close_channel_terminate_original_owned_handle_within_90_seconds')
results = []

def rec(name, ok, detail=''):
    results.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(pkg, fname, modname):
    raw = (pkg / fname).read_bytes()
    m = types.ModuleType(modname); m.__file__ = str(pkg / fname)
    exec(compile(raw, m.__file__, 'exec'), m.__dict__)
    return m, raw

def raises(fn, needle):
    try:
        fn()
    except (Exception, SystemExit) as e:
        return needle in str(e), repr(e)[:220]
    return False, 'no exception'

# ================= 1. PACKAGE_FREEZE =================
rec('PACKAGE_FREEZE sha', sha(PKG/'PACKAGE_FREEZE.json') == FREEZE_SHA)
pf = json.loads((PKG/'PACKAGE_FREEZE.json').read_text())
freeze = pf['files']
rec('PACKAGE_FREEZE status PREPARED_NOT_RUN, runtime_permission false', pf['status'] == 'PREPARED_NOT_RUN' and pf['runtime_permission'] is False)
bad = [n for n, h in freeze.items() if sha(PKG/n) != h]
rec('all freeze entries match', not bad, f'{len(freeze)} entries, mismatches={bad}')
root_files = {p.name for p in PKG.iterdir() if p.is_file()}
rec('root file set == freeze list + PACKAGE_FREEZE', root_files == set(freeze) | {'PACKAGE_FREEZE.json'}, sorted(root_files ^ (set(freeze) | {'PACKAGE_FREEZE.json'})))
rec('only subfolder is instance/', {p.name for p in PKG.iterdir() if p.is_dir()} == {'instance'})
mk = re.compile(r'^(CURRENT_AUTHORIZATION|ATTEMPT_STARTED|CONTROLLER_ENTERED|CONSUMED|OUTCOME).*|^runtime_.*\.json$')
hits = [str(p.relative_to(PKG)) for p in PKG.rglob('*') if mk.match(p.name)]
rec('no authorization/attempt/outcome/runtime markers in package or instance', not hits, hits)

# ================= 2. CODE_FREEZE =================
rec('CODE_FREEZE sha == reviewed a61edd2e...1e97', sha(PKG/'CODE_FREEZE.json') == CODE_FREEZE_SHA)
cf = json.loads((PKG/'CODE_FREEZE.json').read_text())
cfd = [n for n, h in cf['files'].items() if freeze.get(n) != h]
rec('all CODE_FREEZE entries equal PACKAGE_FREEZE', len(cf['files']) == 25 and not cfd, f'{len(cf["files"])} entries, diffs={cfd}')
extras = sorted(set(freeze) - set(cf['files']))
EXPECTED_EXTRAS = ['CODE_FREEZE.json', 'PREPARATION_FACTS.json', 'PREPARED_ASSETS.json', 'PREPARE_AND_TEST_001.log',
                   'PREPARE_AND_TEST_ONCE.cmd', 'READINESS.json', 'finalize_readiness.py']
rec('extra freeze entries are preparation records/runners only', extras == sorted(EXPECTED_EXTRAS), extras)
rv = json.loads((TREE/'work/isolated_en_trial_005_review_001/REVIEW_RESULT.json').read_text())
rec('code review PASS_WITH_NOTES bound to CODE_FREEZE sha', rv['verdict'] == 'PASS_WITH_NOTES' and rv['code_freeze_sha256_reviewed'] == CODE_FREEZE_SHA and rv['defects'] == [])
# owner/prepare differ from 004 only by trial id; runner/verify unchanged
for f in ('owner_controller.py', 'prepare_fresh_assets.py'):
    rec(f + ' == 004 except trial id', (PKG/f).read_text().replace('isolated_en_trial_005', 'isolated_en_trial_004') == (P004/f).read_text())
for f in ('run_authorized_once.py', 'verify_package.py'):
    rec(f + ' byte-identical to 004', sha(PKG/f) == sha(P004/f))

# finalize_readiness.py: reproduce on scratch (exec exact bytes in fresh namespace with __file__ in scratch dir)
fin_dir = BASE / 'finalize_sim'; shutil.rmtree(fin_dir, ignore_errors=True); fin_dir.mkdir()
ready_real = json.loads((PKG/'READINESS.json').read_text(encoding='utf-8'))
src = (PKG/'prepare_fresh_assets.py').read_text()
m = re.search(r'^ready=(dict\(.*\))$', src, re.M)
unfinal = eval(m.group(1), {'paths': ready_real['paths'], 'dict': dict})
(fin_dir/'READINESS.json').write_text(json.dumps(unfinal, indent=2), encoding='utf-8')
fraw = (PKG/'finalize_readiness.py').read_bytes()
ns = {'__file__': str(fin_dir/'finalize_readiness.py'), '__name__': '_fin_sim'}
exec(compile(fraw, ns['__file__'], 'exec'), ns)
sim = (fin_dir/'READINESS.json').read_text(encoding='utf-8')
real_norm = (PKG/'READINESS.json').read_bytes().replace(b'\r\n', b'\n').decode('utf-8')
rec('finalize_readiness reproduces READINESS byte-for-byte (CRLF-normalized) from prepare output', sim == real_norm)
# refuses second run / wrong input
ok, d = raises(lambda: exec(compile(fraw, ns['__file__'], 'exec'), dict(ns)), 'refusing')
rec('finalize_readiness refuses already-finalized READINESS', ok, d)
u2 = dict(unfinal); u2['paths'] = dict(unfinal['paths'], root=unfinal['paths']['root'].replace('005', '004'))
(fin_dir/'READINESS.json').write_text(json.dumps(u2, indent=2), encoding='utf-8')
ok, d = raises(lambda: exec(compile(fraw, ns['__file__'], 'exec'), dict(ns)), 'Unexpected instance root')
rec('finalize_readiness refuses foreign instance root', ok, d)
imports = re.findall(r'^\s*(?:import|from)\s+\S+', fraw.decode(), re.M)
rec('finalize_readiness imports only pathlib/json, writes only READINESS.json',
    sorted(imports) == ['from pathlib', 'import json'] and fraw.decode().count('write_text') == 1)
shutil.rmtree(fin_dir)
cmd = (PKG/'PREPARE_AND_TEST_ONCE.cmd').read_text()
exe_lines = [l for l in cmd.splitlines() if '%PYEXE%' in l and not l.startswith('if not defined')]
rec('PREPARE_AND_TEST_ONCE.cmd runs only version check, prepare, finalize, unittest',
    len(exe_lines) == 5 and 'prepare_fresh_assets.py' in exe_lines[2] and 'finalize_readiness.py' in exe_lines[3]
    and '-m unittest' in exe_lines[4] and 'run_authorized_once' not in cmd and 'activate' not in cmd and 'xemu' not in cmd.lower(),
    [l[:60] for l in exe_lines])
mods = re.search(r'-m unittest -v (.*?) >>', cmd).group(1).split()
rec('cmd unittest module list == all 12 test_*.py', sorted(mods) == sorted(p.stem for p in PKG.glob('test_*.py')), mods)
rec('cmd is once-only (log/instance existence guards)', 'if exist "%LOG%"' in cmd and 'if exist instance' in cmd and 'cd /d "' + WINPROJ + '\\work\\isolated_en_trial_005"' in cmd)

# ================= 3. validate_preparation pieces =================
act, araw = load(PKG, 'activate.py', '_act005')
rec('activate bytes == freeze', hashlib.sha256(araw).hexdigest() == freeze['activate.py'])
rec('ROOT bound to scratch copy', act.ROOT == PKG, str(act.ROOT))
rec('TRIAL == isolated_en_trial_005', act.TRIAL == 'isolated_en_trial_005')
rec('SCOPE == expected 9-item 005 scope', act.SCOPE == SCOPE_005)
try:
    act.unused(); rec('unused() passes (no markers)', True)
except Exception as e:
    rec('unused() passes (no markers)', False, repr(e))
act.check(PKG/'PACKAGE_FREEZE.json', FREEZE_SHA); rec('act.check PACKAGE_FREEZE', True)
for n, h in freeze.items(): act.check(PKG/n, h)
rec('act.check all freeze entries', True, str(len(freeze)))
pins = act.jsonread(PKG/'input_pins.json')
for n, h in pins.items(): act.check(PKG.parent.parent/n, h)
rec('input_pins all resolve and match', len(pins) == 154, str(len(pins)))
p004 = json.loads((P004/'input_pins.json').read_text())
newpins = sorted(set(pins) - set(p004))
rec('pins = 151 from 004 unchanged + 3 new (004 OUTCOME.json/.md/PACKAGE_FREEZE)',
    all(pins.get(k) == v for k, v in p004.items()) and len(p004) == 151 and newpins ==
    ['work/isolated_en_trial_004/OUTCOME.json', 'work/isolated_en_trial_004/OUTCOME.md', 'work/isolated_en_trial_004/PACKAGE_FREEZE.json'], newpins)
rec('004 PACKAGE_FREEZE pin == e6f1ddc6...', pins['work/isolated_en_trial_004/PACKAGE_FREEZE.json'] == FREEZE_004)
rec('no instance file pinned', not [k for k in pins if '/instance/' in k])
pf_tpl = json.loads((PKG/'PREPARATION_FACTS.json').read_text())
# prepare_config.py template is neither staged nor in input_pins (same as 002-004); compare recorded sha across trials
tpl_shas = {t: json.loads((TREE/f'work/isolated_en_trial_{t}/PREPARATION_FACTS.json').read_text())['preparation_template_sha256'] for t in ('002', '003', '004')}
rec('PREPARATION_FACTS template sha == 002/003/004 recorded template sha (template not staged/pinned)', set(tpl_shas.values()) == {pf_tpl['preparation_template_sha256']}, pf_tpl['preparation_template_sha256'][:8])
oraw = (PKG/'owner_controller.py').read_bytes()
rec('owner bytes == freeze', hashlib.sha256(oraw).hexdigest() == freeze['owner_controller.py'], hashlib.sha256(oraw).hexdigest())
ctl, _ = load(PKG, 'owner_controller.py', '_own005')
rec('dry_run blockers empty', ctl.dry_run()['blockers'] == [])

# review gate (safe stubbed: Windows st_file_attributes)
act.safe = lambda p: None
rvd = BASE / 'reviews'; rvd.mkdir(exist_ok=True)
def mkrev(name, obj):
    p = rvd/name; p.write_text(json.dumps(obj)); return p, sha(p)
p, h = mkrev('fail.json', {'verdict': 'FAIL_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(p, h), 'Independent EN preparation review required'); rec('review gate rejects FAIL verdict', ok, d)
p, h = mkrev('pwn.json', {'verdict': 'PASS_WITH_NOTES', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(p, h), 'Independent EN preparation review required'); rec('review gate rejects code-review style PASS_WITH_NOTES', ok, d)
good, gh = mkrev('pass.json', {'verdict': 'PASS_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(good, '0'*64), 'Pin mismatch'); rec('review gate rejects wrong review sha', ok, d)
for tag, fs in (('004', FREEZE_004), ('003', FREEZE_003), ('code-freeze', CODE_FREEZE_SHA)):
    p, h = mkrev(f'wrong_{tag}.json', {'verdict': 'PASS_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': fs})
    ok, d = raises(lambda: act.validate_preparation(p, h), 'Pin mismatch'); rec(f'review gate rejects PASS naming {tag} freeze sha', ok, d)
ok, d = raises(lambda: act.validate_preparation(good, gh), '')
rec('PASS review passes freeze/pins/owner and stops only at Windows-only file check', ok and ('st_file_attributes' in d or 'Non-private input' in d), d)

# check_scope
tx = 'x'
base = dict(message_id='fresh', transcript=tx, transcript_sha256=hashlib.sha256(tx.encode()).hexdigest(), approval_record='r',
            trial_id='isolated_en_trial_005', preparation_freeze_sha256=FREEZE_SHA, scope=list(SCOPE_005), launch_total_seconds=90)
for mid in APPROVALS_OLD:
    ok, d = raises(lambda: act.check_scope(dict(base, message_id=mid), FREEZE_SHA), 'cannot authorize EN005'); rec('check_scope rejects old approval ' + mid[-24:], ok, d)
def find_mid(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'message_id': return v
            r = find_mid(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find_mid(v)
            if r: return r
for t, mid in (('003', APPROVALS_OLD[2]), ('004', APPROVALS_OLD[3])):
    got = find_mid(json.loads((TREE/f'work/isolated_en_trial_{t}/OUTCOME.json').read_text()))
    rec(f'{t} OUTCOME message_id is in rejection list', got == mid, got)
scope004 = list(SCOPE_005); scope004[4] = scope004[4].replace('max48', 'max8')
cases = ((dict(base, trial_id='isolated_en_trial_004'), 'Wrong trial', 'wrong trial 004'),
         (dict(base, preparation_freeze_sha256=FREEZE_004), 'Wrong trial', 'wrong freeze (004)'),
         (dict(base, preparation_freeze_sha256='0'*64), 'Wrong trial', 'wrong freeze (zeros)'),
         (dict(base, scope=list(SCOPE_005)[:-1]), 'Wrong concrete', 'truncated scope'),
         (dict(base, scope=scope004), 'Wrong concrete', '004 scope token max8'),
         (dict(base, scope=list(reversed(SCOPE_005))), 'Wrong concrete', 'reordered scope'),
         (dict(base, launch_total_seconds=91), 'Wrong concrete', '91 s budget'),
         (dict(base, transcript_sha256='0'*64), 'Transcript mismatch', 'transcript sha mismatch'),
         (dict(base, approval_record=' '), 'Missing current evidence', 'blank approval_record'))
for bad_, need, label in cases:
    ok, d = raises(lambda: act.check_scope(bad_, FREEZE_SHA), need); rec('check_scope rejects ' + label, ok, d)
rec('check_scope accepts exact fresh 005 shape (pure function)', act.check_scope(base, FREEZE_SHA) == {'message_id': 'fresh', 'transcript_sha256': base['transcript_sha256'], 'approval_record': 'r'})

# unused() negatives on a separate copy
neg = BASE / 'neg'; shutil.rmtree(neg, ignore_errors=True); shutil.copytree(PKG, neg/'work'/'isolated_en_trial_005')
npkg = neg/'work'/'isolated_en_trial_005'; os.chmod(npkg/'instance', 0o755)
for d_ in (npkg, npkg/'instance'):
    for mname in ('ATTEMPT_STARTED.json', 'CONSUMED.json', 'CONTROLLER_ENTERED.json'):
        a2, _ = load(npkg, 'activate.py', '_actneg'); (d_/mname).write_text('{}')
        ok, d = raises(a2.unused, 'Attempt consumed'); rec('unused() rejects ' + d_.name + '/' + mname, ok, d); (d_/mname).unlink()
shutil.rmtree(neg)

# validate_files_before_launch on a mapped copy
vf = BASE / 'vf'; shutil.rmtree(vf, ignore_errors=True); shutil.copytree(PKG, vf); os.chmod(vf, 0o755)
inst = vf / 'instance'; os.chmod(inst, 0o755)
def mapw(s): return str(inst / s.split('\\')[-1]) if s.startswith(WINROOT) else s
r = json.loads((vf/'READINESS.json').read_text()); r['paths'] = {k: (str(inst) if v == WINROOT else mapw(v)) for k, v in r['paths'].items()}
os.chmod(vf/'READINESS.json', 0o644); (vf/'READINESS.json').write_text(json.dumps(r))
pa = json.loads((vf/'PREPARED_ASSETS.json').read_text())
for x in pa: x['destination'] = mapw(x['destination'])
cfg = (inst/'xemu.toml').read_text()
for x in ['mcpx.bin', 'bios.bin', 'eeprom.bin', 'hdd.qcow2', 'selected017.iso', 'games', 'screenshots']:
    cfg = cfg.replace(WINROOT + '\\' + x, str(inst / x))
os.chmod(inst/'xemu.toml', 0o644); (inst/'xemu.toml').write_text(cfg)
pa_toml = [x for x in pa if x['destination'].endswith('xemu.toml')][0]
pa_toml['sha256'] = sha(inst/'xemu.toml'); pa_toml['size'] = (inst/'xemu.toml').stat().st_size
os.chmod(vf/'PREPARED_ASSETS.json', 0o644); (vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa))
iso = inst/'selected017.iso'
with open(iso, 'wb') as f: f.truncate(ISO_SIZE)

class _St:
    def __init__(s, st): s._st = st
    def __getattr__(s, k): return 0 if k == 'st_file_attributes' else getattr(s._st, k)
PathCls = type(Path())
class WP(PathCls):
    def lstat(self): return _St(super().lstat())

def vfl(patch_iso=False):
    c, _ = load(vf, 'owner_controller.py', '_vf'); c.Path = WP
    real = hashlib.file_digest
    def fd(f, alg):
        if patch_iso and os.path.realpath(f.name) == os.path.realpath(iso):
            class H:
                def hexdigest(s): return ISO_SHA
            return H()
        return real(f, alg)
    hashlib.file_digest = fd
    try:
        return c.validate_files_before_launch()
    finally:
        hashlib.file_digest = real

ok, d = raises(lambda: vfl(), 'Prepared input changed'); rec('sparse placeholder ISO rejected (ISO really rehashed)', ok and 'selected017.iso' in d, d)
try:
    rec('ISO digest stubbed only -> all other file checks pass', vfl(patch_iso=True) is True)
except Exception as e:
    rec('ISO digest stubbed only -> all other file checks pass', False, repr(e))
with open(iso, 'wb') as f: f.truncate(ISO_SIZE - 1)
ok, d = raises(lambda: vfl(patch_iso=True), 'Prepared input changed'); rec('wrong-size ISO rejected', ok, d)
with open(iso, 'wb') as f: f.truncate(ISO_SIZE)
pa2 = copy.deepcopy(pa); [x.update(sha256='0'*64) for x in pa2 if x['destination'].endswith('selected017.iso')]
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa2))
ok, d = raises(lambda: vfl(patch_iso=True), 'Selected ISO017 launch binding missing'); rec('ISO017 constant required in PREPARED_ASSETS', ok, d)
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa))
(inst/'xemu.log').write_text('')
ok, d = raises(lambda: vfl(patch_iso=True), 'already used'); rec('existing xemu.log rejected', ok, d)
(inst/'xemu.log').unlink()
hb = (inst/'hdd.qcow2').read_bytes(); os.chmod(inst/'hdd.qcow2', 0o644)
(inst/'hdd.qcow2').write_bytes(hb[:60] + b'\0\0\0\1' + hb[64:])
pa3 = copy.deepcopy(pa); [x.update(sha256=sha(inst/'hdd.qcow2')) for x in pa3 if x['destination'].endswith('hdd.qcow2')]
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa3))
ok, d = raises(lambda: vfl(patch_iso=True), 'HDD backing/snapshot/format gate'); rec('QCOW2 nb_snapshots gate (hash-consistent tamper)', ok, d)
(inst/'hdd.qcow2').write_bytes(hb); (vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa))
c2 = cfg.replace(str(inst/'mcpx.bin'), str(inst/'other.bin')); (inst/'xemu.toml').write_text(c2)
pa4 = copy.deepcopy(pa); [x.update(sha256=hashlib.sha256(c2.encode()).hexdigest(), size=len(c2.encode())) for x in pa4 if x['destination'].endswith('xemu.toml')]
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa4))
ok, d = raises(lambda: vfl(patch_iso=True), 'Config path mismatch'); rec('config path mismatch rejected', ok, d)
shutil.rmtree(vf)

# ================= 4. Prepared inputs =================
pa = json.loads((PKG/'PREPARED_ASSETS.json').read_text())
exp = {}
for mm in re.finditer(r"\(((?:Path\(r'[^']+'\))|(?:P/'[^']+'))\s*,\s*'([^']+)','([0-9a-f]{64})',(True|False)\)", src):
    exp[mm.group(2)] = (mm.group(1), mm.group(3), mm.group(4) == 'True')
rec('prepare script lists 6 assets', len(exp) == 6, sorted(exp))
for x in pa:
    name = x['destination'].split('\\')[-1]
    rec(f'PREPARED_ASSETS {name} destination under 005 instance', x['destination'] == WINROOT + '\\' + name)
    if name == 'selected017.iso':
        rec('ISO record sha/size/readonly', x['sha256'] == ISO_SHA and x['size'] == ISO_SIZE and x['readonly'] and exp[name][1] == ISO_SHA, 'not staged')
        continue
    f = PKG/'instance'/name
    okk = sha(f) == x['sha256'] and f.stat().st_size == x['size'] and x['hardlinks'] == 1
    if name in exp:
        okk = okk and exp[name][1] == x['sha256'] and exp[name][2] == x['readonly']
        srcp = exp[name][0]
        srcw = srcp[7:-2] if srcp.startswith('Path') else WINPROJ + '\\' + srcp[3:-1].replace('/', '\\')
        okk = okk and x['source'] == srcw and 'isolated_en_trial' not in x['source']
    rec(f'{name} hash/size match record (+prepare expected, original source)', okk, f'{x["sha256"][:8]}...{x["sha256"][-4:]} {x["size"]}')
ids = [x['destination_file_id'] for x in pa]
pa004 = json.loads((P004/'PREPARED_ASSETS.json').read_text())
rec('7 distinct destination file ids, none equal to 004 ids or any source id',
    len(set(ids)) == 7 and not set(ids) & {x['destination_file_id'] for x in pa004} and not set(ids) & {x.get('source_file_id') for x in pa})
rec('sources identical to 004 sources (originals)', [x['source'] for x in pa] == [x['source'] for x in pa004])
h = (PKG/'instance/hdd.qcow2').read_bytes()[:104]
rec('QCOW2 header: magic, v3, no backing, no encryption, 0 snapshots',
    h[:4] == b'QFI\xfb' and struct.unpack_from('>I', h, 4)[0] == 3 and struct.unpack_from('>Q', h, 8)[0] == 0 and struct.unpack_from('>I', h, 16)[0] == 0
    and struct.unpack_from('>I', h, 32)[0] == 0 and struct.unpack_from('>I', h, 60)[0] == 0,
    dict(version=struct.unpack_from('>I', h, 4)[0], backing_off=struct.unpack_from('>Q', h, 8)[0], crypt=struct.unpack_from('>I', h, 32)[0], nb_snap=struct.unpack_from('>I', h, 60)[0]))
cfgt = tomllib.loads((PKG/'instance/xemu.toml').read_text())
rp = ready_real['paths']
sf = cfgt['sys']['files']
rec('xemu.toml file paths == READINESS paths', [sf['bootrom_path'], sf['flashrom_path'], sf['eeprom_path'], sf['hdd_path'], sf['dvd_path']] == [rp['bootrom'], rp['bios'], rp['eeprom'], rp['hdd'], rp['iso']]
    and cfgt['general']['games_dir'] == rp['root'] + '\\games' and cfgt['general']['screenshot_dir'] == rp['root'] + '\\screenshots')
rec('xemu.toml settings (net/update/shader off, auto_bind/bg capture off, volume 0.0, empty bindings)',
    cfgt['net']['enable'] is False and cfgt['general']['updates']['check'] is False and cfgt['perf']['cache_shaders'] is False
    and cfgt['input']['auto_bind'] is False and cfgt['input']['background_input_capture'] is False and cfgt['audio']['volume_limit'] == 0.0
    and all(v == '' for v in cfgt['input']['bindings'].values()) and all(v == '' for v in cfgt['general']['snapshots']['shortcuts'].values()))
t5 = (PKG/'instance/xemu.toml').read_bytes()
t4 = (P004/'instance/xemu.toml').read_bytes()
rec('xemu.toml with 005->004 substitution == 004 xemu.toml byte-for-byte', t5.replace(b'isolated_en_trial_005', b'isolated_en_trial_004') == t4, sha(P004/'instance/xemu.toml')[:8])
rec('xemu.toml sha == PREPARED_ASSETS record', sha(PKG/'instance/xemu.toml') == [x for x in pa if x['destination'].endswith('xemu.toml')][0]['sha256'])
facts = json.loads((PKG/'PREPARATION_FACTS.json').read_text())
rec('PREPARATION_FACTS shape (fresh, no instance/save/config read, 6 assets, iso017 only)',
    facts == {**facts, 'status': 'FRESH_INPUTS_PREPARED_NOT_RUN', 'normal_copies': True, 'used_instance_read': False, 'original_save_read': False, 'original_config_read': False, 'assets': 6, 'iso017_only': True})
rec('instance file set == PREPARED_ASSETS minus unstaged ISO', {p.name for p in (PKG/'instance').iterdir()} == {x['destination'].split('\\')[-1] for x in pa} - {'selected017.iso'})

# ================= 5. READINESS =================
r4 = json.loads((P004/'READINESS.json').read_text())
rec('READINESS finalized PREPARED_NOT_RUN, blockers [], runtime_authorized/run false',
    ready_real['status'] == 'PREPARED_NOT_RUN' and ready_real['blockers'] == [] and ready_real['runtime_authorized'] is False and ready_real['runtime_run'] is False and ready_real['runtime_integrated'] is True)
rec('READINESS port 43217, budgets 90/65/10', ready_real['port'] == 43217 and (ready_real['launch_total_seconds'], ready_real['protocol_max_seconds'], ready_real['cleanup_reserve_seconds']) == (90, 65, 10))
rec('READINESS paths all under 005 instance', all(v == WINROOT or v.startswith(WINROOT + '\\') for v in rp.values()) and rp['root'] == WINROOT)
rec('READINESS key set == 004 finalized key set', set(ready_real) == set(r4))
diffk = sorted(k for k in ready_real if ready_real[k] != r4[k])
rec('READINESS differs from 004 only in paths/activation_requirements/diagnostic_delta/provenance_delta',
    diffk == ['activation_requirements', 'diagnostic_delta', 'paths', 'provenance_delta'] and {k: v.replace('005', '004') for k, v in rp.items()} == r4['paths'], diffk)
rec('activation_requirements name 005 freeze and max48 token', 'zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max48_per_run' in ready_real['activation_requirements'][1] and '005' in ready_real['activation_requirements'][0])

# ================= 6. log =================
log = (PKG/'PREPARE_AND_TEST_001.log').read_bytes().replace(b'\r\n', b'\n').decode('utf-8', 'replace')
ix = {k: log.find(k) for k in ('Fresh assets prepared and verified, no runtime.', 'PREPARE_EXIT=0', 'READINESS finalized', '=== windows tests ===', 'Ran 110 tests', 'TEST_EXIT=0')}
rec('log order: prepare ok -> PREPARE_EXIT=0 -> READINESS finalized -> tests -> Ran 110 -> TEST_EXIT=0', all(v >= 0 for v in ix.values()) and list(ix.values()) == sorted(ix.values()), ix)
oks = len(re.findall(r'\) \.\.\. ok$', log, re.M)); nonok = re.findall(r'\) \.\.\. (?!ok$).*$', log, re.M)
rec('log: 110 tests ok, no failures/errors/skips', oks == 110 and not nonok and '\nOK\n' in log and 'FAILED' not in log and 'PREPARE_FAILED' not in log and 'FINALIZE_FAILED' not in log, f'ok={oks} other={nonok[:3]}')
rec('log: Python 3.12.10 via py launcher', 'Python 3.12.10' in log)

# ================= 8. run command =================
ra = (PKG/'run_authorized_once.py').read_text()
rec('run_authorized_once accepts only --run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256',
    "len(sys.argv)!=5 or sys.argv[1]!='--run-once'" in ra and 'auth_sha,review_path,review_sha=sys.argv[2:]' in ra and "intent['port']!=43217" in ra)

print('\nSUMMARY', sum(1 for r_ in results if r_[1]), 'passed of', len(results))
json.dump([{'check': n, 'ok': o, 'detail': str(d)} for n, o, d in results], open(BASE/'harness_results.json', 'w'), indent=1)
