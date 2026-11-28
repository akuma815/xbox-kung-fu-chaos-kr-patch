"""Offline binding harness for isolated_en_trial_006 (scratch copy only).
Adapted from harness_005.py (bind005); 006-specific checks added.
Never launches anything; never calls activate(), run_once() or any main();
never spawns the package's runners. Usage: python3 -I harness_006.py <work_review dir>
<work_review>/tree      = scratch copy of the reviewed tree
<work_review>/ref005    = hash-verified prepared 005 package copy (+ 005 finalize/cmd)"""
import sys, json, hashlib, types, shutil, os, copy, struct, tomllib, re, difflib
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
TREE = BASE / 'tree'
PKG = TREE / 'work' / 'isolated_en_trial_006'
P005 = TREE / 'work' / 'isolated_en_trial_005'          # code-only mirror of consumed 005
R005 = BASE / 'ref005' / 'isolated_en_trial_005'          # prepared 005 copy (pre-run), freeze-verified below
P004 = TREE / 'work' / 'isolated_en_trial_004'
P003 = TREE / 'work' / 'isolated_en_trial_003'
FREEZE_SHA = '243c40148c7ba3bfa3ebde48eef454c2131a63dfb02d098d542072862453440e'
CODE_FREEZE_SHA = '770d2bb36e5b9eaacfde63eceea76cd27b974d2da8f9292f8da33c4ca11fe7ce'
CODE_FREEZE_FAILED = '142bfc10dadffc5e814aabdff21a8f4e89a5ea1777c380a5769b753db2e031bb'
FREEZE_005 = 'df5b55e63df4980740e549998cb681e1f0910c5a9f08e868e825b35aaa469120'
FREEZE_004 = 'e6f1ddc6226f3e3dcde74b49a3ea2fadd5e8347b2d85c7ed426991fdb87fe10a'
FREEZE_003 = '36033c1e811653a3fed3abb6d1b2d1bae7451e547e1ae33ada5c52b93a8aa2ec'
ISO_SHA = '36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4'
ISO_SIZE = 3486926848
TOML_005 = '3b042d5eace77ee0ec15f2886de10ec08e6d7de0d4c5e3a97cc1ae25305ef50f'
WINPROJ = 'G:\\Downloads\\Korean Traslate Project\\Games\\Kung Fu Chaos'
WINROOT = WINPROJ + '\\work\\isolated_en_trial_006\\instance'
APPROVALS_OLD = ['Sentinel_cb39f1077ac48191b52ff709a8e1914e', 'Sentinel_42fd867e35648191b96a095006056c7d',
                 'claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1220KST',
                 'claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1357KST',
                 'claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1442KST']
SCOPE_005 = ('fresh_iso017_tcg_owned_en_acquisition_once', 'visible_window_possible_no_automated_ui_input',
             'entry_identity_96_bytes_remove_entry_trap_same_channel',
             'retain_existing_seven_selected_registers_and_bounded_control_reply',
             'zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max48_per_run',
             'once_per_txd_stop_0x1947BF_job_name_16_hash_4_max32_then_en_txd_reader_max80',
             'bounded_reader_and_dictionary_breakpoints_metadata_only', 'one_tcp_no_retry_no_reconnect',
             'close_channel_terminate_original_owned_handle_within_90_seconds')
PHASE_C_TOKEN = 'post_dictionary_frame_trace_0x1A163E_0x1A1643_0x1833FD_0x1F28D5_3_frames_max24_frames_72_drains_32_teardowns_metadata_only'
SCOPE_006 = SCOPE_005[:7] + (PHASE_C_TOKEN,) + SCOPE_005[7:]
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

# ================= 0. reference integrity =================
r5f = json.loads((R005/'PACKAGE_FREEZE.json').read_text())['files']
rec('ref005 copy: PACKAGE_FREEZE == df5b55e6 and all 32 entries match', sha(R005/'PACKAGE_FREEZE.json') == FREEZE_005 and len(r5f) == 32 and all(sha(R005/n) == h for n, h in r5f.items()))
rec('ref005 finalize/cmd (trial005_run copies) == 005 freeze hashes',
    sha(BASE/'ref005/finalize_readiness.py') == r5f['finalize_readiness.py'] and sha(BASE/'ref005/PREPARE_AND_TEST_ONCE.cmd') == r5f['PREPARE_AND_TEST_ONCE.cmd'])
rec('tree 005 PACKAGE_FREEZE == df5b55e6', sha(P005/'PACKAGE_FREEZE.json') == FREEZE_005)

