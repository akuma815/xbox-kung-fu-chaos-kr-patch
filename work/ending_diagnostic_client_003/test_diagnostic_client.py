"""Independent offline tests. All transport events are invented bytes, never targets."""
import ast
import json
import hashlib
from pathlib import Path
import unittest
import warnings
import diagnostic_client as d

CORE = 'eax ebx ecx edx esp ebp esi edi eip eflags'.split()
def xml(bits=32, arch='i386'):
    return ('<target><architecture>'+arch+'</architecture><feature name="core">'+''.join(f'<reg name="{n}" bitsize="{bits}" regnum="{i}"/>' for i,n in enumerate(CORE))+'</feature></target>').encode()
def reply(value): return b'+'+d.frame(value)
def startup(doc=None):
    return [reply(b'PacketSize=1000;qXfer:features:read+'), reply(b'l'+(xml() if doc is None else doc))]
def client(tail=(), identity=False, doc=None, limits=None):
    events=startup(doc)+( [reply(b'aa')] if identity else [])+list(tail)
    t=d.FixtureTransport(events); c=d.RSPClient(t,limits or d.Limits()); c.negotiate()
    if identity:c.validate_identity({0x100:b'\xaa'})
    return c,t
def greet():return b'{"QMP":{"version":{"qemu":{"major":1,"minor":0,"micro":0}},"capabilities":[]}}\n'
def qreply(value,i):return (json.dumps({'return':value,'id':i})+'\n').encode()
def qclient(tail=()):
    t=d.FixtureTransport([greet(),qreply({},1)]+list(tail)); c=d.QMPClient(t);c.negotiate();return c,t

def controller(tail=(),grant=True):
    c,t=client(tail,True)
    g=d.SimulationGrant(True,True,True,frozenset({(0,0x200,1),(1,0x300,1)})) if grant else None
    return d.SimulationController(c,g),t

class Wire(unittest.TestCase):
    def test_escape_checksum_roundtrip(self):
        for p in [b'',b'$#}*',bytes(range(256)),b'hello']:
            with self.subTest(p=p[:10]):
                f=d.frame(p); wire=f[1:-3]
                self.assertEqual(int(f[-2:],16),sum(wire)&255)
                self.assertEqual(d.decode_payload(wire),p)
    def test_rle_and_literal_star(self):
        self.assertEqual(d.decode_payload(b'A* '),b'AAAA')
        self.assertEqual(d.decode_payload(b'}\x0a'),b'*')
    def test_bad_rle_escape_bounds(self):
        for w in [b'}',b'* ',b'A*',b'A*\x1f',b'A*$',b'A*#',b'A*+',b'A*-',b'A*\x7f']:
            with self.subTest(w=w),self.assertRaises(d.ProtocolError):d.decode_payload(w)
        with self.assertRaises(d.ProtocolError):d.decode_payload(b'A*~',10)
        with self.assertRaises(d.ProtocolError):d.decode_payload(b'abc',2)
    def test_partial_every_byte(self):
        packet=reply(b'ff');c,t=client([bytes([x]) for x in packet]);self.assertEqual(c.read_memory(1,1),b'\xff')
    def test_checksum_retry_read_only(self):
        c,t=client([b'+$ff#00',d.frame(b'ff')]);self.assertEqual(c.read_memory(1,1),b'\xff');self.assertIn(b'-',t.sent)
        self.assertEqual(t.sent.count(d.frame(b'm1,1')),1)
    def test_nack_read_retry(self):
        c,t=client([b'-',reply(b'ff')]);self.assertEqual(c.read_memory(1,1),b'\xff');self.assertEqual(t.sent.count(d.frame(b'm1,1')),2)
    def test_failure_poison_no_more_sends(self):
        for events in [[d.TIMEOUT],[d.DISCONNECT],[b'?'],[b'+$ff#gg'],[b'+$ff#00']*3,[b'-']*3,[reply(b'E01')]]:
            with self.subTest(events=events):
                c,t=client(events,True)
                with self.assertRaises(d.ProtocolError):c.read_memory(1,1)
                self.assertTrue(c.poisoned);self.assertFalse(c.negotiated);self.assertFalse(c.identity_validated);self.assertIsNone(c.register_bytes)
                sent=list(t.sent)
                for operation in [lambda:c.read_stop(),lambda:c.negotiate(),lambda:d.SimulationController(c,d.SimulationGrant(True,True)).pause()]:
                    with self.assertRaises(d.ProtocolError):operation()
                self.assertEqual(t.sent,sent)
    def test_packet_expansion_limit(self):
        for limits,wire in [(d.Limits(packet=4),b'$abcde#00'),(d.Limits(expanded=2),d.frame(b'abc'))]:
            c=d.RSPClient(d.FixtureTransport([wire]),limits)
            with self.assertRaises(d.ProtocolError):c._packet()
    def test_limits_exact_and_bounded(self):
        for kw in [{'packet':True},{'memory':1.5},{'xml':0},{'packet':1048577},{'attempts':9},{'chunks':257}]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):d.Limits(**kw)
    def test_fixture_only_backend(self):
        class Sub(d.FixtureTransport):pass
        for cls in [d.RSPClient,d.QMPClient]:
            for obj in [object(),Sub()]:
                with self.assertRaises(TypeError):cls(obj)
        with self.assertRaises(TypeError):d.FixtureTransport(['text'])
        t=d.FixtureTransport([d.DISCONNECT]);
        with self.assertRaises(d.FixtureDisconnected):t.read_byte()
        with self.assertRaises(d.FixtureDisconnected):t.send(b'x')

