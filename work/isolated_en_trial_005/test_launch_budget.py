"""Narrow cooperative launch-budget regression tests; no OS/process/socket API."""
import unittest
from pathlib import Path
from entry_probe import EntryProbe
from test_entry_probe import FakeChannel
from test_owned_integration import setup
from owner_controller import cleanup_owned,wait_for_owned_listener

class BudgetTests(unittest.TestCase):
    def test_probe_absolute_cutoff_and_local65_cap(self):
        for start,absolute,expected in ((0,90,65),(20,90,80),(70,90,80)):
            now=[float(start)];c=FakeChannel();p=EntryProbe(c,clock=lambda:now[0],launch_deadline=absolute)
            r=p.run();self.assertEqual(r['status'],'SYNTHETIC_ENTRY_SEQUENCE_PASS',r)
            self.assertEqual(p.deadline,expected);self.assertEqual(c.closed,1)
        c=FakeChannel();p=EntryProbe(c,clock=lambda:80,launch_deadline=90);r=p.run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(c.commands,[]);self.assertEqual(c.closed,1)
    def test_deferred_stop_receives_only_launch_time_left(self):
        for start,elapsed,passed in ((20,59,True),(20,61,False),(75,4,True),(75,6,False)):
            now=[float(start)];timeouts=[]
            class Delayed(FakeChannel):
                delayed=False
                def send(self,data,timeout):
                    value=super().send(data,timeout)
                    if self.commands[-1:]==[b'c'] and self.buffer.startswith(b'+$'):
                        self.later=self.buffer[1:];self.buffer=b'+'
                    return value
                def recv(self,cap,timeout):
                    if self.commands[-1:]==[b'c'] and not self.buffer and not self.delayed:
                        self.delayed=True;timeouts.append(timeout);now[0]+=elapsed;self.buffer=self.later
                    return super().recv(cap,timeout)
            c=Delayed();p=EntryProbe(c,clock=lambda:now[0],launch_deadline=90);r=p.run()
            self.assertEqual(r['status']=='SYNTHETIC_ENTRY_SEQUENCE_PASS',passed,r)
            self.assertEqual(timeouts,[min(60.0,80.0-start)]);self.assertEqual(c.closed,1)
            if not passed:self.assertEqual(c.commands[-1],b'c')
    def test_partial_mutation_crosses_absolute_cutoff_no_resend(self):
        now=[79.5];sends=[]
        class Partial(FakeChannel):
            def send(self,data,timeout):
                if data.startswith(b'$Z1') or self.pending.startswith(b'$Z1'):
                    sends.append((data,timeout));now[0]+=0.3
                return super().send(data,timeout)
        c=Partial(fragmented=True);r=EntryProbe(c,clock=lambda:now[0],launch_deadline=90).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['ledger'],'insertion_uncertain')
        self.assertEqual(len(sends),2);self.assertLessEqual(sends[1][1],0.21)
        self.assertNotIn(b'c',c.commands);self.assertEqual(c.closed,1)
    def test_expired_before_remove_does_not_send_mutation(self):
        now=[79.9]
        class Expire(FakeChannel):
            def recv(self,cap,timeout):
                data=super().recv(cap,timeout)
                if self.commands[-1:]==[b'm1f28d5,6']:now[0]=80.0
                return data
        c=Expire();r=EntryProbe(c,clock=lambda:now[0],launch_deadline=90).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertNotIn(b'z1,1d8cb0,1',c.commands)
        self.assertEqual(c.closed,1)
    def test_close_overrun_and_broken_clock_still_close(self):
        now=[79.0]
        class LateClose(FakeChannel):
            def close(self,timeout):super().close(timeout);now[0]=83.0
        c=LateClose();r=EntryProbe(c,clock=lambda:now[0],launch_deadline=90).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['transport_close'],'uncertain');self.assertEqual(c.closed,1)
        c=FakeChannel()
        def broken():raise ValueError('broken clock')
        r=EntryProbe(c,clock=broken,launch_deadline=90).run();self.assertEqual(c.closed,1)
    def test_cleanup_clips_wait_and_terminates_even_if_expired(self):
        for now,expected_wait in ((84,5),(88,2),(91,None),(float('nan'),None),(-1,None)):
            p,api,b,t,d=setup();waits=[]
            def wait(timeout):waits.append(timeout);p.returncode=-1
            p.wait=wait;record={}
            cleanup_owned(p,api,(42,123456,t.instance.paths.executable),record,lambda:None,launch_deadline=90,clock=lambda:now)
            self.assertEqual(p.terminated,1)
            self.assertEqual(waits,[] if expected_wait is None else [expected_wait])
            if expected_wait is None:self.assertEqual(record['cleanup'],'uncertain')
    def test_startup_uses_prelaunch_absolute_cutoff(self):
        p,api,b,t,d=setup();record={};calls=[]
        with self.assertRaisesRegex(RuntimeError,'deadline'):
            wait_for_owned_listener(api,p,(42,123456,t.instance.paths.executable),12345,record,lambda:None,
                clock=lambda:16,sleep=lambda _:None,observe=lambda *a:calls.append(a),absolute_deadline=15)
        self.assertEqual(calls,[])
    def test_controller_propagates_pre_popen_budget(self):
        source=(Path(__file__).resolve().parent/'owner_controller.py').read_text()
        self.assertLess(source.index('launch_started=time.monotonic()'),source.index('p=subprocess.Popen('))
        self.assertIn("'UNRESOLVED_LAUNCH_CLOCK'",source)
        self.assertIn('final_clock<last_clock',source)
        for expression in ('launch_deadline=launch_started+90.0','absolute_deadline=launch_started+15.0',
                'EntryProbe(channel,launch_deadline=launch_deadline,continue_owned=True)',
                'cleanup_owned(p,api,identity,record,save,launch_deadline=launch_deadline,not_before=last_clock,retained_created=True)',
                'channel=broker.open_owned(attestation,min(2.0,live_budget()))'):
            self.assertIn(expression,source)

if __name__=='__main__':unittest.main(verbosity=2)