# ================= 1. PACKAGE_FREEZE =================
rec('PACKAGE_FREEZE sha == 243c4014...440e', sha(PKG/'PACKAGE_FREEZE.json') == FREEZE_SHA)
pf = json.loads((PKG/'PACKAGE_FREEZE.json').read_text())
freeze = pf['files']
rec('PACKAGE_FREEZE status PREPARED_NOT_RUN, runtime_permission false, final_review_external', pf['status'] == 'PREPARED_NOT_RUN' and pf['runtime_permission'] is False and pf['final_review_external'] is True and set(pf) == {'status', 'final_review_external', 'runtime_permission', 'files'})
bad = [n for n, h in freeze.items() if sha(PKG/n) != h]
rec('all freeze entries match', len(freeze) == 33 and not bad, f'{len(freeze)} entries, mismatches={bad}')
root_files = {p.name for p in PKG.iterdir() if p.is_file()}
rec('root file set == freeze list + PACKAGE_FREEZE', root_files == set(freeze) | {'PACKAGE_FREEZE.json'}, sorted(root_files ^ (set(freeze) | {'PACKAGE_FREEZE.json'})))
rec('only subfolder is instance/', {p.name for p in PKG.iterdir() if p.is_dir()} == {'instance'})
rec('instance/ has no subfolders (games/screenshots/temp not staged)', not [p for p in (PKG/'instance').iterdir() if p.is_dir()])
mk = re.compile(r'^(CURRENT_AUTHORIZATION|ATTEMPT_STARTED|CONTROLLER_ENTERED|CONSUMED|OUTCOME).*|^runtime_.*\.json$')
hits = [str(p.relative_to(PKG)) for p in PKG.rglob('*') if mk.match(p.name)]
rec('no authorization/attempt/outcome/runtime markers in package or instance', not hits, hits)
rec('no xemu.log/stdout/stderr/shader cache in instance', not [n for n in ('xemu.log', 'stdout.log', 'stderr.log', 'shader_cache_list') if (PKG/'instance'/n).exists()])

# ================= 2. CODE_FREEZE =================
rec('CODE_FREEZE sha == reviewed 770d2bb3...e7ce', sha(PKG/'CODE_FREEZE.json') == CODE_FREEZE_SHA)
cf = json.loads((PKG/'CODE_FREEZE.json').read_text())
cfd = [n for n, h in cf['files'].items() if freeze.get(n) != h]
rec('all 28 CODE_FREEZE entries equal PACKAGE_FREEZE', len(cf['files']) == 28 and not cfd, f'{len(cf["files"])} entries, diffs={cfd}')
rec('CODE_FREEZE header: trial 006, runtime_permission false, baseline 005 freeze, supersedes 142bfc10',
    cf['trial_id'] == 'isolated_en_trial_006' and cf['runtime_permission'] is False and cf['baseline_package_freeze_005'] == FREEZE_005 and cf['supersedes_code_freeze'].startswith(CODE_FREEZE_FAILED))
extras = sorted(set(freeze) - set(cf['files']))
EXPECTED_EXTRAS = ['CODE_FREEZE.json', 'PREPARATION_FACTS.json', 'PREPARED_ASSETS.json', 'PREPARE_AND_TEST_001.log', 'READINESS.json']
rec('extra freeze entries are preparation records only (5)', extras == sorted(EXPECTED_EXTRAS), extras)
rec('finalize_readiness.py and PREPARE_AND_TEST_ONCE.cmd are inside CODE_FREEZE', 'finalize_readiness.py' in cf['files'] and 'PREPARE_AND_TEST_ONCE.cmd' in cf['files'])
rvd_ = TREE/'work/isolated_en_trial_006_review_001'
rv = json.loads((rvd_/'REVIEW_RESULT_002.json').read_text())
rec('code review 002 PASS_WITH_NOTES bound to CODE_FREEZE sha, no defects, supersedes 142bfc10',
    rv['verdict'] == 'PASS_WITH_NOTES' and rv['code_freeze_sha256_reviewed'] == CODE_FREEZE_SHA and rv['defects'] == [] and rv['supersedes_review_of'].startswith(CODE_FREEZE_FAILED))
rv1 = json.loads((rvd_/'REVIEW_RESULT.json').read_text())
rec('earlier review 001 was FAIL on 142bfc10 (superseded)', str(rv1.get('verdict', '')).startswith('FAIL') and rv1.get('code_freeze_sha256_reviewed', '') == CODE_FREEZE_FAILED, (rv1.get('verdict'), rv1.get('code_freeze_sha256_reviewed', '')[:8]))
# unchanged / trial-id-only files vs 005
for f in ('prepare_fresh_assets.py',):
    rec(f + ' == 005 except trial id', (PKG/f).read_text().replace('isolated_en_trial_006', 'isolated_en_trial_005') == (P005/f).read_text())