class Reader(unittest.TestCase):
    def test_good_schema_registers_stop_identity(self):
        c,t=client([reply(b'00'*40),d.frame(b'T05thread:p1.2;0:01020304;')],True)
        self.assertEqual(c.register_bytes,40);self.assertEqual(c.read_registers(),bytes(40))
        s=d.parse_stop(b'T05thread:p1.2;0:01020304;');self.assertIsNone(s['guest_thread_identity']);self.assertEqual(s['opaque_fields']['thread'],'p1.2')
    def test_core_width_and_architecture(self):
        for doc in [xml(8),xml(64),xml(32,'arm'),xml().replace(b'name="eax"',b'name="ebx"'),xml().replace(b'regnum="1"',b'regnum="7"'),xml().replace(b'</target>',b'<xi:include xmlns:xi="x" href="x"/></target>'),b'<!DOCTYPE target>'+xml(),b'not xml']:
            with self.subTest(doc=doc[:60]):
                c=d.RSPClient(d.FixtureTransport(startup(doc)))
                with self.assertRaises(d.ProtocolError):c.negotiate()
                self.assertTrue(c.poisoned)
    def test_multichunk_xml_success_and_limits(self):
        doc=xml();events=startup()[:1]+[reply(b'm'+doc[:100]),reply(b'l'+doc[100:])]
        c=d.RSPClient(d.FixtureTransport(events));self.assertEqual(c.negotiate()['register_bytes'],40)
        c=d.RSPClient(d.FixtureTransport(startup()),d.Limits(xml=32))
        with self.assertRaises(d.ProtocolError):c.negotiate()
        self.assertTrue(c.poisoned)
    def test_internal_memory_bounds(self):
        c,t=client();before=list(t.sent)
        for command in [b'm100,101',b'mffffffff,2',b'm100000000,1',b'm0,0']:
            with self.assertRaises(d.ProtocolError):c._exchange(command)
        self.assertEqual(t.sent,before)

    def test_feature_xml_transfer_failures(self):
        cases=[[reply(b'PacketSize=1000')],[reply(b'PacketSize=1000;PacketSize=1000;qXfer:features:read+')],[reply(b'PacketSize=3f;qXfer:features:read+')],startup()[:1]+[reply(b'm')],startup()[:1]+[reply(b'x')],startup()[:1]+[reply(b'ma')]*2]
        for events in cases:
            with self.subTest(events=events):
                c=d.RSPClient(d.FixtureTransport(events),d.Limits(chunks=2))
                with self.assertRaises(d.ProtocolError):c.negotiate()
                self.assertTrue(c.poisoned)
    def test_malformed_payloads_poison(self):
        for op,payload in [('memory',b'zz'),('memory',b'0000'),('registers',b'00')]:
            with self.subTest(op=op,payload=payload):
                c,t=client([d.frame(payload) if op=='stop' else reply(payload)],True)
                with self.assertRaises(d.ProtocolError):
                    if op=='memory':c.read_memory(1,1)
                    elif op=='registers':c.read_registers()
                    else:c.read_stop()
                self.assertTrue(c.poisoned)
    def test_identity_mismatch(self):
        c,t=client([reply(b'bb')])
        with self.assertRaises(d.ProtocolError):c.validate_identity({1:b'\xaa'})
        self.assertTrue(c.poisoned);self.assertFalse(c.identity_validated)
    def test_memory_endpoint_valid(self):
        c,t=client([reply(b'aa')]);self.assertEqual(c.read_memory(0xffffffff,1),b'\xaa')
    def test_memory_invalid_bounds(self):
        for a,n in [(True,1),(1,True),(-1,1),(2**32,1),(2**32-1,2),(0,257),(0,0),(1.5,1)]:
            with self.subTest(a=a,n=n):
                c,t=client();before=list(t.sent)
                with self.assertRaises(d.ProtocolError):c.read_memory(a,n)
                self.assertEqual(before,t.sent)
    def test_forbidden_commands(self):
        c,t=client();before=list(t.sent)
        for command in [b'M1,1:00',b'X1,1:a',b'G00',b'P8=00',b'qRcmd,ff',b'vRun',b'vAttach;1',b'vKill;1',b'D',b'?',b'k',b'!',b'c',b'Z0,200,1',b's']:
            with self.subTest(command=command),self.assertRaises(d.ProtocolError):c._exchange(command)
        self.assertEqual(before,t.sent)
    def test_stop_validation(self):
        for p in [b'S05x',b'T05thread:1',b'T05thread:1;thread:2;',b'T050:aa;0:bb;',b'T05x:aa;',b'T050:abc;',b'T05thread:bad!;',b'Tzz']:
            with self.subTest(p=p),self.assertRaises(d.ProtocolError):d.parse_stop(p)
        self.assertEqual(d.parse_stop(b'S05')['signal'],5)

