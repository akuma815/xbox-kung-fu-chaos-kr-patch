from pathlib import Path
import types,json,ctypes as c,struct,hashlib
from ctypes import wintypes as w
r=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work');p=r/'isolated_xemu_launch_003';v=r/'isolated_xemu_launch_review_003'
m=types.ModuleType('offline_review_controller');m.__file__=str(p/'owner_controller.py');exec(compile((p/'owner_controller.py').read_bytes(),m.__file__,'exec'),m.__dict__)
I=(1234,5678,'private.exe');records=[]
class Clock:
 def __init__(self):self.t=0
 def now(self):return self.t
 def sleep(self,x):assert 0<x<=.25;self.t+=x
class Process:
 def poll(self):return None
class API:
 def process_identity(self,p):return I
R={'raw_dwords':{'pid':1234},'decoded':dict(state=2,local_ip='127.0.0.1',local_port=43217,pid=1234)}
for kind in ['delayed','no_rows','post_identity_change','post_exit','conflict']:
 clk=Clock();rec={};api=API();proc=Process();calls=[0]
 def obs(a,port):
  assert port==43217;calls[0]+=1
  if kind=='no_rows':return []
  if kind=='delayed':return [] if clk.t<1.75 else [R]
  if kind=='post_identity_change':a.process_identity=lambda p:(999,5678,'private.exe');return [R]
  if kind=='post_exit':proc.poll=lambda:1;return [R]
  return [R,R]
 try:m.wait_for_owned_listener(api,proc,I,43217,rec,lambda:True,clock=clk.now,sleep=clk.sleep,observe=obs)
 except RuntimeError as e:assert kind!='delayed';out=str(e)
 else:assert kind=='delayed' and clk.t==1.75;out='ready after seven zero samples'
 assert clk.t<=15
 assert len(rec['startup_observations'])==calls[0]
 if kind=='no_rows':assert calls[0]==60 and clk.t==15
 records.append({'case':kind,'outcome':out,'samples':calls[0]})
# Exact six native DWORDs, fake API only; target row surrounded by unrelated ports.
row=lambda port,pid,ip:struct.pack('<6I',2,int.from_bytes(bytes(ip),'little'),int.from_bytes(port.to_bytes(2,'big'),'little'),0,0,pid)
payload=struct.pack('<I',3)+row(43216,9000,[10,0,0,1])+row(43217,1234,[127,0,0,1])+row(43218,9001,[10,0,0,2])
class IP:
 def GetExtendedTcpTable(self,buf,size,*args):
  assert args==(False,2,5,0);size._obj.value=len(payload)
  if buf is None:return 122
  c.memmove(buf,payload,len(payload));return 0
sock=types.SimpleNamespace(ntohs=lambda n:int.from_bytes(n.to_bytes(2,'little'),'big'),inet_ntoa=lambda b:'.'.join(map(str,b)))
fake=types.SimpleNamespace(c=c,w=w,ip=IP(),socket=sock)
filtered=m.observe_target_port(fake,43217);assert len(filtered)==1
assert filtered[0]['raw_dwords']==dict(state=2,local_addr=16777343,local_port=53672,remote_addr=0,remote_port=0,pid=1234)
assert filtered[0]['decoded']==dict(state=2,local_ip='127.0.0.1',local_port=43217,remote_ip='0.0.0.0',remote_port=0,pid=1234)
assert '9000' not in json.dumps(filtered) and '9001' not in json.dumps(filtered)
records.append({'case':'native_target_only_bytes','outcome':'PASS_EXACT_RAW_AND_DECODED'})
result={'status':'PASS_6_INDEPENDENT_FAKE_CASES','controller_sha256':hashlib.sha256((p/'owner_controller.py').read_bytes()).hexdigest(),'actual_process_tcp_socket_calls':0,'cases':records}
(v/'STARTUP_INDEPENDENT_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