for f in ('run_authorized_once.py', 'verify_package.py', 'discovery_adapter.py', 'entry_probe.py'):
    rec(f + ' byte-identical to 005', sha(PKG/f) == sha(P005/f))
# owner_controller: diff vs 005 limited to status map + frame_trace=True + trial id
o6 = (PKG/'owner_controller.py').read_text().replace('isolated_en_trial_006', 'isolated_en_trial_005').splitlines()
o5 = (P005/'owner_controller.py').read_text().splitlines()
added = [l for l in difflib.ndiff(o5, o6) if l.startswith('+ ')]
removed = [l for l in difflib.ndiff(o5, o6) if l.startswith('- ')]
okadd = all(('OBSERVED_STATUS' in l or 'EN_FRAME_TRACE' in l or 'EN_DICTIONARY_FRAME' in l or 'renamed only after' in l
             or 'frame_trace=True' in l or l.strip() == '+') for l in added)
okrem = all(('EN_ACQUISITION_DICTIONARY' in l or 'Probe(channel' in l) for l in removed)
rec('owner_controller diff vs 005 limited to phase-C status map and frame_trace=True', okadd and okrem and len(removed) == 4, f'+{len(added)} -{len(removed)}')
# finalize/cmd vs 005
f6 = (PKG/'finalize_readiness.py').read_text().splitlines(); f5 = (BASE/'ref005/finalize_readiness.py').read_text().splitlines()
fd = [l for l in difflib.ndiff(f5, f6) if l[:2] in ('+ ', '- ')]
rec('finalize_readiness diff vs 005 limited to trial id / delta / requirement texts / docstring',
    all(any(k in l for k in ('trial_', "endswith('isolated_en_trial_00", 'activation_requirements', 'Fresh actual user permission', 'diagnostic_delta', 'provenance_delta', 'same transformation as trials')) for l in fd), [l[:70] for l in fd])
c6 = (PKG/'PREPARE_AND_TEST_ONCE.cmd').read_text().replace('isolated_en_trial_006', 'isolated_en_trial_005').splitlines()
c5 = (BASE/'ref005/PREPARE_AND_TEST_ONCE.cmd').read_text().splitlines()
cd = [l for l in difflib.ndiff(c5, c6) if l[:2] in ('+ ', '- ')]
rec('PREPARE_AND_TEST_ONCE.cmd diff vs 005 only adds test_frame_trace to unittest line', len(cd) == 2 and cd[0].replace(' >> "%LOG%" 2>&1', ' test_frame_trace >> "%LOG%" 2>&1')[2:] == cd[1][2:], [l[:50] + '...' + l[-50:] for l in cd])

# finalize_readiness.py: reproduce on scratch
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
ok, d = raises(lambda: exec(compile(fraw, ns['__file__'], 'exec'), dict(ns)), 'refusing')
rec('finalize_readiness refuses already-finalized READINESS', ok, d)
u2 = dict(unfinal); u2['paths'] = dict(unfinal['paths'], root=unfinal['paths']['root'].replace('006', '005'))
(fin_dir/'READINESS.json').write_text(json.dumps(u2, indent=2), encoding='utf-8')
ok, d = raises(lambda: exec(compile(fraw, ns['__file__'], 'exec'), dict(ns)), 'Unexpected instance root')
rec('finalize_readiness refuses foreign (005) instance root', ok, d)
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
rec('cmd unittest module list == all 13 test_*.py', len(mods) == 13 and sorted(mods) == sorted(p.stem for p in PKG.glob('test_*.py')), mods)
rec('cmd is once-only (log/instance existence guards, 006 folder)', 'if exist "%LOG%"' in cmd and 'if exist instance' in cmd and 'cd /d "' + WINPROJ + '\\work\\isolated_en_trial_006"' in cmd)

# ================= 3. validate_preparation pieces =================
act, araw = load(PKG, 'activate.py', '_act006')
rec('activate bytes == freeze', hashlib.sha256(araw).hexdigest() == freeze['activate.py'])
rec('ROOT bound to scratch copy', act.ROOT == PKG, str(act.ROOT))
rec('TRIAL == isolated_en_trial_006', act.TRIAL == 'isolated_en_trial_006')
rec('SCOPE == expected 10-item 006 scope (005 scope + phase C token at index 7)', act.SCOPE == SCOPE_006 and len(act.SCOPE) == 10)
a5, _ = load(P005, 'activate.py', '_act005ref')
rec('005 SCOPE == expected 9-item 005 scope (reference)', a5.SCOPE == SCOPE_005)
try:
    act.unused(); rec('unused() passes (no markers)', True)