class QMP(unittest.TestCase):
    def test_normal_partial_and_event(self):
        wire=greet()+qreply({},1)+b'{"event":"STOP"}\n'+qreply({'running':False,'status':'paused'},2)
        t=d.FixtureTransport([bytes([b]) for b in wire]);c=d.QMPClient(t);c.negotiate();self.assertFalse(c.query_status()['running'])
    def test_bad_ids_envelopes_nonfinite(self):
        cases=[b'{"id":true,"return":{}}\n',b'{"id":1.0,"return":{}}\n',b'{"id":2,"return":{}}\n',b'{"id":1,"return":{},"error":{}}\n',b'{"id":1,"id":1,"return":{}}\n',b'{"id":1,"return":{},"extra":NaN}\n',b'{"id":1,"return":{},"extra":Infinity}\n',b'{"id":1,"return":{},"extra":1e400}\n',b'{"id":1,"return":{},"extra":{"n":-1e400}}\n',b'{"event":"STOP","id":1}\n']
        for line in cases:
            with self.subTest(line=line):
                t=d.FixtureTransport([greet(),line]);c=d.QMPClient(t)
                with self.assertRaises(d.ProtocolError):c.negotiate()
                self.assertTrue(c.poisoned);before=list(t.sent)
                with self.assertRaises(d.ProtocolError):c.query_status()
                self.assertEqual(t.sent,before)
    def test_bad_status_poison(self):
        c,t=qclient([qreply({'running':1,'status':'paused'},2)])
        with self.assertRaises(d.ProtocolError):c.query_status()
        self.assertTrue(c.poisoned);self.assertFalse(c.ready)
    def test_timeout_disconnect_json_limit(self):
        for events in [[d.TIMEOUT],[d.DISCONNECT],[b'[]\n'],[b'not json\n'],[b'x'*4097]]:
            with self.subTest(events=str(events)[:30]):
                c=d.QMPClient(d.FixtureTransport(events))
                with self.assertRaises(d.ProtocolError):c.negotiate()
                self.assertTrue(c.poisoned)
    def test_event_limit_and_greeting_version(self):
        t=d.FixtureTransport([greet(),b'{"event":"STOP"}\n'*2]);c=d.QMPClient(t,d.Limits(chunks=2))
        with self.assertRaises(d.ProtocolError):c.negotiate()
        self.assertTrue(c.poisoned)
        c=d.QMPClient(d.FixtureTransport([greet().replace(b'"major":1',b'"major":true')]))
        with self.assertRaises(d.ProtocolError):c.negotiate()
        self.assertTrue(c.poisoned)

    def test_qmp_commands_forbidden(self):
        c,t=qclient();before=list(t.sent)
        for cmd in ['stop','cont','quit','human-monitor-command']:
            with self.assertRaises(d.ProtocolError):c._request(cmd)
        self.assertEqual(t.sent,before)

