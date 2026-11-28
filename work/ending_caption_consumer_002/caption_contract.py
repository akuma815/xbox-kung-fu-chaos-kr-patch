"""Host-only executable contract. Not emulator code, not machine-code verification."""
from dataclasses import dataclass
import json
from pathlib import Path
@dataclass(frozen=True)
class Token:
    epoch:int; generation:int; wrapper_id:int; voice_id:int
class Caption:
    def __init__(self):self.epoch=1;self.generation=0;self.token=None;self.visible=False;self.object=None;self.retired=[];self.queued=False;self.freed=[]
    def start(self,wrapper,voice,obj):
        self.clear();self.generation+=1
        if wrapper is None or obj is None:return None
        self.token=Token(self.epoch,self.generation,wrapper,voice);self.object=obj;self.visible=True
        return self.token
    def clear(self,token=None):
        if token is not None and token!=self.token:return
        self.visible=False;self.token=None
        if self.object is not None:self.retired.append(self.object);self.object=None
    def exit(self):self.clear();self.epoch+=1
    def pre_render_reclaim(self):
        assert not self.queued,'cannot destroy render-queued references'
        self.freed+=self.retired;self.retired=[]
    def queue(self,nodes,used,capacity=256):
        assert 0<=used<=capacity and nodes>=0
        if not self.visible or nodes>(capacity-used)//2:return used
        self.queued=True;return used+2*nodes
    def drain(self):self.queued=False
    def immediate_draw(self,scene_ok,phase_ok):
        # Model callback gate only. Actual game function/phase integration remains unimplemented.
        return self.object if self.visible and scene_ok and phase_ok else None

def run():
 results=[]
 def ok(n,c):assert c,n;results.append({'case':n,'pass':True})
 c=Caption();a=c.start(7,100,'A');ok('selected_success',c.immediate_draw(True,True)=='A')
 ok('scene_and_phase_gates',c.immediate_draw(False,True) is None and c.immediate_draw(True,False) is None)
 c.clear(a);ok('stop_hides_before_worker_completion',not c.visible)
 c.pre_render_reclaim();ok('retired_object_reclaimed',c.freed==['A'])
 a=c.start(7,100,'A2');b=c.start(8,101,'B');c.clear(a);ok('late_completion_does_not_clear_replacement',c.token==b and c.visible)
 c.exit();c.clear(b);ok('scene_exit_invalidates_old_identity',not c.visible and c.epoch==2)
 c.pre_render_reclaim();ok('exit_reclaims_objects',c.retired==[] and c.freed==['A','A2','B'])
 ok('failed_start_never_displays',c.start(None,102,'C') is None and not c.visible)
 ok('failed_object_never_displays',c.start(9,102,None) is None and not c.visible)
 c.start(10,103,'D');ok('queue_exact_capacity',c.queue(5,246)==256)
 c.clear()
 try:c.pre_render_reclaim()
 except AssertionError:ok('queued_destruction_rejected',True)
 else:raise AssertionError('unsafe destruction accepted')
 c.drain();c.pre_render_reclaim();ok('reclaim_after_drain',c.freed[-1]=='D')
 c.start(11,104,'E');ok('queue_one_slot_short_skips',c.queue(5,247)==247 and not c.queued)
 ok('immediate_draw_does_not_enqueue',c.immediate_draw(True,True)=='E' and not c.queued)
 # Same pointer/ID after wrap must still carry a distinct captured event generation.
 old=c.token;new=c.start(11,104,'F');c.clear(old);ok('generation_distinguishes_reused_identity',c.token==new and c.visible)
 # Counterexample for the old HUD-adjacent queue proposal: local capacity check cannot reserve later submissions.
 used=240;used+=2*5;later=8;ok('early_capacity_check_is_not_global_safety',used<=256 and used+later>256)
 return {'scope':'host model only; no actual event transport/thread/lifetime or allocator proof','cases':results,'passed':len(results)}
if __name__=='__main__':
 out=run();s=json.dumps(out,indent=2)+'\n';p=Path(__file__).with_name('model_tests.json')
 import sys
 if '--check' in sys.argv:assert p.read_text()==s
 else:
  with p.open('x') as f:f.write(s)
 print('PASS',out['passed'],'host-only contract cases')