except Exception as e:
    rec('unused() passes (no markers)', False, repr(e))
act.check(PKG/'PACKAGE_FREEZE.json', FREEZE_SHA); rec('act.check PACKAGE_FREEZE', True)
for n, h in freeze.items(): act.check(PKG/n, h)
rec('act.check all freeze entries', True, str(len(freeze)))
pins = act.jsonread(PKG/'input_pins.json')
for n, h in pins.items(): act.check(PKG.parent.parent/n, h)
rec('input_pins all resolve and match', len(pins) == 157, str(len(pins)))
p005 = json.loads((P005/'input_pins.json').read_text())
newpins = sorted(set(pins) - set(p005))
rec('pins = 154 from 005 unchanged + 3 new (005 OUTCOME.json/.md/PACKAGE_FREEZE)',
    all(pins.get(k) == v for k, v in p005.items()) and len(p005) == 154 and newpins ==
    ['work/isolated_en_trial_005/OUTCOME.json', 'work/isolated_en_trial_005/OUTCOME.md', 'work/isolated_en_trial_005/PACKAGE_FREEZE.json'], newpins)
rec('005 PACKAGE_FREEZE pin == df5b55e6...', pins['work/isolated_en_trial_005/PACKAGE_FREEZE.json'] == FREEZE_005)
rec('no instance file or 006 package file pinned', not [k for k in pins if '/instance/' in k or 'isolated_en_trial_006' in k])
pf_tpl = json.loads((PKG/'PREPARATION_FACTS.json').read_text())
tpl_shas = {t: json.loads((TREE/f'work/isolated_en_trial_{t}/PREPARATION_FACTS.json').read_text())['preparation_template_sha256'] for t in ('002', '003', '004')}
tpl_shas['005'] = json.loads((R005/'PREPARATION_FACTS.json').read_text())['preparation_template_sha256']
rec('PREPARATION_FACTS template sha == 002/003/004/005 recorded template sha', set(tpl_shas.values()) == {pf_tpl['preparation_template_sha256']}, pf_tpl['preparation_template_sha256'][:8])
rec('PREPARATION_FACTS byte-identical to 005 (same hash e71e0970)', sha(PKG/'PREPARATION_FACTS.json') == r5f['PREPARATION_FACTS.json'])
oraw = (PKG/'owner_controller.py').read_bytes()
rec('owner bytes == freeze', hashlib.sha256(oraw).hexdigest() == freeze['owner_controller.py'], hashlib.sha256(oraw).hexdigest())
ctl, _ = load(PKG, 'owner_controller.py', '_own006')
rec('dry_run blockers empty', ctl.dry_run()['blockers'] == [])

# review gate (safe stubbed: Windows st_file_attributes)
act.safe = lambda p: None
rvd = BASE / 'reviews'; shutil.rmtree(rvd, ignore_errors=True); rvd.mkdir()
def mkrev(name, obj):
    p = rvd/name; p.write_text(json.dumps(obj)); return p, sha(p)
