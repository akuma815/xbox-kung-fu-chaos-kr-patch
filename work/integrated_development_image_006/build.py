"""Original-source ISO006 composition. No build without a reviewed, pinned selection."""
import argparse, copy, hashlib, importlib.util, json, os, pathlib, shutil, sys
sys.dont_write_bytecode = True
if sys.flags.optimize:
    raise RuntimeError('Optimized Python forbidden')
W = pathlib.Path(__file__).resolve().parent
R = W.parents[1]
OLD = R / 'work/integrated_development_image_005'
B = R / 'build/poc_integrated_1010_006'
BASE = R / 'build/poc_integrated_1010_005/KungFuChaos_Integrated1010_Spacing2_Dev_005.iso'
BASE_SHA = '671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f'
sys.path.insert(0, str(OLD))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
old = load('frozen005', OLD / 'build.py')
ck, H, fh, enc, put = old.ck, old.H, old.fh, old.enc, old.put
LIMITS = [s for s in old.LIMITS if 'No 195-byte' not in s] + [
    'Only English load_back loading logo changed; other HUD images and title video remain original. No LIVES or 195-byte alias change.',
    'Loading-logo native visual review is static only. Locale selection, residency, GPU upload, rendering and loading-bar runtime remain unverified.',
    'All ISO005 limitations remain applicable except its statement that no image was inserted.',
    'Runtime verification: NOT_RUN.']

def transform(block, pos, writes):
    out = bytearray(block)
    for w in writes:
        o = w['offset']; before = bytes.fromhex(w['before_hex']); after = bytes.fromhex(w['after_hex'])
        lo, hi = max(pos, o), min(pos + len(block), o + len(before))
        if lo < hi:
            a, b, c, d = lo-pos, hi-pos, lo-o, hi-o
            ck(block[a:b] == before[c:d], 'expected source mismatch')
            out[a:b] = after[c:d]
    return bytes(out)
old.transform = transform  # In-memory performance adapter; frozen files never edited.

def baseline():
    pins, assets, fs, plan = old.prepare()
    ck(json.loads((old.B/'expected_writes.json').read_bytes()) == json.loads(enc(plan)), 'ISO005 plan drift')
    report = old.verify(BASE, assets, fs, plan)
    ck(report['output_sha256'] == BASE_SHA and report['output_size'] == 3482644480, 'ISO005 identity')
    ck(report['actual_changed_prefix_bytes'] == 62, 'ISO005 source delta')
    ck(json.loads((old.B/'verification.json').read_bytes()) == json.loads(enc(report)), 'ISO005 report drift')
    ff = old.iso003.parse_independent(BASE)
    ck(ff['loader_en.group'] == fs['loader_en.group'], 'loader baseline/source metadata')
    with BASE.open('rb') as f:
        e = ff['loader_en.group']; f.seek(e['offset']); loader = f.read(e['size'])
    ck(e['size'] == 204800 and H(loader) == '64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca', 'loader baseline identity')
    return pins, assets, fs, plan, ff, loader

def selection(path):
    s = json.loads(path.read_bytes())
    ck(s['schema'] == 'kungfu_iso006_selection_v1', 'selection schema')
    ck(s['authorized_build'] is True and s['native_visual_review'] == 'accepted_for_development' and s['independent_native_review'] == 'PASS', 'selection/review not authorized')
    ck(s['candidate_group'] in s['pins'] and s['candidate_payload'] in s['pins'], 'candidate pins absent')
    ck(s['visual_evidence'] in s['pins'] and s['independent_evidence'] in s['pins'], 'review evidence pins absent')
    for p, h in s['pins'].items():
        ck((R/p).resolve().is_relative_to(R.resolve()), 'pin outside project')
        ck(fh(R/p) == h, 'selection pin drift: '+p)
    ck(s['pins'].get(str((W/'build.py').relative_to(R)).replace('\\','/')) == fh(W/'build.py'), 'producer not pinned')
    return s

def prepare(path):
    s = selection(path)
    pins, assets, fs, plan, ff, loader = baseline()
    validator_path = R/'work/loading_logo_patch_001/validate_native_candidate.py'
    for p in [validator_path, validator_path.parent/'source_and_roundtrip.json']:
        ck(s['pins'].get(p.relative_to(R).as_posix()) == fh(p), 'validator/policy pin absent')
    v = load('native_validator006', validator_path)
    ck(v.src == loader, 'validator source differs from parsed baseline')
    payload = (R/s['candidate_payload']).read_bytes()
    gate = v.verify(payload)
    data = (R/s['candidate_group']).read_bytes()
    ck(len(data) == len(loader) == 204800, 'loader growth forbidden')
    independent=json.loads((R/s['independent_evidence']).read_bytes())['candidate']
    ck(independent['status']=='PASS' and independent['archive_sha256']==H(data) and independent['payload_sha256']==H(payload), 'independent evidence candidate mismatch')
    ck(s['independent_write_set'] in s['pins'], 'independent write set unpinned')
    independent_writes=json.loads((R/s['independent_write_set']).read_bytes())
    ck(independent_writes['status']=='PASS', 'independent write set failed')
    fields=['archive_offset','size','expected_source_hex','final_hex']
    ck([{k:w[k] for k in fields} for w in gate['expected_writes']]==[{k:w[k] for k in fields} for w in independent_writes['writes']], 'independent expected writes mismatch')
    visual=json.loads((R/s['visual_evidence']).read_bytes())
    ck(visual['selected_files_sha256']['loader_en.group']==H(data) and visual['selected_files_sha256']['load_back.bc3']==H(payload), 'visual evidence candidate mismatch')
    rebuilt = bytearray(loader); writes = []
    for w in gate['expected_writes']:
        a = w['archive_offset']; z = a + w['size']
        ck(loader[a:z].hex() == w['expected_source_hex'], 'block source mismatch')
        rebuilt[a:z] = bytes.fromhex(w['final_hex'])
        writes.append(dict(writer='loading_logo_en_bc3', offset=ff['loader_en.group']['offset']+a, before_hex=w['expected_source_hex'], after_hex=w['final_hex']))
    ck(writes and bytes(rebuilt) == data, 'candidate not exact registered block composition, or no-op')
    assets['loader_en.group'] = data
    plan = copy.deepcopy(plan); plan['writes'] += writes; plan['writes'].sort(key=lambda w:w['offset'])
    protected=[]; end=0
    for w in plan['writes']:
        a=bytes.fromhex(w['before_hex']); b=bytes.fromhex(w['after_hex']); o=w['offset']
        ck(end <= o and o+len(a) <= plan['source_size'] and len(a)==len(b), 'overlap/bounds')
        protected.append([end,o]); end=o+len(a)
    protected.append([end,plan['source_size']]); plan['protected_ranges']=protected
    plan.update(limits=LIMITS, baseline_limits=old.LIMITS, baseline_sha256=BASE_SHA,
        loading_native_gate=gate, selected_loading=s, selection_sha256=fh(path),
        baseline_filesystem=ff, loader_placement_source='parsed immutable ISO005 filesystem',
        baseline_three_changes_preserved=True)
    ck(plan['output_size']==3482644480 and sum(a['size'] for a in plan['appends'])==4321280, 'geometry changed')
    pins.update(s['pins']); pins[path.relative_to(R).as_posix()]=fh(path)
    return pins, assets, fs, plan

