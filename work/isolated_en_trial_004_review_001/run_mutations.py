"""Mutation harness (reviewer tool). Copies the candidate to a scratch sibling directory,
applies one textual mutation, then runs (a) test_review.py and (b) the candidate's own suite.
Only python unittest subprocesses are started; no xemu/socket/Win32. Usage:
    PYTHONDONTWRITEBYTECODE=1 python3 run_mutations.py <candidate_dir> <scratch_parent>
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

MUTATIONS = [
    ('M01_skip_hash_check', 'probe.py',
     "need(self.word(r['ebx'],0,'txd_descriptor_hash')==EN_TXD_HASH,",
     "need(self.word(r['ebx'],0,'txd_descriptor_hash')==EN_TXD_HASH or True,"),
    ('M02_skip_length_check', 'probe.py',
     "need(r['eax']==EN_TXD_LENGTH,", "need(r['eax']==EN_TXD_LENGTH or True,"),
    ('M03_keep_txd_trap_after_selection', 'probe.py',
     "self.trap(TXD,False); self.trap(READER,True)", "self.trap(READER,True)"),
    ('M04_reader_trap_installed_from_start', 'probe.py',
     "            self.trap(TXD,True)\n            while True:",
     "            self.trap(TXD,True); self.trap(READER,True)\n            while True:"),
    ('M04b_reader_trap_from_start_consistent', 'probe.py', [
     ("            self.trap(TXD,True)\n            while True:",
      "            self.trap(TXD,True); self.trap(READER,True)\n            while True:"),
     ("self.trap(TXD,False); self.trap(READER,True)", "self.trap(TXD,False)")]),
    ('M05_reader_outside_guard_removed', 'probe.py',
     "need(self.en_txd is not None and r['ebx']", "need(True or self.en_txd is not None and r['ebx']"),
    ('M05b_reader_guard_ebx_only', 'probe.py',
     "r['ebx']==self.en_txd['ebx'] and r['ebp']==self.en_txd['ebp']", "r['ebx']==self.en_txd['ebx']"),
    ('M06_txd_step_allows_eax_change', 'probe.py',
     "TXD:(b'\\x8d\\x4c\\x24\\x10',0,('eax','ebx','ebp','esi','edi'))}",
     "TXD:(b'\\x8d\\x4c\\x24\\x10',0,('ebx','ebp','esi','edi'))}"),
    ('M07_transport_guard_138_64_left', 'windows_owned_transport.py',
     "len(probe.events)>234 or probe.hits>80", "len(probe.events)>138 or probe.hits>64"),
    ('M07b_transport_txd_guard_dropped', 'windows_owned_transport.py',
     " or probe.txd_hits>32", ""),
    ('M08_transport_whitelist_missing_1947bf', 'windows_owned_transport.py',
     ",\n               b'Z1,1947bf,1',b'z1,1947bf,1'}", "}"),
    ('M09_skip_name_check', 'probe.py',
     "!=b'global_en.group\\0':\n            event['rejection']='other_group_txd'",
     "!=b'global_en.group\\0' and False:\n            event['rejection']='other_group_txd'"),
    ('M10_txd_budget_off_by_one', 'probe.py',
     "need(self.txd_hits<=MAX_TXD_HITS,", "need(self.txd_hits<=MAX_TXD_HITS+1,"),
    ('M11_txd_counted_as_reader_hits', 'probe.py',
     "self.txd_hits+=1; need(self.txd_hits<=MAX_TXD_HITS,'TXD_HIT_BUDGET')",
     "self.hits+=1; self.txd_hits+=1; need(self.txd_hits<=MAX_TXD_HITS,'TXD_HIT_BUDGET')"),
    ('M12_txd_step_wrong_size', 'probe.py',
     "TXD:(b'\\x8d\\x4c\\x24\\x10',0,", "TXD:(b'\\x8d\\x4c\\x24',0,"),
    ('M13_initial_txd_code_check_removed', 'probe.py',
     "need(self.mem(TXD-3,0,7,'initial_code')==b'\\x8b\\x43\\x0c\\x8d\\x4c\\x24\\x10','TXD_CODE')",
     "pass"),
    ('M14_final_txd_code_check_removed', 'probe.py',
     "need(self.mem(TXD-3,0,7,'final_code')==b'\\x8b\\x43\\x0c\\x8d\\x4c\\x24\\x10','FINAL_TXD_CODE')",
     "pass"),
    ('M15_txd_cursor_check_removed', 'probe.py',
     "need(cursor>=0x3824c0 and (cursor-0x3824c0)%0x54==0,'TXD_JOB_CURSOR')", "pass"),
    ('M16_selection_inserts_dict_too_early', 'probe.py',
     "self.trap(TXD,False); self.trap(READER,True)",
     "self.trap(TXD,False); self.trap(READER,True); self.trap(DICT,True)"),
    ('M17_txd_after_selection_check_removed', 'probe.py',
     "need(self.en_txd is None,'TXD_AFTER_SELECTION')", "pass"),
    ('M18_event_budget_formula', 'probe.py',
     "MAX_EVENTS=2*MAX_HITS+2*MAX_TXD_HITS+MAX_ZERO_PROGRESS_PER_RUN+2",
     "MAX_EVENTS=2*MAX_HITS+MAX_TXD_HITS+MAX_ZERO_PROGRESS_PER_RUN+2"),
]


def summarize(out):
    m = re.search(r'Ran (\d+) tests', out)
    f = re.search(r'FAILED \(([^)]*)\)', out)
    fails = re.findall(r'^(FAIL|ERROR): (\S+) \((\S+)\)', out, re.M)
    known = {'test_inputs_private_attributes_and_config', 'test_controller_without_authority_never_launches'}
    real = [x for x in fails if x[1] not in known]
    return int(m[1]) if m else None, f[1] if f else 'OK', real


def main(cand, parent):
    cand, parent = Path(cand).resolve(), Path(parent).resolve()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    results = []
    for m in MUTATIONS:
        name, fname = m[0], m[1]
        edits = m[2] if len(m) == 3 else [(m[2], m[3])]
        dst = parent / ('mut_' + name)
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(cand, dst)
        os.chmod(dst / fname, 0o644)
        src = (dst / fname).read_text()
        for old, new in edits:
            n = src.count(old)
            assert n == 1, (name, n, old)
            src = src.replace(old, new)
        (dst / fname).write_text(src)
        rv = subprocess.run([sys.executable, str(HERE / 'test_review.py')], cwd=str(HERE),
                            env=dict(env, REVIEW_CANDIDATE_DIR=str(dst)),
                            capture_output=True, text=True, timeout=900)
        cs = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-p', 'test_*.py'],
                            cwd=str(dst), env=env, capture_output=True, text=True, timeout=900)
        r_ran, r_stat, r_fail = summarize(rv.stdout + rv.stderr)
        c_ran, c_stat, c_fail = summarize(cs.stdout + cs.stderr)
        row = dict(mutation=name, file=fname,
                   review_tests_ran=r_ran, review_caught=bool(r_fail),
                   review_failing=sorted({x[1] for x in r_fail}),
                   candidate_tests_ran=c_ran, candidate_caught=bool(c_fail),
                   candidate_failing=sorted({x[1] for x in c_fail}))
        row['caught'] = row['review_caught'] or row['candidate_caught']
        results.append(row)
        print(json.dumps(row), flush=True)
        shutil.rmtree(dst)
    return results


if __name__ == '__main__':
    res = main(sys.argv[1], sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    if out:
        out.write_text(json.dumps(res, indent=1))
