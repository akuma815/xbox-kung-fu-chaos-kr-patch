"""Independent invented-channel checks only; never constructs live dependencies."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
P=ROOT.parent/'entry_identity_probe_001'
sys.path.insert(0,str(P))
from test_entry_probe import FakeChannel
from entry_probe import EntryProbe
class Clock:
    def __init__(self):self.now=0.0
    def __call__(self):return self.now
class LateReply(FakeChannel):
    def __init__(self,clock,command,delay):
        super().__init__();self.clock=clock;self.command=command;self.delay=delay;self.late=False
    def recv(self,cap,timeout):
        data=super().recv(cap,timeout)
        if self.commands and self.commands[-1]==self.command and not self.late:
            self.clock.now+=self.delay;self.late=True
        return data
rows=[]
for name,cmd,delay in [('late_removal_per_io',b'z1,1d8cb0,1',3),('late_removal_total',b'z1,1d8cb0,1',91),('late_insertion_per_io',b'Z1,1d8cb0,1',3)]:
    clock=Clock();channel=LateReply(clock,cmd,delay)
    result=EntryProbe(channel,clock=clock).run()
    rows.append(dict(case=name,passed=result['status']=='UNRESOLVED',result=result))
report={'tested_sha256':hashlib.sha256((P/'entry_probe.py').read_bytes()).hexdigest(),'cases':rows}
(ROOT/'INDEPENDENT_CASES.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
