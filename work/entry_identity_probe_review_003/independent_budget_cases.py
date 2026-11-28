"""Independent budget-risk cases; invented byte channel/clock only."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parent;P=R.parent/'entry_identity_probe_003';sys.path.insert(0,str(P))
from entry_probe import EntryProbe
from test_entry_probe import FakeChannel,F
class Clock:
 def __init__(self,t=0):self.now=float(t)
 def __call__(self):return self.now
class Stop(FakeChannel):
 def __init__(self,clock,delay):super().__init__();self.clock=clock;self.delay=delay;self.wait=False;self.timeout=None
 def send(self,data,timeout):
  n=super().send(data,timeout)
  if self.commands and self.commands[-1]==b'c' and data!=b'+':self.buffer=b'+';self.wait=True
  return n
 def recv(self,cap,timeout):
  if not self.buffer and self.wait:
   self.timeout=timeout;self.clock.now+=self.delay;self.wait=False;self.buffer=F.frame(b'T05thread:1;')
  return super().recv(cap,timeout)
rows=[]
for start,delay,expected in [(70,9,'SYNTHETIC_ENTRY_SEQUENCE_PASS'),(70,11,'UNRESOLVED'),(80,0,'UNRESOLVED')]:
 clock=Clock(start);c=Stop(clock,delay);r=EntryProbe(c,clock=clock,launch_deadline=90).run()
 rows.append(dict(case=f'launch_start{start}_stop_delay{delay}',passed=r['status']==expected and c.closed==1,stop_timeout=c.timeout,closed=c.closed,result=r))
class Late(FakeChannel):
 def __init__(self,clock,cmd):super().__init__();self.clock=clock;self.cmd=cmd
 def recv(self,cap,timeout):
  data=super().recv(cap,timeout)
  if self.commands[-1]==self.cmd:self.clock.now=81.0
  return data
for cmd in [b'Z1,1d8cb0,1',b'z1,1d8cb0,1']:
 clock=Clock(79);c=Late(clock,cmd);r=EntryProbe(c,clock=clock,launch_deadline=90).run()
 rows.append(dict(case='late_absolute_'+cmd.decode(),passed=r['status']=='UNRESOLVED' and c.commands.count(cmd)==1 and c.commands[-1]==cmd and c.closed==1,result=r,closed=c.closed))
report={'entry_probe_sha256':hashlib.sha256((P/'entry_probe.py').read_bytes()).hexdigest(),'cases':rows}
(R/'INDEPENDENT_BUDGET_CASES.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
