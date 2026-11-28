"""Mutation driver. Run ONLY in a scratch copy of tree/work/ (creates mut_* siblings).
Applies one textual mutation per copy of isolated_en_trial_005, runs the candidate
suite inside the copy and this review suite against it. Offline fakes only."""
import os, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE.parent; SRC = WORK / 'isolated_en_trial_005'
M = {
 'site_limit_3_to_4': ('probe.py', 'MAX_ZERO_PROGRESS_PER_SITE=3', 'MAX_ZERO_PROGRESS_PER_SITE=4'),
 'run_limit_47': ('probe.py', 'MAX_ZERO_PROGRESS_PER_RUN=48', 'MAX_ZERO_PROGRESS_PER_RUN=47'),
 'run_limit_49': ('probe.py', 'MAX_ZERO_PROGRESS_PER_RUN=48', 'MAX_ZERO_PROGRESS_PER_RUN=49'),
 'run_limit_check_removed': ('probe.py', "need(self.zero_progress_total<=MAX_ZERO_PROGRESS_PER_RUN,'ZERO_PROGRESS_RUN_LIMIT')", 'pass'),
 'max_events_hard_234': ('probe.py', 'MAX_EVENTS=2*MAX_HITS+2*MAX_TXD_HITS+MAX_ZERO_PROGRESS_PER_RUN+2', 'MAX_EVENTS=234'),
 'transport_guard_left_234': ('windows_owned_transport.py', 'len(probe.events)>274', 'len(probe.events)>234'),
 'transport_guard_275': ('windows_owned_transport.py', 'len(probe.events)>274', 'len(probe.events)>275'),
 'elapsed_wall_clock': ('probe.py', 'round(self.last-self.run_started,3)', 'round(__import__("time").time()-self.run_started,3)'),
 'elapsed_extra_now_call': ('probe.py', 'round(self.last-self.run_started,3)', 'round(self.now()-self.run_started,3)'),
 'elapsed_raw_clock_call': ('probe.py', 'round(self.last-self.run_started,3)', 'round(self.clock()-self.run_started,3)'),
 'run_started_never_set': ('probe.py', 'started=self.now(); self.run_started=started', 'started=self.now()'),
}
def run(cmd, cwd, env=None):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=600)
    tail = [l for l in p.stderr.splitlines() if l.startswith(('Ran ', 'OK', 'FAILED'))]
    return ' | '.join(tail)
out = []
for name, (fn, old, new) in M.items():
    d = WORK / ('mut_' + name)
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(SRC, d); os.chmod(d / fn, 0o644)
    s = (d / fn).read_text(); assert s.count(old) == 1, name
    (d / fn).write_text(s.replace(old, new))
    cand = run([sys.executable, '-m', 'unittest', 'discover', '-p', 'test_*.py'], d)
    env = dict(os.environ, EN005_DIR=str(d))
    rev = run([sys.executable, '-m', 'unittest', 'test_review_005'], HERE, env)
    out.append(f'{name}: candidate[{cand}] review[{rev}]')
    shutil.rmtree(d)
print('\n'.join(out))