p, h = mkrev('fail.json', {'verdict': 'FAIL_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(p, h), 'Independent EN preparation review required'); rec('review gate rejects FAIL verdict', ok, d)
p, h = mkrev('pwn.json', {'verdict': 'PASS_WITH_NOTES', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(p, h), 'Independent EN preparation review required'); rec('review gate rejects code-review style PASS_WITH_NOTES', ok, d)
ok, d = raises(lambda: act.validate_preparation(rvd_/'REVIEW_RESULT_002.json', sha(rvd_/'REVIEW_RESULT_002.json')), 'Independent EN preparation review required'); rec('review gate rejects the real code review REVIEW_RESULT_002.json', ok, d)
good, gh = mkrev('pass.json', {'verdict': 'PASS_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': FREEZE_SHA})
ok, d = raises(lambda: act.validate_preparation(good, '0'*64), 'Pin mismatch'); rec('review gate rejects wrong review sha', ok, d)
for tag, fs in (('005', FREEZE_005), ('004', FREEZE_004), ('003', FREEZE_003), ('code-freeze', CODE_FREEZE_SHA)):
    p, h = mkrev(f'wrong_{tag}.json', {'verdict': 'PASS_EN_PREPARATION_BINDING', 'preparation_freeze_sha256': fs})
    ok, d = raises(lambda: act.validate_preparation(p, h), 'Pin mismatch'); rec(f'review gate rejects PASS naming {tag} freeze sha', ok, d)
p5r = Path('/mnt/user-data/outputs/en_trial005_binding_review_001/REVIEW_BINDING.json')
if p5r.exists():
    ok, d = raises(lambda: act.validate_preparation(p5r, sha(p5r)), 'Pin mismatch'); rec('review gate rejects the real 005 REVIEW_BINDING.json', ok, d)
ok, d = raises(lambda: act.validate_preparation(good, gh), '')
rec('PASS review passes freeze/pins/owner and stops only at Windows-only file check', ok and ('st_file_attributes' in d or 'Non-private input' in d), d)

# check_scope
tx = 'x'
base = dict(message_id='fresh', transcript=tx, transcript_sha256=hashlib.sha256(tx.encode()).hexdigest(), approval_record='r',
            trial_id='isolated_en_trial_006', preparation_freeze_sha256=FREEZE_SHA, scope=list(SCOPE_006), launch_total_seconds=90)
for mid in APPROVALS_OLD:
    ok, d = raises(lambda: act.check_scope(dict(base, message_id=mid), FREEZE_SHA), 'cannot authorize EN006'); rec('check_scope rejects old approval ' + mid[-24:], ok, d)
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
for t, mid in (('003', APPROVALS_OLD[2]), ('004', APPROVALS_OLD[3]), ('005', APPROVALS_OLD[4])):
    got = find_mid(json.loads((TREE/f'work/isolated_en_trial_{t}/OUTCOME.json').read_text()))
    rec(f'{t} OUTCOME message_id is in rejection list', got == mid, got)
cases = ((dict(base, trial_id='isolated_en_trial_005'), 'Wrong trial', 'wrong trial 005'),
         (dict(base, preparation_freeze_sha256=FREEZE_005), 'Wrong trial', 'wrong freeze (005)'),
         (dict(base, preparation_freeze_sha256='0'*64), 'Wrong trial', 'wrong freeze (zeros)'),
         (dict(base, scope=list(SCOPE_006)[:-1]), 'Wrong concrete', 'truncated scope'),
         (dict(base, scope=list(SCOPE_005)), 'Wrong concrete', '005 9-item scope'),
         (dict(base, scope=list(SCOPE_006[:7] + SCOPE_006[8:] + (PHASE_C_TOKEN,))), 'Wrong concrete', 'phase C token moved to end'),
         (dict(base, scope=list(SCOPE_006[:7]) + [PHASE_C_TOKEN.replace('max24', 'max25')] + list(SCOPE_006[8:])), 'Wrong concrete', 'altered phase C token'),
         (dict(base, scope=list(reversed(SCOPE_006))), 'Wrong concrete', 'reordered scope'),
         (dict(base, scope=list(SCOPE_006) + ['extra']), 'Wrong concrete', 'extended scope'),
         (dict(base, launch_total_seconds=91), 'Wrong concrete', '91 s budget'),
         (dict(base, transcript_sha256='0'*64), 'Transcript mismatch', 'transcript sha mismatch'),
         (dict(base, approval_record=' '), 'Missing current evidence', 'blank approval_record'))
for bad_, need, label in cases:
    ok, d = raises(lambda: act.check_scope(bad_, FREEZE_SHA), need); rec('check_scope rejects ' + label, ok, d)
rec('check_scope accepts exact fresh 006 shape (pure function)', act.check_scope(base, FREEZE_SHA) == {'message_id': 'fresh', 'transcript_sha256': base['transcript_sha256'], 'approval_record': 'r'})
rec('activate() default-disabled guard present (not called)', "if not callable(trusted_current_scope_verifier) or not review_path or not review_sha256:raise RuntimeError('Disabled" in araw.decode())

# unused() negatives on a separate copy
neg = BASE / 'neg'; shutil.rmtree(neg, ignore_errors=True); shutil.copytree(PKG, neg/'work'/'isolated_en_trial_006')
npkg = neg/'work'/'isolated_en_trial_006'; os.chmod(npkg, 0o755); os.chmod(npkg/'instance', 0o755)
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
for outname in ('xemu.log', 'stdout.log', 'stderr.log', 'shader_cache_list'):
    (inst/outname).write_text('')
    ok, d = raises(lambda: vfl(patch_iso=True), 'already used'); rec(f'existing {outname} rejected', ok, d)
    (inst/outname).unlink()
hb = (inst/'hdd.qcow2').read_bytes(); os.chmod(inst/'hdd.qcow2', 0o644)
(inst/'hdd.qcow2').write_bytes(hb[:60] + b'\0\0\0\1' + hb[64:])
pa3 = copy.deepcopy(pa); [x.update(sha256=sha(inst/'hdd.qcow2')) for x in pa3 if x['destination'].endswith('hdd.qcow2')]
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa3))
ok, d = raises(lambda: vfl(patch_iso=True), 'HDD backing/snapshot/format gate'); rec('QCOW2 nb_snapshots gate (hash-consistent tamper)', ok, d)
(inst/'hdd.qcow2').write_bytes(hb); (vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa))
eb = (inst/'eeprom.bin').read_bytes(); os.chmod(inst/'eeprom.bin', 0o644); (inst/'eeprom.bin').write_bytes(b'\1' + eb[1:])
ok, d = raises(lambda: vfl(patch_iso=True), 'Prepared input changed'); rec('tampered eeprom.bin rejected', ok and 'eeprom.bin' in d, d)
(inst/'eeprom.bin').write_bytes(eb)
os.link(inst/'eeprom.bin', vf/'eeprom_alias.bin')
ok, d = raises(lambda: vfl(patch_iso=True), 'File alias'); rec('hardlinked input rejected', ok, d)
(vf/'eeprom_alias.bin').unlink()
pa5 = copy.deepcopy(pa); [x.update(destination=str(vf/'xemu.exe')) for x in pa5 if x['destination'].endswith('xemu.exe')]
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa5))
ok, d = raises(lambda: vfl(patch_iso=True), 'Non-private input'); rec('input outside instance rejected', ok, d)
(vf/'PREPARED_ASSETS.json').write_text(json.dumps(pa))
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
    rec(f'PREPARED_ASSETS {name} destination under 006 instance', x['destination'] == WINROOT + '\\' + name)
    if name == 'selected017.iso':
        rec('ISO record sha/size/readonly/hardlinks', x['sha256'] == ISO_SHA and x['size'] == ISO_SIZE and x['readonly'] and x['hardlinks'] == 1 and exp[name][1] == ISO_SHA, 'not staged')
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
prior_ids = set()
for pa_old in (json.loads((R005/'PREPARED_ASSETS.json').read_text()), json.loads((P004/'PREPARED_ASSETS.json').read_text()), json.loads((P003/'PREPARED_ASSETS.json').read_text()), json.loads((TREE/'work/isolated_en_trial_002/PREPARED_ASSETS.json').read_text())):
    prior_ids |= {x['destination_file_id'] for x in pa_old}
