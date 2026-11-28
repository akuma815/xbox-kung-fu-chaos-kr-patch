from pathlib import Path
import types,json,ctypes as c,socket
from ctypes import wintypes as w
ROOT=Path(__file__).resolve().parent
m=types.ModuleType('controller_fixture');m.__file__=str(ROOT/'owner_controller.py')
exec(compile((ROOT/'owner_controller.py').read_bytes(),m.__file__,'exec'),m.__dict__)
identity=(1234,5678,'private.exe');results=[]
class Clock:
 def __init__(self):self.t=0
 def now(self):return self.t
 def sleep(self,t):self.t+=t
class Process:
 def poll(self):return None
class API:
 def process_identity(self,p):return identity

def row(pid=1234,ip='127.0.0.1',state=2):return {'raw_dwords':{},'decoded':dict(pid=pid,local_ip=ip,local_port=43217,state=state)}
def case(name,observe,expected=None,api=None,process=None):
 clock=Clock();record={}
 try:m.wait_for_owned_listener(api or API(),process or Process(),identity,43217,record,lambda:True,clock=clock.now,sleep=clock.sleep,observe=lambda a,p:observe(clock,record))
 except RuntimeError as e:
  assert expected and expected in str(e),(name,str(e));outcome=str(e)
 else:
  assert expected is None,name;outcome='ready'
 assert clock.t<=15.0
 results.append(dict(name=name,outcome=outcome,samples=len(record['startup_observations']),elapsed=clock.t))
case('immediate_exact_owner',lambda c,r:[row()])
case('not_ready_at_one_second_then_ready',lambda c,r:[] if c.t<1.5 else [row()])
case('absent_for_15_seconds',lambda c,r:[],'deadline')
case('wildcard_abort',lambda c,r:[row(ip='0.0.0.0')],'Wrong owner')
case('different_owner_abort',lambda c,r:[row(pid=4321)],'Wrong owner')
case('duplicate_abort',lambda c,r:[row(),row()],'Ambiguous')
case('established_abort',lambda c,r:[row(state=5)],'Wrong owner')
class Exited(Process):
 def poll(self):return 1
case('startup_exit_abort',lambda c,r:[row()],'exited',process=Exited())
class Other(API):
 def process_identity(self,p):return (999,5678,'private.exe')
case('identity_change_abort',lambda c,r:[row()],'identity',api=Other())
def late(clock,record):clock.t=15.1;return [row()]
clock=Clock()
try:m.wait_for_owned_listener(API(),Process(),identity,43217,{},lambda:True,clock=clock.now,sleep=clock.sleep,observe=lambda a,p:late(clock,{}))
except RuntimeError as e:assert 'deadline' in str(e);results.append({'name':'deadline_during_query','outcome':str(e)})
else:raise AssertionError('late readiness admitted')
# Native byte layout simulation: three rows, only exact target local port survives.
class Row(c.Structure):_fields_=[(n,w.DWORD) for n in ('state','local_addr','local_port','remote_addr','remote_port','pid')]
assert c.sizeof(Row)==24 and c.sizeof(w.DWORD)==4
raw=[]
for port,pid in [(12345,999),(43217,1234),(54321,888)]:
 rr=Row(2,int.from_bytes(socket.inet_aton('127.0.0.1'),'little'),socket.htons(port),0,0,pid);raw.append(bytes(rr))
payload=(3).to_bytes(4,'little')+b''.join(raw)
class IP:
 def GetExtendedTcpTable(self,buffer,size,*args):
  size._obj.value=len(payload)
  if buffer is None:return 122
  c.memmove(buffer,payload,len(payload));return 0
native=types.SimpleNamespace(c=c,w=w,socket=socket,ip=IP())
out=m.observe_target_port(native,43217)
assert len(out)==1 and out[0]['decoded']['local_port']==43217 and out[0]['decoded']['pid']==1234 and out[0]['decoded']['local_ip']=='127.0.0.1'
assert out[0]['raw_dwords']['local_port']==socket.htons(43217)
results.append({'name':'native_layout_target_only','outcome':'PASS','retained_rows':out})
(ROOT/'STARTUP_TEST_RESULTS.json').write_text(json.dumps({'status':'PASS_OFFLINE_ONLY','native_API_calls':0,'cases':results},indent=2))
print('PASS',len(results),'narrow offline startup cases; zero native process/TCP/socket calls')