class Controls(unittest.TestCase):
    def test_default_denied_no_send(self):
        ctrl,t=controller(grant=False);before=list(t.sent)
        with self.assertRaises(d.ProtocolError):ctrl.pause()
        self.assertEqual(t.sent,before)
    def test_full_simulated_cycle(self):
        ctrl,t=controller([d.frame(b'S05'),reply(b'OK'),reply(b'OK'),b'+',d.frame(b'T05thread:1;')])
        ctrl.pause();ctrl.breakpoint(0,0x200);ctrl.breakpoint(0,0x200,insert=False);ctrl.resume();ctrl.observe_stop()
        self.assertEqual(ctrl.state,'stopped');self.assertEqual(ctrl.installed,set())
        for packet in [b'\x03',d.frame(b'Z0,200,1'),d.frame(b'z0,200,1'),d.frame(b'c')]:self.assertEqual(t.sent.count(packet),1)
    def test_allowlist_and_state(self):
        ctrl,t=controller([d.frame(b'S05')]);before=list(t.sent)
        with self.assertRaises(d.ProtocolError):ctrl.breakpoint(0,0x200)
        with self.assertRaises(d.ProtocolError):ctrl.resume()
        self.assertEqual(before,t.sent);ctrl.pause();before=list(t.sent)
        for args in [(0,0x201),(2,0x200),(False,0x200)]:
            with self.assertRaises(d.ProtocolError):ctrl.breakpoint(*args)
        with self.assertRaises(d.ProtocolError):ctrl.breakpoint(0,0x200,insert=False)
        self.assertEqual(before,t.sent)
    def test_control_never_replayed_and_poisoned(self):
        for failure in [[d.TIMEOUT],[d.DISCONNECT],[b'-'],[b'+$OK#00'],[reply(b'E01')],[reply(b'')]]:
            with self.subTest(failure=failure):
                ctrl,t=controller([d.frame(b'S05')]+failure);ctrl.pause()
                with self.assertRaises(d.ProtocolError):ctrl.breakpoint(0,0x200)
                self.assertEqual(t.sent.count(d.frame(b'Z0,200,1')),1);self.assertEqual(ctrl.state,'uncertain');self.assertTrue(ctrl.client.poisoned)
                before=list(t.sent)
                with self.assertRaises(d.ProtocolError):ctrl.resume()
                self.assertEqual(before,t.sent)
    def test_pause_and_resume_uncertainty(self):
        for op in ['pause','resume','observe']:
            ctrl,t=controller(([d.frame(b'S05')] if op!='pause' else [])+([b'+'] if op=='observe' else [])+[d.TIMEOUT])
            if op!='pause':ctrl.pause()
            if op=='observe':ctrl.resume()
            with self.assertRaises(d.ProtocolError):{'pause':ctrl.pause,'resume':ctrl.resume,'observe':ctrl.observe_stop}[op]()
            self.assertTrue(ctrl.client.poisoned);self.assertEqual(ctrl.state,'uncertain')
    def test_identity_required(self):
        c,t=client();ctrl=d.SimulationController(c,d.SimulationGrant(True,True));before=list(t.sent)
        with self.assertRaises(d.ProtocolError):ctrl.pause()
        self.assertEqual(before,t.sent)
    def test_internal_control_boundary(self):
        for command in [b'M1,1:00',b'X1,1:a',b'G00',b'P8=00',b'qRcmd,ff',b'c100',b'Z0,201,1',b'Z2,200,1',b'Z0,200,2']:
            with self.subTest(command=command):
                ctrl,t=controller([d.frame(b'S05')]);ctrl.pause();before=list(t.sent)
                with self.assertRaises(d.ProtocolError):ctrl._control_exchange(command)
                self.assertEqual(t.sent,before)
        ctrl,t=controller(grant=False);before=list(t.sent)
        with self.assertRaises(d.ProtocolError):ctrl._control_exchange(b'c',False)
        self.assertEqual(t.sent,before)

    def test_grant_validation(self):
        for kw in [{'simulation_only':1},{'breakpoints':set()},{'breakpoints':frozenset({(2,1,1)})},{'breakpoints':frozenset({(0,1,2)})}]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):d.SimulationGrant(**kw)