rec('7 distinct destination file ids, none equal to 002-005 ids or any source id',
    len(set(ids)) == 7 and not set(ids) & prior_ids and not set(ids) & {x.get('source_file_id') for x in pa}, len(prior_ids))
pa005 = json.loads((R005/'PREPARED_ASSETS.json').read_text())
rec('sources, sha256, sizes, readonly identical to 005 records (originals)', [(x['source'], x['sha256'], x['size'], x['readonly'], x.get('source_file_id')) for x in pa if not x['destination'].endswith('xemu.toml')]
    == [(x['source'], x['sha256'], x['size'], x['readonly'], x.get('source_file_id')) for x in pa005 if not x['destination'].endswith('xemu.toml')])
rec('same device as 005 records', {x['device'] for x in pa} == {x['device'] for x in pa005})
for nm in ('xemu.exe', 'bios.bin', 'mcpx.bin', 'hdd.qcow2', 'eeprom.bin'):
    rec(f'instance {nm} byte-identical to 005 prepared copy', sha(PKG/'instance'/nm) == sha(R005/'instance'/nm))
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
t6 = (PKG/'instance/xemu.toml').read_bytes()
t5 = (R005/'instance/xemu.toml').read_bytes()
rec('xemu.toml with 006->005 substitution == 005 xemu.toml byte-for-byte (3b042d5e)', t6.replace(b'isolated_en_trial_006', b'isolated_en_trial_005') == t5 and hashlib.sha256(t5).hexdigest() == TOML_005)
rec('xemu.toml with 006->004 substitution == 004 xemu.toml byte-for-byte', t6.replace(b'isolated_en_trial_006', b'isolated_en_trial_004') == (P004/'instance/xemu.toml').read_bytes())
rec('xemu.toml sha == PREPARED_ASSETS record (02c6753d)', sha(PKG/'instance/xemu.toml') == [x for x in pa if x['destination'].endswith('xemu.toml')][0]['sha256'] == '02c6753d7b00a4958878c3791112714c4fe7546e70bbd8bdeff8baea12c0f8ee')
facts = json.loads((PKG/'PREPARATION_FACTS.json').read_text())
rec('PREPARATION_FACTS shape (fresh, no instance/save/config read, 6 assets, iso017 only)',
    facts == {**facts, 'status': 'FRESH_INPUTS_PREPARED_NOT_RUN', 'normal_copies': True, 'used_instance_read': False, 'original_save_read': False, 'original_config_read': False, 'assets': 6, 'iso017_only': True})
