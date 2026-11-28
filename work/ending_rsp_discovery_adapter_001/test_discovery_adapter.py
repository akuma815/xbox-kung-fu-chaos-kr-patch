"""Independent OFFLINE tests. Fake channels only; never instantiate runtime backend."""
from dataclasses import replace
from pathlib import Path
import unittest
import discovery_adapter as a

NOW = 1_800_000_000_000_000_000
ROOT = r'C:\disposable\owned001'

def evidence():
    paths = a.DedicatedPaths(ROOT, *(ROOT + '\\' + name for name in
        ['xemu.exe','config.toml','hdd.qcow2','eeprom.bin','game.iso','bios.bin','bootrom.bin','log.txt']))
    instance = a.OwnedInstance('a'*32, 1234, 100, a.EXE_SHA256, '127.0.0.1', 12345, paths)
    return a.ScopeEvidence('explicit-test-only', 'b'*64, NOW-1_000_000_000,
                           NOW+60_000_000_000, instance, a.DISCOVERY_SCOPE)

class Channel:
    def __init__(self, *, read_size=4096, write_size=4096, mutate=None, close_error=False):
        self.frozen = a._load_frozen()
        self.annex = (Path(__file__).parent.parent/'xemu_rsp_static_contract_001'/'embedded_i386-32bit.xml').read_bytes()
        self.read_size, self.write_size = read_size, write_size
        self.mutate, self.close_error = mutate, close_error
        self.outgoing = bytearray(); self.incoming = bytearray()
        self.commands = []; self.closed = 0; self.acks = 0
    def send(self, data, timeout):
        assert 0 < timeout <= 5
        n = min(len(data), self.write_size)
        self.outgoing.extend(data[:n])
        if self.outgoing == b'+':
            self.acks += 1; self.outgoing.clear()
        elif b'#' in self.outgoing:
            mark = self.outgoing.index(b'#')
            if len(self.outgoing) == mark+3:
                cmd = bytes(self.outgoing[1:mark]); self.outgoing.clear()
                self.commands.append(cmd)
                if cmd == b'qSupported:qXfer:features:read+':
                    response = b'PacketSize=20020;qXfer:features:read+;vContSupported+;multiprocess+'
                else:
                    _,_,_,name,span = cmd.split(b':')
                    offset, amount = [int(v,16) for v in span.split(b',')]
                    doc = a.TARGET_XML if name == b'target.xml' else self.annex
                    response = (b'l' if offset+amount >= len(doc) else b'm') + doc[offset:offset+amount]
                frame = b'+' + self.frozen.frame(response)
                if self.mutate: frame = self.mutate(cmd, response, frame)
                self.incoming.extend(frame)
        return n
    def recv(self, cap, timeout):
        assert 0 < timeout <= 5
        n = min(cap,self.read_size,len(self.incoming))
        result = bytes(self.incoming[:n]); del self.incoming[:n]
        return result
    def close(self, timeout):
        self.closed += 1
        if self.close_error: raise OSError('fake close failure')

class Broker:
    def __init__(self, channel=None, stage=None):
        self.channel = channel or Channel(); self.stage = stage; self.calls=[]
    def claim(self, ev, digest):
        self.calls.append('claim')
        self.attestation = a.OwnerAttestation(ev.instance,digest,NOW,'fixture',True,True)
        if self.stage == 'claim': raise PermissionError('synthetic denial')
        if self.stage == 'attestation': return replace(self.attestation, evidence_sha256='c'*64)
        return self.attestation
    def open_owned(self, attestation, timeout):
        self.calls.append('open')
        if self.stage == 'open': raise OSError('synthetic open failure')
        return self.channel
    def revalidate(self, channel):
        self.calls.append('revalidate')
        assert channel is self.channel
        if self.stage == 'revalidate': return replace(self.attestation, instance=replace(self.attestation.instance,pid=42))
        return self.attestation

def attempt(broker, ev=None, **kw):
    return a.DiscoveryAttempt(broker,ev or evidence(),wall_clock=lambda:NOW,monotonic=lambda:1.0,**kw)

