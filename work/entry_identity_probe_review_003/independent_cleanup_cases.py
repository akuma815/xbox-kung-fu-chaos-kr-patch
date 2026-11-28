"""Original-handle cleanup reserve fake cases only."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parent;P=R.parent/'entry_identity_probe_003';sys.path.insert(0,str(P))
from owner_controller import cleanup_owned
class Process:
 def __init__(self):self.returncode=None;self.terminated=0;self.waits=[];self.closed=0;self._handle=self
 def poll(self):return self.returncode
 def terminate(self):self.terminated+=1
 def wait(self,timeout):self.waits.append(timeout);self.returncode=-1
 def Close(self):self.closed+=1
class API:
 def process_identity(self,p):return (42,123,'pinned.exe')
rows=[]
for now,wait,expected in [(83,5,'owned_process_exit_observed'),(87,3,'owned_process_exit_observed'),(91,None,'uncertain')]:
 p=Process();record={};cleanup_owned(p,API(),(42,123,'pinned.exe'),record,lambda:None,launch_deadline=90,clock=lambda:now)
 rows.append({'now':now,'passed':p.terminated==1 and p.waits==([] if wait is None else [wait]) and record['cleanup']==expected,'record':record,'waits':p.waits,'terminated':p.terminated,'handle_closed':p.closed})
for bad in [float('nan'),79.0]:
 p=Process();record={};cleanup_owned(p,API(),(42,123,'pinned.exe'),record,lambda:None,launch_deadline=90,clock=lambda:bad,not_before=80)
 rows.append({'invalid_clock':str(bad),'passed':p.terminated==1 and p.waits==[] and record['cleanup']=='uncertain','record':record})
out={'owner_controller_sha256':hashlib.sha256((P/'owner_controller.py').read_bytes()).hexdigest(),'cases':rows}
(R/'INDEPENDENT_CLEANUP_CASES.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
