"""Independent narrow callback-clock tests; never constructs Win32 API or sockets."""
import sys,types,hashlib,json
from pathlib import Path
from dataclasses import replace
BASE=Path(__file__).resolve().parent.parent
A=BASE/'ending_rsp_discovery_adapter_002'
for name in ('discovery_adapter','windows_owned_transport'):
 data=(A/(name+'.py')).read_bytes();m=types.ModuleType(name);m.__file__=str(A/(name+'.py'));sys.modules[name]=m;exec(compile(data,m.__file__,'exec'),m.__dict__)
from discovery_adapter import DedicatedPaths,OwnedInstance,ScopeEvidence,DISCOVERY_SCOPE,EXE_SHA256,_validate_scope,DiscoveryError
from windows_owned_transport import WindowsOwnedBroker,PreparationProof
N=1800000000000000000
root=r'C:\fixture\private'
paths=DedicatedPaths(root,*[root+'\\'+x for x in ('xemu.exe','xemu.toml','hdd','eeprom','iso','bios','mcpx','log')])
inst=OwnedInstance('a'*32,42,123,EXE_SHA256,'127.0.0.1',43217,paths)
ev=ScopeEvidence('fixture-only-message','b'*64,N-1000,N+60000000000,inst,DISCOVERY_SCOPE)
def broker(kind):
 b=object.__new__(WindowsOwnedBroker);b._evidence=ev;b._digest=_validate_scope(ev,N);b._process=object();b._fixture=True
 t={'wall':N,'mono':0.0};b._clock=lambda:t['wall'];b._monotonic=lambda:t['mono']
 def callback(*unused):
  t['wall']+=250000;t['mono']+=0.00025
  obs=t['wall']
  if kind=='future':obs+=1
  if kind=='stale':obs-=2000000001
  if kind=='rollback':t['wall']=N-1;obs=t['wall']
  if kind=='expired':t['wall']=ev.expires_unix_ns+1;obs=t['wall']
  if kind=='slow':t['wall']+=3000000000;t['mono']+=3.0;obs=t['wall']
  if kind=='mono_rollback':t['mono']=-1.0
  return PreparationProof(inst,b._digest,'fixture approval','fixture launch','fixture storage',obs,'fixture',True,False,True)
 b._verify=callback
 return b,t
results={}
b,t=broker('normal');assert b._authority()=='fixture';assert t['wall']>N;results['controller_style_callback_timestamp']='PASS'
for kind in ('future','stale','rollback','expired'):
 b,t=broker(kind)
 try:b._authority()
 except DiscoveryError:results[kind]='PASS_REJECTED'
 else:raise AssertionError(kind+' accepted')
# Actual open-owned method, fake identity/listener, callback advances both clocks.
# It must subtract callback work and fail before even requesting a socket object.
b,t=broker('slow');b._state='claimed';b._attestation=object();b._attest=lambda **kw:b._authority();b._listener=lambda:None;b._identity=lambda:None
class NoSocketAPI:
 def new_socket(self):raise AssertionError('Socket factory must not be reached')
b._api=NoSocketAPI()
try:b.open_owned(b._attestation,2.0)
except DiscoveryError as e:
 assert 'deadline' in str(e);results['callback_time_in_open_deadline']='PASS_REJECTED_BEFORE_SOCKET_FACTORY'
else:raise AssertionError('Slow callback admitted')
b,t=broker('mono_rollback');b._state='claimed';b._attestation=object();b._attest=lambda **kw:b._authority();b._listener=lambda:None;b._identity=lambda:None;b._api=NoSocketAPI()
try:b.open_owned(b._attestation,2.0)
except DiscoveryError as e:
 assert 'clock' in str(e);results['monotonic_rollback']='PASS_REJECTED_BEFORE_SOCKET_FACTORY'
else:raise AssertionError('Monotonic rollback admitted')
results['scope']='All dependencies synthetic; no xemu, Win32 API, process lookup or socket object created'
results['backend_sha256']=hashlib.sha256((A/'windows_owned_transport.py').read_bytes()).hexdigest()
(Path(__file__).parent/'FRESHNESS_TEST_RESULTS.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