class ReviewTests(unittest.TestCase):
    def test_success_and_exact_query_allowlist(self):
        b=Broker(); obj=attempt(b); result=obj.run()
        self.assertEqual((result['register_bytes'],result['register_count']),(344,50))
        self.assertEqual(result['claim'],'offline_fixture_only')
        self.assertFalse(result['guest_identity_validated'])
        self.assertEqual(b.channel.closed,1)
        self.assertTrue(all(c == b'qSupported:qXfer:features:read+' or c.startswith(b'qXfer:features:read:') for c in b.channel.commands))
        before=list(b.calls)
        with self.assertRaises(a.DiscoveryError): obj.run()
        self.assertEqual(before,b.calls)
    def test_partial_io(self):
        b=Broker(Channel(read_size=1,write_size=1)); self.assertEqual(attempt(b).run()['register_bytes'],344)
    def test_invalid_admission_has_no_broker_calls(self):
        base=evidence()
        invalid=[replace(base,actions=()),replace(base,message_id=''),replace(base,issued_unix_ns=NOW+1),
                 replace(base,expires_unix_ns=NOW),replace(base,issued_unix_ns=NOW-61_000_000_000),
                 replace(base,instance=replace(base.instance,pid=True)),replace(base,instance=replace(base.instance,host='localhost')),
                 replace(base,instance=replace(base.instance,paths=replace(base.instance.paths,hdd=r'C:\original\disk'))),
                 replace(base,instance=replace(base.instance,paths=replace(base.instance.paths,hdd=base.instance.paths.iso)))]
        for ev in invalid:
            with self.subTest(ev=ev):
                b=Broker(); obj=attempt(b,ev)
                with self.assertRaises(a.DiscoveryError): obj.run()
                self.assertEqual(b.calls,[]); self.assertEqual(obj.state,'failed')
    def test_broker_denials_are_terminal(self):
        for stage in ['claim','attestation','open','revalidate']:
            with self.subTest(stage=stage):
                b=Broker(stage=stage); obj=attempt(b)
                with self.assertRaises(a.DiscoveryError): obj.run()
                self.assertEqual(b.channel.commands,[])
                count=len(b.calls)
                with self.assertRaises(a.DiscoveryError): obj.run()
                self.assertEqual(count,len(b.calls))
                self.assertEqual(b.channel.closed,1 if stage=='revalidate' else 0)
    def test_protocol_rejections_close_without_cleanup_packets(self):
        mutations={
            'negative_ack':lambda c,r,f:b'-', 'eof':lambda c,r,f:b'',
            'bad_checksum':lambda c,r,f:f[:-2]+b'zz',
            'trailing':lambda c,r,f:f+b'+', 'nested':lambda c,r,f:b'+$$#00',
            'oversize':lambda c,r,f:b'+$'+b'a'*4097,
            'error':lambda c,r,f:b'+$E00#a5',
        }
        for name,mutate in mutations.items():
            with self.subTest(name=name):
                b=Broker(Channel(mutate=mutate)); obj=attempt(b)
                with self.assertRaises(a.DiscoveryError): obj.run()
                self.assertEqual(len(b.channel.commands),1); self.assertEqual(b.channel.closed,1)
                self.assertEqual(b.channel.acks,0 if name != 'error' else 1)
    def test_bad_features_stop_before_xml(self):
        for features in [b'PacketSize=100;qXfer:features:read+',b'PacketSize=1000;qXfer:features:read-',
                         b'PacketSize=1000;PacketSize=1000;qXfer:features:read+',b'\xff']:
            b=Broker(); b.channel.mutate=lambda c,r,f:b'+'+b.channel.frozen.frame(features)
            with self.assertRaises(a.DiscoveryError): attempt(b).run()
            self.assertEqual(len(b.channel.commands),1)
    def test_target_and_annex_exactness(self):
        for target in [True,False]:
            b=Broker()
            def mutate(c,r,f):
                match = b'target.xml:' in c if target else b'i386-32bit.xml:' in c
                return b'+'+b.channel.frozen.frame(r[:-1]+b'X') if match else f
            b.channel.mutate=mutate
            with self.assertRaises(a.DiscoveryError): attempt(b).run()
            if target: self.assertFalse(any(b'i386-32bit.xml:' in c for c in b.channel.commands))
    def test_close_failure_invalidates_success(self):
        b=Broker(Channel(close_error=True)); obj=attempt(b)
        with self.assertRaises(a.DiscoveryError): obj.run()
        self.assertEqual(obj.state,'failed'); self.assertIn('transport_close_outcome_uncertain',obj.events)
    def test_send_contract_failure_is_terminal(self):
        for returned in [0,-1,True,999999]:
            b=Broker(); b.channel.send=lambda data,timeout:returned
            with self.assertRaises(a.DiscoveryError): attempt(b).run()
            self.assertEqual(b.channel.closed,1)
    def test_no_arbitrary_command(self):
        b=Broker(); wire=a._DiscoveryWire(b.channel,b.channel.frozen,a.Limits(),lambda:1.0,15.0)
        for cmd in [b'?',b'D',b'g',b'm0,1',b'Z0,0,1',b'c',b'\x03',b'qRcmd,00',b'qXfer:features:read:other.xml:0,10']:
            with self.assertRaises(a.DiscoveryError): wire._exchange(cmd)
        self.assertEqual(b.channel.commands,[])
    def test_deadline_and_limits(self):
        for kwargs in [{'packet':True},{'packet':65536},{'total_seconds':31},{'io_seconds':float('nan')},{'xml_chunks':65}]:
            with self.assertRaises(ValueError): a.Limits(**kwargs)
        b=Broker(); ticks=iter([1.0,20.0]); obj=a.DiscoveryAttempt(b,evidence(),wall_clock=lambda:NOW,monotonic=lambda:next(ticks))
        with self.assertRaises(a.DiscoveryError): obj.run()
        self.assertNotIn('open',b.calls)
    def test_chunk_cap_and_nonprogress(self):
        b=Broker()
        with self.assertRaises(a.DiscoveryError): attempt(b,limits=a.Limits(xml_chunks=2)).run()
        self.assertEqual(len(b.channel.commands),3)
        b=Broker()
        b.channel.mutate=lambda c,r,f: b'+'+b.channel.frozen.frame(b'm') if b'target.xml:' in c else f
        with self.assertRaises(a.DiscoveryError): attempt(b).run()
        self.assertEqual(len(b.channel.commands),2)
    def test_malformed_escape_and_rle(self):
        for raw in [b'}',b'*A',b'a*+',b'a*\x7f']:
            b=Broker()
            b.channel.mutate=lambda c,r,f: b'+$'+raw+b'#'+f'{sum(raw)&255:02x}'.encode()
            with self.assertRaises(a.DiscoveryError): attempt(b).run()
            self.assertEqual(b.channel.closed,1)
    def test_timeout_after_partial_send_no_resend(self):
        b=Broker(Channel(write_size=1)); clock=[1.0]
        real_send=b.channel.send
        def send(data,timeout):
            result=real_send(data,timeout); clock[0]=100.0; return result
        b.channel.send=send
        obj=a.DiscoveryAttempt(b,evidence(),wall_clock=lambda:NOW,monotonic=lambda:clock[0])
        with self.assertRaises(a.DiscoveryError): obj.run()
        self.assertEqual(bytes(b.channel.outgoing),b'$'); self.assertEqual(b.channel.closed,1)
    def test_interrupt_cleanup_and_terminal_state(self):
        b=Broker()
        def interrupt(data,timeout): raise KeyboardInterrupt()
        b.channel.send=interrupt; obj=attempt(b)
        with self.assertRaises(KeyboardInterrupt): obj.run()
        self.assertEqual(obj.state,'failed'); self.assertEqual(b.channel.closed,1)
        with self.assertRaises(a.DiscoveryError): obj.run()
    def test_arbitrary_broker_cannot_claim_runtime(self):
        b=Broker(); original=b.claim
        def claim(ev,digest):
            return replace(original(ev,digest),provenance='runtime')
        b.claim=claim
        with self.assertRaises(a.DiscoveryError): attempt(b).run()
        self.assertNotIn('open',b.calls)

if __name__ == '__main__': unittest.main(verbosity=2)