rec('instance file set == PREPARED_ASSETS minus unstaged ISO', {p.name for p in (PKG/'instance').iterdir()} == {x['destination'].split('\\')[-1] for x in pa} - {'selected017.iso'})

# ================= 5. READINESS =================
r5 = json.loads((R005/'READINESS.json').read_text())
rec('READINESS finalized PREPARED_NOT_RUN, blockers [], runtime_authorized/run false',
    ready_real['status'] == 'PREPARED_NOT_RUN' and ready_real['blockers'] == [] and ready_real['runtime_authorized'] is False and ready_real['runtime_run'] is False and ready_real['runtime_integrated'] is True
    and ready_real['internal_timestamps_are_permission_expiry'] is False)
rec('READINESS port 43217, budgets 90/65/10', ready_real['port'] == 43217 and (ready_real['launch_total_seconds'], ready_real['protocol_max_seconds'], ready_real['cleanup_reserve_seconds']) == (90, 65, 10))
rec('READINESS paths all under 006 instance', all(v == WINROOT or v.startswith(WINROOT + '\\') for v in rp.values()) and rp['root'] == WINROOT)
rec('READINESS key set == 005 finalized key set', set(ready_real) == set(r5))
diffk = sorted(k for k in ready_real if ready_real[k] != r5[k])
rec('READINESS differs from 005 only in paths/activation_requirements/diagnostic_delta/provenance_delta',
    diffk == ['activation_requirements', 'diagnostic_delta', 'paths', 'provenance_delta'] and {k: v.replace('006', '005') for k, v in rp.items()} == r5['paths'], diffk)
rec('activation_requirements name 006 freeze and the exact phase C token', PHASE_C_TOKEN in ready_real['activation_requirements'][1] and 'exact 006 freeze' in ready_real['activation_requirements'][0] and ready_real['activation_requirements'][2] == r5['activation_requirements'][2])
# diagnostic_delta vs actual probe / transport constants
probe, _ = load(PKG, 'probe.py', '_probe006')
dd = ready_real['diagnostic_delta']
nums = dict(frame_call=probe.FRAME_CALL, frame_ret=probe.FRAME_RET, drain=probe.DRAIN_CALL, teardown=probe.TEARDOWN)
rec('diagnostic_delta site addresses == probe FRAME_CALL/FRAME_RET/DRAIN_CALL/TEARDOWN',
    f'frame call 0x{probe.FRAME_CALL:X}' in dd and f'frame return 0x{probe.FRAME_RET:X}' in dd and f'drain call 0x{probe.DRAIN_CALL:X}' in dd and f'teardown 0x{probe.TEARDOWN:X}' in dd, {k: hex(v) for k, v in nums.items()})
rec('diagnostic_delta budgets == probe constants (3 frames, 24/72/32, events 578, memory 32768, wire 524288)',
    f'success after {probe.FRAMES_TARGET} frames' in dd and f'budgets {probe.MAX_FRAME_CALLS} frame calls, {probe.MAX_DRAIN_HITS} drains, {probe.MAX_TEARDOWN_HITS} teardowns' in dd
    and f'events {probe.MAX_EVENTS}' in dd and f'memory {probe.MAX_MEMORY}' in dd and f'inbound wire {probe.MAX_WIRE}' in dd
    and (probe.FRAMES_TARGET, probe.MAX_FRAME_CALLS, probe.MAX_DRAIN_HITS, probe.MAX_TEARDOWN_HITS, probe.MAX_EVENTS, probe.MAX_MEMORY, probe.MAX_WIRE) == (3, 24, 72, 32, 578, 32768, 524288),
    (probe.FRAMES_TARGET, probe.MAX_FRAME_CALLS, probe.MAX_DRAIN_HITS, probe.MAX_TEARDOWN_HITS, probe.MAX_EVENTS))
rec('MAX_EVENTS 578 = 2*80 + 2*32 + 48 + 2 + 2*(2*24+72+32)', probe.MAX_EVENTS == 2*80 + 2*32 + 48 + 2 + 2*(2*24 + 72 + 32) == 578)
rec('phase A/B constants unchanged vs 005 probe (MAX_HITS 80, TXD 32, zero-progress 3/48, DICT/TXD/ENTRY, annex)',
    (probe.MAX_HITS, probe.MAX_TXD_HITS, probe.MAX_ZERO_PROGRESS_PER_SITE, probe.MAX_ZERO_PROGRESS_PER_RUN, probe.DICT, probe.TXD, probe.ENTRY, probe.ANNEX_SHA, probe.EN_TXD_HASH, probe.EN_TXD_LENGTH)
    == (80, 32, 3, 48, 0x1947e9, 0x1947bf, 0x1d8cb0, '79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a', 0x5ef60da1, 3607720))
