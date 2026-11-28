"""Full real broker/protocol chain, invented bytes only; no native API or sockets."""
import unittest
from test_entry_probe import FakeChannel
from test_probe import Fake
from test_owned_integration import setup
from entry_probe import EntryProbe
from probe import Probe
from owner_controller import cleanup_owned
from discovery_adapter import DiscoveryError

class ChainWire:
    def __init__(self,entry=None,en=None):
        self.entry=entry or FakeChannel();self.en=en or Fake();self.stage='entry';self.closed=0
    def send(self,data,timeout):
        target=self.entry if self.stage=='entry' else self.en
        n=target.send(data,timeout)
        if (self.stage=='entry' and data==b'+' and not self.entry.buffer
                and self.entry.commands[-1:]==[b'm1d8cb0,18']
                and self.entry.count.get(b'm1d8cb0,18')==2):self.stage='en'
        return n
    def recv(self,cap,timeout):return (self.entry if self.stage=='entry' else self.en).recv(cap,timeout)
    def close(self,timeout):self.closed+=1

def chain(wire,now=None):
    now=[0.] if now is None else now
    p,api,b,t,d=setup(wire);ch=b.open_owned(b.claim(t,d),2)
    entry=EntryProbe(ch,clock=lambda:now[0],launch_deadline=90.,continue_owned=True)
    er=entry.run();en=None;result=None
    if entry.continuation_ready:
        en=Probe(ch,entry.retained_annex,90.,clock=lambda:now[0]);ch.arm_en(entry,er,en);result=en.run()
    ch.close(2)
    record={};cleanup_owned(p,api,(42,123456,t.instance.paths.executable),record,lambda:None,
        launch_deadline=90,clock=lambda:now[0],retained_created=True)
    return er,result,entry,en,ch,api,wire,record

class ChainTests(unittest.TestCase):
    def test_full_same_channel_and_buffered_native_reads(self):
        for partial in (False,True):
            wire=ChainWire(FakeChannel(fragmented=partial),Fake(fragment=partial))
            er,r,e,en,ch,api,w,record=chain(wire)
            self.assertEqual(er['status'],'SYNTHETIC_ENTRY_SEQUENCE_PASS',er)
            self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
            self.assertEqual(api.sockets,1);self.assertEqual(api.sock.connected,1)
            self.assertEqual(w.closed,1);self.assertEqual(ch._en_inbound,b'')
            self.assertLessEqual(ch._en_received,262144)
            self.assertEqual(e.launch_deadline,en.launch_deadline)
            self.assertEqual(e.vcpu,en.vcpu);self.assertFalse(e.continuation_ready)
            self.assertEqual(record['cleanup'],'owned_process_exit_observed')
    def test_entry_failure_never_arms_or_runs_en(self):
        er,r,e,en,ch,api,w,record=chain(ChainWire(FakeChannel(override={b'g':b'00'*344})))
        self.assertEqual(er['status'],'UNRESOLVED');self.assertIsNone(r)
        self.assertIsNone(ch._en_probe);self.assertEqual(w.en.commands,[])
        self.assertEqual(w.closed,1);self.assertEqual(record['cleanup'],'owned_process_exit_observed')
    def test_en_uncertainty_no_retry_and_cleanup(self):
        for command in (b'Z1,1f5592,1',b'c',b's',b'Z1,1947e9,1',b'z1,1947e9,1'):
            er,r,e,en,ch,api,w,record=chain(ChainWire(en=Fake(fault=(command,'send'))))
            self.assertEqual(r['status'],'UNRESOLVED',r)
            self.assertEqual(w.en.commands.count(command),1)
            self.assertEqual(w.closed,1);self.assertEqual(record['cleanup'],'owned_process_exit_observed')
    def test_trailing_en_packet_rejected_before_ack_or_next_command(self):
        class Trailing(Fake):
            def send(self,data,timeout):
                n=super().send(data,timeout)
                if data!=b'+' and self.commands[-1:]==[b'qqemu.PhyMemMode']:
                    self.buffer+=b'$T05thread:1;#00'
                return n
        er,r,e,en,ch,api,w,record=chain(ChainWire(en=Trailing()))
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(len(w.en.commands),1)
        self.assertIn('Trailing EN',r['error'])
    def test_post_entry_deadline_exhaustion(self):
        now=[0.]
        class Expire(Fake):
            def send(self,data,timeout):
                n=super().send(data,timeout);now[0]=80.;return n
        er,r,e,en,ch,api,w,record=chain(ChainWire(en=Expire()),now)
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(w.en.commands,[b'qqemu.PhyMemMode'])
    def test_original_handle_cleanup_after_identity_api_failure(self):
        p,api,b,t,d=setup();record={}
        cleanup_owned(p,None,None,record,lambda:(_ for _ in ()).throw(OSError('log')),
            launch_deadline=90,clock=lambda:1,retained_created=True)
        self.assertEqual(record['cleanup'],'owned_process_exit_observed')
        self.assertEqual((p.terminated,p.waited,p.closed),(1,1,1))

if __name__=='__main__':unittest.main(verbosity=2)
