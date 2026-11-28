"""File-only independent tests: genuine controller/broker with synthetic channels."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[2]/'work/isolated_en_trial_002'
sys.path.insert(0,str(ROOT))
from test_en_chain import ChainWire,chain
from test_entry_probe import FakeChannel
from test_probe import Fake
from test_owned_integration import setup
from entry_probe import EntryProbe
from probe import Probe
from discovery_adapter import DiscoveryError

class IndependentChain(unittest.TestCase):
 def test_entry_removal_uncertainty_never_en(self):
  for mode in ['send','nack','noack','timeout','checksum']:
   er,r,e,en,ch,api,w,c=chain(ChainWire(FakeChannel(override={b'z1,1d8cb0,1':None}) if mode=='timeout' else FakeChannel(fault=(b'z1,1d8cb0,1',mode))))
   self.assertEqual(er['status'],'UNRESOLVED');self.assertIsNone(r);self.assertEqual(w.en.commands,[])
   self.assertEqual(w.closed,1);self.assertEqual(c['cleanup'],'owned_process_exit_observed')
 def test_entry_reread_mismatch_never_en(self):
  class Changed(FakeChannel):
   def send(self,data,timeout):
    if data.startswith(b'$m1d8cb0,18') and self.count.get(b'm1d8cb0,18')==1:
     self.override[b'm1d8cb0,18']=b'00'*24
    return super().send(data,timeout)
  er,r,e,en,ch,api,w,c=chain(ChainWire(Changed()))
  self.assertEqual(er['status'],'UNRESOLVED');self.assertIsNone(r);self.assertFalse(e.continuation_ready)
  self.assertEqual(w.en.commands,[]);self.assertEqual(c['cleanup'],'owned_process_exit_observed')
 def test_single_connection_sixty_four_readers(self):
  er,r,e,en,ch,api,w,c=chain(ChainWire(en=Fake(names=['other']*63+['fe_font_simple'])))
  self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
  self.assertEqual((api.sockets,api.sock.connected,w.closed),(1,1,1))
  self.assertEqual(e.commands.count('m1d8cb0,18'),2)
  self.assertEqual(len(e.capture['reads']),7)
  self.assertEqual(ch._en_received,r['wire_bytes'])
 def test_en_vcpu_bound_to_entry(self):
  er,r,e,en,ch,api,w,c=chain(ChainWire(en=Fake(override={b'c':b'T05thread:2;'})))
  self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('VCPU_CHANGED',r['error'])
  self.assertEqual(w.en.commands.count(b'c'),1)
 def test_en_late_receive_stops_without_retries(self):
  now=[0.]
  class Late(Fake):
   def recv(self,cap,timeout):
    data=super().recv(cap,timeout)
    if self.commands[-1:]==[b'c']:now[0]=80.
    return data
  er,r,e,en,ch,api,w,c=chain(ChainWire(en=Late()),now)
  self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(w.en.commands.count(b'c'),1)
  self.assertEqual(w.en.commands[-1],b'c');self.assertEqual(c['cleanup'],'owned_process_exit_observed')
 def test_transfer_rejects_mismatched_deadline_annex_or_channel(self):
  for mutation in ['deadline','annex','channel']:
   wire=ChainWire();proc,api,b,t,d=setup(wire);ch=b.open_owned(b.claim(t,d),2)
   e=EntryProbe(ch,clock=lambda:0.,launch_deadline=90.,continue_owned=True);er=e.run()
   en=Probe(ch,e.retained_annex,90.,clock=lambda:0.)
   if mutation=='deadline':en.launch_deadline=91.
   elif mutation=='annex':en.annex=b'changed'
   else:en.channel=object()
   with self.assertRaises(DiscoveryError):ch.arm_en(e,er,en)
   self.assertEqual(wire.en.commands,[]);ch.close(2)
 def test_diagnostic_wrong_pc_survives_real_chain(self):
  er,r,e,en,ch,api,w,c=chain(ChainWire(en=Fake(names=['other']*4,override={b'm382480,10':b'00'*16},regs_override={('step',2):{'eip':0x12345678}})))
  self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('STEP_WRONG_PC',r['error'])
  self.assertEqual(r['events'][-1]['selected_registers']['eip'],0x12345678)
  self.assertEqual(w.en.commands[-1],b'g');self.assertEqual(c['cleanup'],'owned_process_exit_observed')
 def test_diagnostic_rejected_stop_retained_without_extra_g(self):
  er,r,e,en,ch,api,w,c=chain(ChainWire(en=Fake(override={b's':b'T02thread:1;'})))
  self.assertEqual(r['status'],'UNRESOLVED');self.assertFalse(r['last_control_observation']['stop_validated'])
  self.assertEqual(bytes.fromhex(r['last_control_observation']['raw_reply_hex']),b'T02thread:1;')
  self.assertEqual(w.en.commands[-1],b's');self.assertEqual(c['cleanup'],'owned_process_exit_observed')
 def test_ordinary_and_duplicate_textures_distinguished(self):
  for names,success in [(['other','fe_font_simple','later'],True),(['fe_font_simple','fe_font_simple'],False)]:
   er,r,e,en,ch,api,w,c=chain(ChainWire(en=Fake(names=names)))
   self.assertEqual(r['status']=='EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',success)
   self.assertEqual(c['cleanup'],'owned_process_exit_observed')

if __name__=='__main__':unittest.main(verbosity=2)

