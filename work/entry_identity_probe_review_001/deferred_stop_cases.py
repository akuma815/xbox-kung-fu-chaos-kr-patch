"""Independent test of actual new channel's c ACK then deferred-stop receive path."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
P=ROOT.parent/'entry_identity_probe_001';sys.path.insert(0,str(P))
from test_owned_integration import setup
from test_entry_probe import FakeChannel,F
from entry_probe import EntryProbe
class DelayedStop(FakeChannel):
    def __init__(self,clock,delay):super().__init__();self.clock=clock;self.delay=delay;self.wait=False;self.wait_timeout=None
    def send(self,data,timeout):
        n=super().send(data,timeout)
        if self.commands and self.commands[-1]==b'c' and data!=b'+':self.buffer=b'+';self.wait=True
        return n
    def recv(self,cap,timeout):
        if not self.buffer and self.wait:
            self.wait_timeout=timeout;self.wait=False;self.clock[0]+=self.delay;self.buffer=F.frame(b'T05thread:1;')
        return super().recv(cap,timeout)
rows=[]
for delay,expected in [(59,'SYNTHETIC_ENTRY_SEQUENCE_PASS'),(61,'UNRESOLVED')]:
    clock=[0.0];wire=DelayedStop(clock,delay)
    p,api,b,t,d=setup(wire);b._monotonic=lambda:clock[0]
    ch=b.open_owned(b.claim(t,d),2)
    result=EntryProbe(ch,clock=lambda:clock[0]).run()
    rows.append({'delay':delay,'requested_timeout':wire.wait_timeout,'passed':result['status']==expected,'result':result,'connects':api.sock.connected,'closed':wire.closed})
report={'files':{f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in ['entry_probe.py','windows_owned_transport.py','discovery_adapter.py']},'cases':rows}
(ROOT/'DEFERRED_STOP_CASES.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
