"""All byte I/O below is invented in-memory; no sockets/Win32/processes."""
import json, unittest
from pathlib import Path
from entry_probe import EntryProbe, dependencies
A,F,V=dependencies()
M=V.load_manifest()
ANNEX=(Path(__file__).resolve().parent.parent/'isolated_xemu_launch_003/i386-32bit.xml').read_bytes()
READS={f"m{int(r['address'],16):x},{r['size']:x}".encode():r['expected_hex'].encode() for r in M['identity_stage']['reads']}
class FakeChannel:
    def __init__(self, override=None, fault=None, fragmented=False):
        self.override=override or {}; self.fault=fault; self.fragmented=fragmented
        self.buffer=b'';self.pending=b'';self.commands=[];self.closed=0;self.count={}
    def send(self,data,timeout):
        assert 0<timeout<=2
        if data==b'+': return 1
        # Emulate partial writes without re-sending any completed prefix.
        n=min(3,len(data)) if self.fragmented else len(data)
        self.pending+=data[:n]
        if b'#' not in self.pending or len(self.pending.split(b'#')[-1])<2: return n
        frame=self.pending;self.pending=b''
        command=frame[1:-3];self.commands.append(command)
        self.count[command]=self.count.get(command,0)+1
        if self.fault==(command,'send'): raise TimeoutError('uncertain send')
        if command==b'qSupported:qXfer:features:read+': answer=b'PacketSize=1000;qXfer:features:read+'
        elif command.startswith(b'qXfer:'):
            _,_,_,name,span=command.split(b':')
            start,size=[int(x,16) for x in span.split(b',')]
            doc=A.TARGET_XML if name==b'target.xml' else ANNEX
            answer=(b'l' if start+size>=len(doc) else b'm')+doc[start:start+size]
        elif command==b'vCont?': answer=b'vCont;c;C;s;S'
        elif command==b'qqemu.PhyMemMode': answer=b'0'
        elif command in (b'Z1,1d8cb0,1',b'z1,1d8cb0,1'): answer=b'OK'
        elif command==b'c': answer=b'T05thread:1;'
        elif command==b'g':
            registers=bytearray(344);registers[32:36]=(0x1d8cb0).to_bytes(4,'little')
            answer=registers.hex().encode()
        elif command in READS: answer=READS[command]
        else: raise AssertionError('Unexpected command '+repr(command))
        replacement=self.override.get((command,self.count[command]),self.override.get(command,answer))
        if replacement is None: self.buffer=b'+';return n
        if self.fault==(command,'nack'): self.buffer=b'-';return n
        if self.fault==(command,'noack'): self.buffer=F.frame(replacement);return n
        self.buffer=b'+'+F.frame(replacement)
        if self.fault==(command,'trailing'):self.buffer+=F.frame(b'T05thread:1;')
        if self.fault==(command,'checksum'):self.buffer=self.buffer[:-2]+b'ff'
        return n
    def recv(self,cap,timeout):
        assert 0<timeout<=60
        if not self.buffer: raise TimeoutError('finite fake timeout')
        n=min(cap,1 if self.fragmented else len(self.buffer))
        value=self.buffer[:n];self.buffer=self.buffer[n:];return value
    def close(self,timeout):
        self.closed+=1
        if self.fault==('close','uncertain'):raise OSError('close uncertain')

