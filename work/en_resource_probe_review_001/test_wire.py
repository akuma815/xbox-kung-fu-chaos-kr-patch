"""Independent wire/controller tests using producer's synthetic byte-channel only."""
import importlib.util
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'work/en_resource_probe_001'))
import probe as p
import test_probe as fixture

class WireReview(unittest.TestCase):
    def run_fake(self,**kw):
        f=fixture.Fake(**kw);result=p.Probe(f,fixture.ANNEX,90.,clock=lambda:0.).run()
        self.assertEqual(f.closed,1)
        return result,f
    def test_exact_hit_limit_success_and_overlimit_rejection(self):
        r,f=self.run_fake(names=['other']*63+['fe_font_simple'])
        self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
        r,f=self.run_fake(names=['other']*64+['fe_font_simple'])
        self.assertEqual(r['status'],'UNRESOLVED')
        self.assertEqual(f.commands.count(b'm100020,4'),64)
    def test_terminal_remove_uncertainty_not_retried(self):
        for command,count in [(b'z1,1f5592,1',2),(b'z1,1947e9,1',1)]:
            for mode in ['send','nack','noack','timeout','checksum']:
                with self.subTest(command=command,mode=mode):
                    r,f=self.run_fake(fault=((command,count),mode))
                    self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(command),count)
                    self.assertEqual(f.commands[-1],command)
                    self.assertTrue(any(v=='remove_uncertain' for v in r['traps'].values()))
    def test_rearm_uncertainty_not_retried(self):
        for mode in ['send','nack','noack','timeout','checksum']:
            r,f=self.run_fake(fault=((b'Z1,1f5592,1',2),mode))
            self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(b'Z1,1f5592,1'),2)
            self.assertEqual(r['traps'][p.READER],'insert_uncertain')
    def test_step_vcpu_change_terminal(self):
        r,f=self.run_fake(override={b's':b'T05thread:2;'})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands[-1],b's')
    def test_unowned_natural_stop(self):
        r,f=self.run_fake(regs_override={0:{'eip':p.READER+3}})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(b's'),0)
    def test_long_short_nonhex_register_packet(self):
        for reply in [b'00'*345,b'00'*343,b'00'*343+b'zz']:
            r,f=self.run_fake(override={b'g':reply})
            self.assertEqual(r['status'],'UNRESOLVED');self.assertFalse(f.traps)
    def test_reader_instruction_changed_before_step(self):
        r,f=self.run_fake(override={(b'm1f5592,3',2):b'909090'})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(b's'),0)
    def test_no_font_no_false_success(self):
        r,f=self.run_fake(names=['other'])
        self.assertEqual(r['status'],'UNRESOLVED');self.assertNotIn('selected',r)
    def test_wrong_name_termination_no_false_success(self):
        r,f=self.run_fake(override={b'm200010,f':b'fe_font_simpleX'.hex().encode()})
        self.assertEqual(r['status'],'UNRESOLVED')
    def test_failed_postselection_native_stops_before_output(self):
        r,f=self.run_fake(names=['fe_font_simple','other'],regs_override={1:{'eax':0}})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(b'm100020,4'),1)
    def test_clock_expiry_after_continue_not_retried(self):
        class Clock:
            value=0.
            def __call__(self):return self.value
        c=Clock()
        class Timed(fixture.Fake):
            def send(self,data,timeout):
                n=super().send(data,timeout)
                if self.commands and self.commands[-1]==b'c':c.value=66.
                return n
        f=Timed();r=p.Probe(f,fixture.ANNEX,90.,clock=c).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands.count(b'c'),1)
        self.assertEqual(f.commands[-1],b'c');self.assertEqual(f.closed,1)
    def test_memory_budget_checks_before_request(self):
        f=fixture.Fake();obj=p.Probe(f,fixture.ANNEX,90.,clock=lambda:0.)
        obj.deadline=65.;obj.memory_bytes=p.MAX_MEMORY-2
        with self.assertRaises(p.Stop):obj.mem(p.READER,0,3,'initial_code')
        self.assertEqual(f.commands,[])
    def test_inbound_limit_before_read(self):
        class Counting(fixture.Fake):
            reads=0
            def recv(self,cap,timeout):
                self.reads+=1
                return b'+'
        f=Counting();obj=p.Probe(f,fixture.ANNEX,90.,clock=lambda:0.)
        obj.deadline=65.;obj.wire_bytes=262144
        with self.assertRaises(p.Stop):obj.byte()
        self.assertEqual(f.reads,0)
    def test_per_event_memory_limit_before_request(self):
        f=fixture.Fake();obj=p.Probe(f,fixture.ANNEX,90.,clock=lambda:0.)
        obj.deadline=65.;obj.reads=[{'event':0,'size':510}]
        with self.assertRaises(p.Stop):obj.mem(p.READER,0,3,'initial_code')
        self.assertEqual(f.commands,[])
    def test_metadata_pin_includes_register_widths(self):
        changed=fixture.ANNEX.replace(b'bitsize="32"',b'bitsize="64"',1)
        self.assertNotEqual(changed,fixture.ANNEX)
        f=fixture.Fake();r=p.Probe(f,changed,90.,clock=lambda:0.).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands,[])
    def test_bad_launch_deadline_and_clock(self):
        for d in [float('nan'),float('inf'),True,-1]:
            f=fixture.Fake();r=p.Probe(f,fixture.ANNEX,d,clock=lambda:0.).run()
            self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands,[])

if __name__=='__main__':unittest.main(verbosity=2)