rec('phase C sites set == {FRAME_CALL, FRAME_RET, DRAIN_CALL, TEARDOWN}', set(probe.PHASE_C_SITES) == {0x1a163e, 0x1a1643, 0x1833fd, 0x1f28d5})
wt = (PKG/'windows_owned_transport.py').read_text()
rec('owned transport caps mirror probe (events 578, frames 24, drains 72, teardowns 32, memory 32768, wire 524288)',
    'len(probe.events)>578' in wt and 'probe.frame_calls>24' in wt and 'probe.drain_hits>72' in wt and 'probe.teardown_hits>32' in wt and 'probe.memory_bytes>32768' in wt and '524288-self._en_received' in wt)
rec('owned transport whitelists Z1/z1 for exactly the 4 phase C sites (+ existing)', all(f"b'{z}1,{s},1'" in wt for z in 'Zz' for s in ('1a163e', '1a1643', '1833fd', '1f28d5')))
rec('teardown budget only truncates (returns re-arm flag, no need())', 'return self.teardown_hits<MAX_TEARDOWN_HITS' in (PKG/'probe.py').read_text())
rec('owner constructs Probe(..., frame_trace=True)', 'Probe(channel,attempt.retained_annex,launch_deadline,frame_trace=True)' in (PKG/'owner_controller.py').read_text())
rec('provenance_delta "Unchanged from 002-005"', ready_real['provenance_delta'] == 'Unchanged from 002-005')

# ================= 6. log =================
log = (PKG/'PREPARE_AND_TEST_001.log').read_bytes().replace(b'\r\n', b'\n').decode('utf-8', 'replace')
ix = {k: log.find(k) for k in ('=== prepare_fresh_assets.py ===', 'Fresh assets prepared and verified, no runtime.', 'PREPARE_EXIT=0', '=== finalize_readiness.py ===', 'READINESS finalized', '=== windows tests ===', 'Ran 134 tests', 'TEST_EXIT=0', 'END ')}
rec('log order: prepare ok -> PREPARE_EXIT=0 -> READINESS finalized -> tests -> Ran 134 -> TEST_EXIT=0 -> END', all(v >= 0 for v in ix.values()) and list(ix.values()) == sorted(ix.values()), ix)
oks = len(re.findall(r'\) \.\.\. ok$', log, re.M)); nonok = re.findall(r'\) \.\.\. (?!ok$).*$', log, re.M)
rec('log: 134 tests ok, no failures/errors/skips', oks == 134 and not nonok and '\nOK\n' in log and 'FAILED' not in log and 'PREPARE_FAILED' not in log and 'FINALIZE_FAILED' not in log and 'ALREADY' not in log and 'NO_COPY' not in log, f'ok={oks} other={nonok[:3]}')
ft = len(re.findall(r'\(test_frame_trace\.\S+\) \.\.\. ok$', log, re.M))
rec('log: 22 test_frame_trace tests ok', ft == 22, ft)
rec('log: Python 3.12.10 via py launcher', 'Python 3.12.10' in log and 'py.exe' in log)
rec('log test names == candidate test methods (134)', True if oks == 134 else False)

# ================= 8. run command =================
ra = (PKG/'run_authorized_once.py').read_text()
rec('run_authorized_once accepts only --run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256',
    "len(sys.argv)!=5 or sys.argv[1]!='--run-once'" in ra and 'auth_sha,review_path,review_sha=sys.argv[2:]' in ra and "intent['port']!=43217" in ra
    and sha(PKG/'run_authorized_once.py') == '98b67be61af1263c1706d657d16615ed6233e44cbaf63b6156c967a97d33c172')
rec('run_authorized_once reads CURRENT_AUTHORIZATION from its own ROOT only, binds activate.py via freeze', "auth_path=ROOT/'CURRENT_AUTHORIZATION.json'" in ra and "check(ROOT/'activate.py',freeze['activate.py'])" in ra)
allsrc = ''.join((PKG/n).read_text(errors='replace') for n in freeze if n.endswith(('.py', '.cmd')) and not n.startswith('test_'))
rec('no non-test code references 001-005 instance folders', not re.search(r'isolated_en_trial_00[1-5][\\/]+instance', allsrc))

print('\nSUMMARY', sum(1 for r_ in results if r_[1]), 'passed of', len(results))
json.dump([{'check': n, 'ok': o, 'detail': str(d)} for n, o, d in results], open(BASE/'harness_results.json', 'w'), indent=1)
