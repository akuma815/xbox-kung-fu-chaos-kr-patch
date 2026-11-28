import unittest
from dataclasses import replace
from discovery_adapter import DedicatedPaths,OwnedInstance,ScopeEvidence,DISCOVERY_SCOPE,EXE_SHA256,_validate_scope,DiscoveryError
from windows_owned_transport import WindowsOwnedBroker,PreparationProof,TcpRow
from entry_probe import EntryProbe
from test_entry_probe import FakeChannel,F
from owner_controller import cleanup_owned,dry_run,run_once
NOW=1800000000000000000
class Process:
    pid=42
    def __init__(self):self.terminated=0;self.waited=0;self.returncode=None;self._handle=self;self.closed=0
    def poll(self):return self.returncode
    def terminate(self):self.terminated+=1
    def wait(self,timeout):self.waited+=1;self.returncode=-1
    def Close(self):self.closed+=1
class Socket:
    def __init__(self,wire,api):self.wire,self.api=wire,api;self.connected=0
    def settimeout(self,t):self.timeout=t
    def connect(self,endpoint):self.connected+=1;self.api.rows.append(TcpRow(5,'127.0.0.1',12345,'127.0.0.1',54321,42))
    def getpeername(self):return ('127.0.0.1',12345)
    def getsockname(self):return ('127.0.0.1',54321)
    def send(self,data):return self.wire.send(data,self.timeout)
    def recv(self,cap):return self.wire.recv(cap,self.timeout)
    def close(self):self.wire.close(2)
class API:
    def __init__(self,instance,wire):
        self.instance=instance;self.rows=[TcpRow(2,'127.0.0.1',12345,'0.0.0.0',0,42)]
        self.sock=Socket(wire,self);self.sockets=0;self.created=123456
    def is_retained_popen(self,p):return type(p) is Process
    def process_identity(self,p):return p.pid,self.created,self.instance.paths.executable
    def executable_sha256(self,path):return EXE_SHA256
    def tcp_rows(self):return list(self.rows)
    def new_socket(self):self.sockets+=1;return self.sock

def setup(wire=None):
    root=r'C:\dedicated\new_entry'
    paths=DedicatedPaths(root,*[root+'\\'+n for n in ('xemu.exe','cfg','hdd','eeprom','iso','bios','bootrom','log')])
    instance=OwnedInstance('a'*32,42,123456,EXE_SHA256,'127.0.0.1',12345,paths)
    ticket=ScopeEvidence('fixture-message','b'*64,NOW-1,NOW+119000000000,instance,DISCOVERY_SCOPE)
    digest=_validate_scope(ticket,NOW);p=Process()
    p.args=[paths.executable,'-config_path',paths.config,'-gdb','tcp:127.0.0.1:12345','-accel','tcg','-S']
    api=API(instance,wire or FakeChannel())
    proof=PreparationProof(instance,digest,'fixture-approval','fixture-launch','fixture-storage',NOW,'fixture',True,False,True)
    broker=WindowsOwnedBroker(p,lambda *_:proof,fixture_api=api,fixture_clock=lambda:NOW)
    return p,api,broker,ticket,digest