def verify(target, assets, fs, plan):
    report=old.verify(target, assets, fs, plan)
    report.update(unchanged_files=396, limits=LIMITS, baseline_limits=old.LIMITS,
        baseline_sha256=BASE_SHA, baseline_filesystem_unchanged=True,
        loading_native_gate=plan['loading_native_gate'], runtime_verification='NOT_RUN')
    ck(old.iso003.parse_independent(target)==plan['baseline_filesystem'], 'ISO005 filesystem identities changed')
    # Independent whole-byte delta against baseline: only registered loader blocks.
    writes=[w for w in plan['writes'] if w['writer']=='loading_logo_en_bc3']
    hs=hashlib.sha256(); pos=changed=0
    with BASE.open('rb') as a, target.open('rb') as b:
        while x:=a.read(8*1024*1024):
            y=b.read(len(x)); ck(y==transform(x,pos,writes), 'non-loader ISO005 difference')
            if x!=y: changed+=sum(i!=j for i,j in zip(x,y))
            hs.update(x); pos+=len(x)
        ck(not b.read(1), 'baseline comparison tail')
    ck(hs.hexdigest()==BASE_SHA and pos==3482644480, 'baseline drift')
    report['actual_changed_bytes_from_005']=changed
    report['all_final_bytes_verified_against_005_plus_loading_blocks']=True
    return report

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--selection',type=pathlib.Path)
    ap.add_argument('--mode',choices=['baseline','prepare','build','verify'],default='baseline')
    a=ap.parse_args()
    if a.mode=='baseline':
        _,_,_,p,ff,_=baseline()
        print(json.dumps({'status':'BASELINE_PASS_NO_BUILD','sha256':BASE_SHA,'loader_entry':ff['loader_en.group'],'source_delta_bytes':62,'files':400,'directories':23})); return
    ck(a.selection is not None, 'reviewed selection required')
    pins,assets,fs,plan=prepare(a.selection.resolve())
    target=B/'KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso'
    if a.mode=='prepare':
        print(json.dumps({'status':'PREPARED_NO_BUILD','loading_block_writes':len(plan['loading_native_gate']['expected_writes']),'output_size':plan['output_size']})); return
    if a.mode=='verify':
        ck(json.loads((B/'expected_writes.json').read_bytes())==json.loads(enc(plan)), 'plan drift')
        report=verify(target,assets,fs,plan)
        ck(json.loads((B/'verification.json').read_bytes())==json.loads(enc(report)), 'report drift')
        print('READ_ONLY_PASS '+report['output_sha256']); return
    ck(not B.exists(), 'build directory collision')
    ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'disk space')
    B.mkdir(); put(B/'expected_writes.json',enc(plan)); put(B/'frozen_pins.json',enc(pins))
    put(B/'NON_DISTRIBUTABLE.txt', ('\n'.join(LIMITS)+'\n').encode())
    partial=target.with_suffix('.iso.partial'); pos=0; hs=hashlib.sha256()
    with old.SOURCE.open('rb') as src, partial.open('xb') as dst:
        while x:=src.read(8*1024*1024):
            hs.update(x); dst.write(transform(x,pos,plan['writes'])); pos+=len(x)
        ck(pos==plan['source_size'] and hs.hexdigest()==old.SH,'immutable source full hash')
        for w in plan['appends']:
            ck(dst.tell()==w['offset'],'append placement'); dst.write(assets[w['writer']])
        dst.flush(); os.fsync(dst.fileno())
    report=verify(partial,assets,fs,plan)
    for p,h in pins.items(): ck(fh(R/p)==h,'postbuild pin drift: '+p)
    put(B/'verification.json',enc(report)); ck(not target.exists(),'output collision'); partial.rename(target)
    put(B/'manifest.json',enc({'artifact':target.name,'sha256':report['output_sha256'],'bytes':report['output_size'],'limits':LIMITS,'expected_writes_sha256':fh(B/'expected_writes.json'),'verification_sha256':fh(B/'verification.json'),'frozen_pins_sha256':fh(B/'frozen_pins.json')}))
    print('STATIC_DEVELOPMENT_PASS '+report['output_sha256'])
if __name__=='__main__': main()