class SourceBoundary(unittest.TestCase):
    def test_source_import_allowlist_and_warning_free(self):
        source=Path(d.__file__).read_text(encoding='utf-8')
        with warnings.catch_warnings():
            warnings.simplefilter('error');tree=ast.parse(source);compile(tree,d.__file__,'exec')
        imports=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):imports.update(a.name for a in node.names)
            if isinstance(node,ast.ImportFrom):imports.add(node.module)
        self.assertLessEqual(imports,{'collections','dataclasses','functools','json','re','math','hashlib','xml.etree.ElementTree'})
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):self.assertNotIn(node.func.id,{'open','exec','eval','__import__'})
        # This is a source boundary check, not a sandbox against deliberate monkeypatches.



STATIC = Path(__file__).parent.parent/'xemu_rsp_static_contract_001'
EVIDENCE_HASH='d1911ffb096c55941f2e434d20a6739bc359f2736162e729bb8fbbd79292ce1f'
FEATURE_HASH='79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a'
DOCTYPE=b'<!DOCTYPE target SYSTEM "gdb-target.dtd">'
TARGET=b'<?xml version="1.0"?>'+DOCTYPE+b'<target><architecture>i386</architecture><xi:include href="i386-32bit.xml"/></target>'
def transfer(data, step=1024):
    return [reply((b'l' if offset+step>=len(data) else b'm')+data[offset:offset+step]) for offset in range(0,len(data),step)] or [reply(b'l')]
def annex_events(target=TARGET, feature=None):
    if feature is None:feature=(STATIC/'embedded_i386-32bit.xml').read_bytes()
    return [reply(b'PacketSize=20020;qXfer:features:read+')]+transfer(target)+transfer(feature)