class OwnedIntegration(unittest.TestCase):
    def test_same_owned_channel_complete_sequence_and_cleanup(self):
        for fragmented in (False,True):
            p,api,b,t,d=setup(FakeChannel(fragmented=fragmented))
            att=b.claim(t,d);self.assertEqual(att.provenance,'fixture')
            ch=b.open_owned(att,2);r=EntryProbe(ch).run()
            self.assertEqual(r['status'],'SYNTHETIC_ENTRY_SEQUENCE_PASS',r)
            self.assertEqual(api.sock.connected,1);self.assertEqual(api.sockets,1)
            self.assertEqual(ch._entry_cursor,14)
            record={};cleanup_owned(p,api,(42,123456,t.instance.paths.executable),record,lambda:None)
            self.assertEqual(record['cleanup'],'owned_process_exit_observed')
            self.assertEqual((p.terminated,p.waited,p.closed),(1,1,1))
            with self.assertRaises(DiscoveryError):b.open_owned(att,2)
    def test_reject_old_or_other_accelerator_argv_before_connect(self):
        for tail in ([],['-accel','tcg'],['-accel','kvm','-S'],['-accel','tcg','-S','-S'],['-S','-accel','tcg']):
            p,api,b,t,d=setup();p.args=p.args[:5]+tail
            with self.assertRaises(DiscoveryError):b.claim(t,d)
            self.assertEqual(api.sockets,0)
    def test_controller_and_broker_argv_tail_match(self):
        import ast
        from pathlib import Path
        folder=Path(__file__).resolve().parent
        for name,target in [('owner_controller.py','argv'),('windows_owned_transport.py','expected')]:
            tree=ast.parse((folder/name).read_text())
            lists=[n.value for n in ast.walk(tree) if isinstance(n,ast.Assign)
                and any(isinstance(t,ast.Name) and t.id==target for t in n.targets)
                and isinstance(n.value,ast.List)]
            self.assertEqual(len(lists),1)
            self.assertEqual([n.value for n in lists[0].elts[-3:]],['-accel','tcg','-S'])
            self.assertEqual(len(lists[0].elts),8)

    def test_wrong_owner_and_old_scope(self):
        p,api,b,t,d=setup();api.rows[0]=replace(api.rows[0],pid=99)
        with self.assertRaises(DiscoveryError):b.claim(t,d)
        self.assertEqual(api.sockets,0)
        with self.assertRaises(DiscoveryError):_validate_scope(replace(t,actions=('qSupported_and_two_qXfer_documents',)),NOW)
    def test_partial_control_uncertainty_closes_without_resend(self):
        for command in (b'Z1,1d8cb0,1',b'c',b'z1,1d8cb0,1'):
            wire=FakeChannel(fault=(command,'send'));p,api,b,t,d=setup(wire)
            r=EntryProbe(b.open_owned(b.claim(t,d),2)).run()
            self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(wire.commands.count(command),1)
            self.assertEqual(wire.closed,1)
    def test_no_entry_or_ack_before_discovery(self):
        for cmd in (F.frame(b'Z1,1d8cb0,1'),b'+',F.frame(b'c'),F.frame(b'g')):
            p,api,b,t,d=setup();ch=b.open_owned(b.claim(t,d),2)
            with self.assertRaises(DiscoveryError):ch.send(cmd,2)
            self.assertEqual(api.sock.wire.commands,[]);ch.close(2)
    def test_cleanup_wrong_identity_never_terminates(self):
        p,api,b,t,d=setup();record={};api.created+=1
        cleanup_owned(p,api,(42,123456,t.instance.paths.executable),record,lambda:None)
        self.assertEqual(record['cleanup'],'uncertain');self.assertEqual(p.terminated,0)
    def test_controller_without_authority_never_launches(self):
        # Final preparation is technically ready; external current permission is
        # still mandatory. Invented empty evidence must fail before marker/launch.
        from unittest.mock import patch
        import owner_controller
        self.assertFalse(dry_run()['runtime_authorized'])
        with patch.object(owner_controller,'validate_files_before_launch',return_value=True), patch('subprocess.Popen',side_effect=AssertionError('must never launch')) as create:
            with self.assertRaisesRegex(RuntimeError,'Current scoped authorization'):
                run_once(lambda *_: {})
            create.assert_not_called()
    def test_late_mutation_responses_fail_even_with_incorrect_fake(self):
        for command in (b'Z1,1d8cb0,1',b'z1,1d8cb0,1'):
            now=[0.0]
            class Late(FakeChannel):
                def recv(self,cap,timeout):
                    data=super().recv(cap,timeout)
                    if self.commands[-1]==command:now[0]+=3
                    return data
            c=Late();r=EntryProbe(c,clock=lambda:now[0]).run()
            self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('exceeded',r['error'])
            self.assertEqual(c.commands[-1],command)

if __name__=='__main__':unittest.main(verbosity=2)
