import unittest
from probe import Probe,READER
from test_probe import Fake,ANNEX,BASE,P
class Diagnostics(unittest.TestCase):
 def attempt(self,**kw):
  f=Fake(**kw);r=Probe(f,ANNEX,90.,clock=lambda:0.).run()
  self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.closed,1)
  return r,f
 def test_wrong_step_observed_not_passed(self):
  for values in ({'eip':READER},{'eip':READER+4},{'esp':P},{'eax':8},{'ebp':0}):
   r,f=self.attempt(regs_override={('step',0):values})
   e=r['events'][-1];self.assertEqual(e['kind'],'stop')
   self.assertEqual(set(e['selected_registers']),set(BASE))
   for k,v in values.items():self.assertEqual(e['selected_registers'][k],v)
   self.assertEqual(f.commands[-1],b'g');self.assertEqual(f.commands.count(b'Z1,1f5592,1'),1)
 def test_interrupted_and_wrong_cpu_no_register_request(self):
  for reply in (b'T02thread:1;',b'T05thread:2;',b'W00'):
   r,f=self.attempt(override={b's':reply})
   d=r['last_control_observation'];self.assertEqual(bytes.fromhex(d['raw_reply_hex']),reply)
   self.assertFalse(d['stop_validated']);self.assertEqual(f.commands[-1],b's')
 def test_uncertain_response_no_fabricated_reply(self):
  for mode in ('send','nack','noack','timeout','checksum'):
   r,f=self.attempt(fault=(b's',mode));d=r['last_control_observation']
   self.assertEqual(d['control'],'s');self.assertFalse(d['reply_received'])
   self.assertNotIn('raw_reply_hex',d);self.assertEqual(f.commands[-1],b's')
 def test_invalid_register_packet_no_stale_registers(self):
  r,f=self.attempt(override={(b'g',3):b'00'*343})
  self.assertNotIn('selected_registers',r['events'][-1]);self.assertEqual(f.commands[-1],b'g')
 def test_recorded_third_other_group_shape(self):
  r,f=self.attempt(names=['other']*4,override={b'm382480,10':b'00'*16},regs_override={('step',2):{'eip':0x12345678}})
  self.assertEqual([e.get('rejection') for e in r['events'] if e['kind']=='reader'],['other_group']*3)
  self.assertEqual(r['events'][-1]['selected_registers']['eip'],0x12345678)
  self.assertEqual(r['traps'][READER],'absent');self.assertNotIn(b'Z1,1947e9,1',f.commands)
if __name__=='__main__':unittest.main()