class Annex(unittest.TestCase):
    def test_pins_source_shaped_handshake_and_register_payload(self):
        evidence=(STATIC/'static_evidence.json').read_bytes();feature=(STATIC/'embedded_i386-32bit.xml').read_bytes()
        self.assertEqual(hashlib.sha256(evidence).hexdigest(),EVIDENCE_HASH)
        self.assertEqual(hashlib.sha256(feature).hexdigest(),FEATURE_HASH)
        record=json.loads(evidence);regs=record['source_register_map']['registers']
        self.assertEqual(len(regs),50);self.assertEqual(sum(r['bitsize']//8 for r in regs),344)
        t=d.FixtureTransport(annex_events()+[reply(b'00'*344)]);c=d.RSPClient(t)
        result=c.negotiate();self.assertEqual(c.packet_size,4096);self.assertEqual(c.register_bytes,344)
        self.assertEqual(len(c.read_registers()),344)
        cmds=[d.decode_payload(p[1:-3]) for p in t.sent if p.startswith(b'$')]
        annex=[cmd for cmd in cmds if b':i386-32bit.xml:' in cmd]
        self.assertEqual(len(annex),8)
        self.assertEqual(annex,[f'qXfer:features:read:i386-32bit.xml:{i:x},400'.encode() for i in range(0,7372,1024)])
        self.assertNotIn(b'?',cmds);self.assertNotIn(b'D',cmds)
    def assert_bad(self,events,limits=None):
        t=d.FixtureTransport(events);c=d.RSPClient(t,limits or d.Limits())
        with self.assertRaises(d.ProtocolError):c.negotiate()
        self.assertTrue(c.poisoned);self.assertFalse(c.negotiated)
        before=list(t.sent)
        with self.assertRaises(d.ProtocolError):c.read_registers()
        self.assertEqual(t.sent,before)
        return t
    def test_unknown_annex_paths_and_urls_rejected_before_fetch(self):
        for href in [b'other.xml',b'../i386-32bit.xml',b'/i386-32bit.xml',b'file:///i386-32bit.xml',b'https://host/x',b'i386%2d32bit.xml',b'i386-32bit.xml?x',b'target.xml']:
            with self.subTest(href=href):
                t=self.assert_bad(annex_events(TARGET.replace(b'i386-32bit.xml',href)))
                cmds=[p for p in t.sent if p.startswith(b'$qXfer')]
                self.assertEqual(len(cmds),1)
    def test_entities_and_unrecognized_doctypes(self):
        for declaration in [b'<!DOCTYPE target SYSTEM "http://host/x">',b'<!DOCTYPE target SYSTEM "file:///x">',b'<!DOCTYPE target [<!ENTITY x "i386">]>',b'<!DOCTYPE target PUBLIC "x" "gdb-target.dtd">',b'<!ENTITY x "i386">',DOCTYPE+DOCTYPE]:
            with self.subTest(declaration=declaration):self.assert_bad(annex_events(TARGET.replace(DOCTYPE,declaration)))
        self.assert_bad(annex_events(TARGET.replace(b'>i386<',b'>&custom;<')))
    def test_nested_duplicate_and_cycle_rejection(self):
        for feature in [b'<feature name="x"><xi:include href="i386-32bit.xml"/></feature>',b'<feature name="x"><xi:include href="target.xml"/></feature>']:
            with self.subTest(feature=feature):self.assert_bad(annex_events(feature=feature))
        include=b'<xi:include href="i386-32bit.xml"/>'
        self.assert_bad(annex_events(TARGET.replace(include,include+include)))
    def test_include_attributes_and_unbound_prefix(self):
        include=b'<xi:include href="i386-32bit.xml"/>'
        for bad in [b'<xi:include href="i386-32bit.xml" parse="text"/>',b'<xi:include/>',b'<xi:include href="i386-32bit.xml"><fallback/></xi:include>',b'<xx:include href="i386-32bit.xml"/>']:
            with self.subTest(bad=bad):self.assert_bad(annex_events(TARGET.replace(include,bad)))
    def test_comments_cannot_repair_malformed_markup(self):
        for target in [TARGET.replace(b'xi:include',b'xi:incl<!--x-->ude'),TARGET.replace(b'<architecture>',b'<architec<!--x-->ture>'),TARGET.replace(b'<!DOCTYPE',b'<!DOC<!--x-->TYPE')]:
            with self.subTest(target=target):self.assert_bad(annex_events(target))
    def test_annex_exact_hash_binding(self):
        feature=(STATIC/'embedded_i386-32bit.xml').read_bytes()
        self.assert_bad(annex_events(feature=feature.replace(b'bitsize="32"',b'bitsize="64"',1)))
        self.assert_bad(annex_events(feature=feature+b' '))
    def test_reserved_internal_marker_rejected(self):
        self.assert_bad(annex_events(TARGET.replace(b'xi:include',b'bounded-include')))
    def test_aggregate_xml_and_chunk_budgets(self):
        # Neither document separately exceeds 7400, but the aggregate does.
        self.assert_bad(annex_events(),d.Limits(xml=7400))
        self.assert_bad(annex_events(),d.Limits(chunks=8))
    def test_annex_failure_disconnect_and_empty_progress(self):
        base=[reply(b'PacketSize=20020;qXfer:features:read+')]+transfer(TARGET)
        for tail in [[d.TIMEOUT],[d.DISCONNECT],[reply(b'm')],[reply(b'E00')]]:
            with self.subTest(tail=tail):self.assert_bad(base+tail)
    def test_retired_read_stop_poison_without_send(self):
        c,t=client();before=list(t.sent)
        with self.assertRaises(d.ProtocolError):c.read_stop()
        self.assertTrue(c.poisoned);self.assertEqual(t.sent,before)
    def test_question_and_detach_never_sent(self):
        c,t=client();before=list(t.sent)
        for cmd in [b'?',b'D']:
            with self.assertRaises(d.ProtocolError):c._exchange(cmd)
        self.assertEqual(t.sent,before)

if __name__=='__main__':unittest.main(verbosity=2)
