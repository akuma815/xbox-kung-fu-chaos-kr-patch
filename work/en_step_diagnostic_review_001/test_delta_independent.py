"""Independent frozen diagnostic delta tests. Invented byte channels only."""
from pathlib import Path
import sys,unittest,importlib.util,json,copy
WORK=Path(__file__).resolve().parents[1]
CANDIDATE=WORK/'en_step_diagnostic_001'
sys.path.insert(0,str(CANDIDATE))
import probe as candidate
from test_probe import Fake,ANNEX,BASE,P,READER
spec=importlib.util.spec_from_file_location('baseline_probe',WORK/'en_resource_probe_001/probe.py')
baseline=importlib.util.module_from_spec(spec);spec.loader.exec_module(baseline)
REGS={'eip','esp','eax','ebx','ebp','esi','edi'}

def execute(module,kw=None,cls=Fake):
 f=cls(**(kw or {}));r=module.Probe(f,ANNEX,90.,clock=lambda:0.).run();return r,f

def without_diagnostics(r):
 r=copy.deepcopy(r);r.pop('last_control_observation',None)
 for e in r['events']:e.pop('selected_registers',None)
 return r

class IndependentDiagnostic(unittest.TestCase):
 def compare(self,kw=None,cls=Fake):
  old,of=execute(baseline,kw,cls);new,nf=execute(candidate,kw,cls)
  self.assertEqual(without_diagnostics(new),old)
  self.assertEqual(nf.commands,of.commands);self.assertEqual(nf.closed,of.closed)
  return new,nf
 def test_differential_matrix(self):
  cases=[{}, {'names':['other','fe_font_simple','later']}, {'names':['other']*3},
   {'names':['fe_font_simple','fe_font_simple']}, {'regs_override':{0:{'esp':0xfffffff0}}},
   {'regs_override':{0:{'eax':0}}}, {'regs_override':{1:{'eax':0}}},
   {'regs_override':{('step',0):{'eip':0x12345678}}},
   {'regs_override':{('step',0):{'esp':P}}}, {'regs_override':{('step',0):{'eax':8}}},
   {'override':{b's':b'T02thread:1;'}}, {'override':{b's':b'T05thread:2;'}},
   {'override':{b's':b'OK'}}, {'override':{(b'g',3):b'00'*343}},
   {'override':{(b'g',3):b'xx'*344}}, {'fault':('close','uncertain')}]
  for command in (b'c',b's',b'Z1,1f5592,1',b'z1,1f5592,1'):
   for mode in ('send','nack','noack','timeout','checksum'):cases.append({'fault':(command,mode)})
  self.assertEqual(len(cases),36)
  for i,kw in enumerate(cases):
   with self.subTest(case=i):self.compare(kw)
 def test_third_step_preceding_and_failing_state(self):
  r,f=self.compare({'names':['other']*4,'override':{b'm382480,10':b'00'*16},'regs_override':{('step',2):{'eip':0x12345678,'esp':P+12,'eax':1}}})
  self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('STEP_WRONG_PC',r['error'])
  self.assertEqual(r['events'][-2]['selected_registers']['eip'],READER)
  self.assertEqual(r['events'][-1]['selected_registers']['eip'],0x12345678)
  self.assertEqual(r['events'][-1]['kind'],'stop')
  self.assertEqual([e.get('rejection') for e in r['events'] if e['kind']=='reader'],['other_group']*3)
  self.assertEqual(f.commands[-1],b'g');self.assertEqual(r['last_control_observation']['control'],'s')
 def test_wrong_states_recorded_before_rejection(self):
  for key,value in [('eip',READER),('esp',P),('eax',8),('ebx',0),('ebp',0),('esi',0),('edi',0)]:
   with self.subTest(register=key):
    r,f=self.compare({'regs_override':{('step',0):{key:value}}})
    self.assertEqual(set(r['events'][-1]['selected_registers']),REGS)
    self.assertEqual(r['events'][-1]['selected_registers'][key],value)
    self.assertEqual(r['events'][-1]['kind'],'stop');self.assertEqual(r['status'],'UNRESOLVED')
 def test_rejected_control_reply_never_mislabels_prior_event(self):
  for raw in (b'T02thread:1;',b'T05thread:2;',b'W00',b'OK',b'\xff\x80'):
   r,f=self.compare({'override':{b's':raw}})
   last=r['last_control_observation'];self.assertEqual(last['raw_reply_hex'],raw.hex())
   self.assertTrue(last['reply_received']);self.assertFalse(last['stop_validated'])
   self.assertEqual(r['events'][-1]['kind'],'reader')
   self.assertEqual(r['events'][-1]['selected_registers']['eip'],READER)
   self.assertEqual(f.commands[-1],b's')
 def test_malformed_g_never_reuses_previous_registers(self):
  for raw in [b'00'*343,b'00'*345,b'00'*343+b'zz',b'E14']:
   r,f=self.compare({'override':{(b'g',3):raw}})
   self.assertNotIn('selected_registers',r['events'][-1])
   self.assertEqual(r['events'][-1]['kind'],'stop')
   self.assertTrue(r['last_control_observation']['stop_validated'])
   self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands[-1],b'g')
 def test_last_control_resets_on_uncertainty(self):
  for mode in ['send','nack','noack','timeout','checksum']:
   r,f=self.compare({'fault':(b's',mode)})
   self.assertEqual(r['last_control_observation'],{'control':'s','reply_received':False,'stop_validated':False})
   self.assertEqual(f.commands[-1],b's')
 def test_control_reply_exact_storage_boundary(self):
  r,f=self.compare({'override':{b's':b'A'*4096}})
  self.assertEqual(len(r['last_control_observation']['raw_reply_hex']),8192)
  self.assertFalse(r['last_control_observation']['stop_validated']);self.assertEqual(r['status'],'UNRESOLVED')
  r,f=self.compare({'override':{b's':b'A'*4097}})
  self.assertFalse(r['last_control_observation']['reply_received']);self.assertNotIn('raw_reply_hex',r['last_control_observation'])
 def test_ack_failure_disclosure_matches_actual_record(self):
  class AckFailure(Fake):
   def send(self,data,timeout):
    if data==b'+' and self.commands[-1:]==[b's']:raise TimeoutError('synthetic response-ACK failure')
    return super().send(data,timeout)
  r,f=self.compare(cls=AckFailure)
  self.assertEqual(r['last_control_observation'],{'control':'s','reply_received':False,'stop_validated':False})
  self.assertEqual(f.commands[-1],b's');self.assertEqual(r['status'],'UNRESOLVED')
 def test_only_seven_registers_not_full_packet_retained(self):
  sentinel='deadbeef'*65
  class Sentinel(Fake):
   def send(self,data,timeout):
    n=super().send(data,timeout)
    if data!=b'+' and self.commands[-1:]==[b'g']:
     # Keep all selected positions untouched; inject unrelated trailing registers.
     raw=bytearray(344)
     from test_probe import OFFSETS
     for k,o in OFFSETS.items():raw[o:o+4]=self.regs[k].to_bytes(4,'little')
     raw[84:344]=bytes.fromhex(sentinel)
     self.buffer=b'+'+candidate.frame(raw.hex().encode())
    return n
  r,f=self.compare(cls=Sentinel)
  self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED')
  for e in r['events']:self.assertEqual(set(e['selected_registers']),REGS)
  self.assertNotIn(sentinel,json.dumps(r))

if __name__=='__main__':unittest.main(verbosity=2)