class EntryTests(unittest.TestCase):
    def attempt(self,**kw):
        channel=FakeChannel(**kw);probe=EntryProbe(channel);result=probe.run()
        self.assertEqual(channel.closed,1)
        self.assertLessEqual(channel.commands.count(b'Z1,1d8cb0,1'),1)
        self.assertLessEqual(channel.commands.count(b'z1,1d8cb0,1'),1)
        self.assertLessEqual(channel.commands.count(b'c'),1)
        self.assertFalse(any(c in (b'?',b'D',b's') or c.startswith((b'Z0',b'P',b'M')) for c in channel.commands))
        with self.assertRaises(ValueError):probe.run()
        self.assertEqual(channel.closed,1)
        return result,channel,probe
    def test_exact_success_and_partial_wire(self):
        for fragmented in (False,True):
            with self.subTest(fragmented=fragmented):
                r,c,p=self.attempt(fragmented=fragmented)
                self.assertEqual(r['status'],'SYNTHETIC_ENTRY_SEQUENCE_PASS',r)
                self.assertEqual(r['ledger'],'cleared_acknowledged')
                self.assertEqual(r['identity']['bytes_compared'],96)
                self.assertEqual(r['eip'],0x1d8cb0)
                expected=[b'vCont?',b'qqemu.PhyMemMode',b'Z1,1d8cb0,1',b'c',b'g']+list(READS)+[b'z1,1d8cb0,1',b'm1d8cb0,18']
                self.assertEqual(c.commands[-len(expected):],expected)
                self.assertEqual(len(p.capture['reads']),7)
    def test_wrong_eip_and_register_shape(self):
        for value in (b'00'*344,b'00'*343,b'xx'*344,b'E14'):
            with self.subTest(value=value[:8]):
                r,c,_=self.attempt(override={b'g':value})
                self.assertEqual(r['status'],'UNRESOLVED')
                self.assertFalse(any(x.startswith(b'm') for x in c.commands))
    def test_every_identity_read_missing_wrong_or_error(self):
        for cmd in READS:
            for value in (None,b'E14',b'00'*(len(READS[cmd])//2)):
                with self.subTest(command=cmd,value=value):
                    r,c,_=self.attempt(override={cmd:value})
                    self.assertEqual(r['status'],'UNRESOLVED')
                    self.assertNotIn(b'z1,1d8cb0,1',c.commands)
                    self.assertEqual(c.commands[-1],cmd)
    def test_mutation_failures_and_uncertainty(self):
        for cmd,ledger in ((b'Z1,1d8cb0,1','insertion_uncertain'),(b'z1,1d8cb0,1','removal_uncertain')):
            for value in (b'',b'E22',None):
                with self.subTest(cmd=cmd,value=value):
                    r,c,_=self.attempt(override={cmd:value})
                    self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['ledger'],ledger)
                    self.assertEqual(c.commands[-1],cmd)
            for kind in ('send','nack','noack','checksum','trailing'):
                with self.subTest(cmd=cmd,kind=kind):
                    r,c,_=self.attempt(fault=(cmd,kind))
                    self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['ledger'],ledger)
                    self.assertEqual(c.commands[-1],cmd)
    def test_continue_stop_errors(self):
        for value in (None,b'OK',b'T02thread:1;',b'T05thread:1;watch:1;',b'T05thread:1;08:b08c1d00;',b'S05',b'W00'):
            with self.subTest(value=value):
                r,c,_=self.attempt(override={b'c':value})
                self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(c.commands[-1],b'c')
        for kind in ('send','nack','noack','checksum','trailing'):
            with self.subTest(kind=kind):
                r,c,_=self.attempt(fault=(b'c',kind))
                self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(c.commands[-1],b'c')
    def test_post_removal_change_and_close_failure(self):
        r,c,_=self.attempt(override={(b'm1d8cb0,18',2):b'00'*24})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['ledger'],'cleared_acknowledged')
        r,_,_=self.attempt(fault=('close','uncertain'));self.assertEqual(r['status'],'UNRESOLVED')
    def test_capability_address_mode_discovery_fail(self):
        for cmd,val in ((b'vCont?',b''),(b'qqemu.PhyMemMode',b'1'),(b'qSupported:qXfer:features:read+',b'PacketSize=1000')):
            r,c,_=self.attempt(override={cmd:val})
            self.assertEqual(r['status'],'UNRESOLVED');self.assertNotIn(b'Z1,1d8cb0,1',c.commands)
    def test_duplicate_and_forbidden_phase_packets(self):
        _,c,p=self.attempt()
        before=list(c.commands)
        p.phase='insert'
        for command in (b'Z1,1d8cb0,1',b'Z0,1d8cb0,1',b'Z1,1d8cb1,1',b'c1d8cb0',b'?',b'D',b'm10118,4'):
            with self.assertRaises(ValueError):p._request('insert',command)
        self.assertEqual(c.commands,before)
    def test_deadline_and_reverse_clock(self):
        for times in ([0,100],[1,0]):
            index=[0]
            def clock():
                i=min(index[0],len(times)-1);index[0]+=1;return times[i]
            c=FakeChannel();r=EntryProbe(c,clock=clock).run()
            self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(c.closed,1)

if __name__=='__main__': unittest.main(verbosity=2)
