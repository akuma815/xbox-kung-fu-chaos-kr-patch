"""OFFLINE fixture protocol exercise. No network/process/backend extension point."""
from collections import deque
from dataclasses import dataclass
from functools import wraps
import json
import math
import re
import xml.etree.ElementTree as ET

class ProtocolError(Exception): pass
class FixtureTimeout(ProtocolError): pass
class FixtureDisconnected(ProtocolError): pass
TIMEOUT = object()
DISCONNECT = object()

@dataclass(frozen=True)
class Limits:
    packet: int = 4096
    expanded: int = 16384
    memory: int = 256
    xml: int = 32768
    chunks: int = 64
    attempts: int = 3
    def __post_init__(self):
        for key, value in vars(self).items():
            if type(value) is not int or not 1 <= value <= 1048576:
                raise ValueError('Limits must be positive bounded integers')
        if self.attempts > 8 or self.chunks > 256:
            raise ValueError('Retry/chunk bounds too large')

class FixtureTransport:
    """Only byte chunks and explicit sentinel events. Never performs I/O."""
    def __init__(self, events=()):
        self._events = deque()
        for event in events:
            if type(event) is not bytes and event is not TIMEOUT and event is not DISCONNECT:
                raise TypeError('Fixture events must be bytes or sentinels')
            self._events.append(event)
        self.sent = []
        self._pending = b''
        self.closed = False
    def read_byte(self):
        if self.closed: raise FixtureDisconnected('Fixture disconnected')
        while not self._pending:
            if not self._events: raise FixtureTimeout('Fixture input exhausted')
            event = self._events.popleft()
            if event is TIMEOUT: raise FixtureTimeout('Synthetic timeout')
            if event is DISCONNECT:
                self.closed = True
                raise FixtureDisconnected('Synthetic disconnect')
            self._pending = event
        result, self._pending = self._pending[:1], self._pending[1:]
        return result
    def send(self, data):
        if self.closed: raise FixtureDisconnected('Fixture disconnected')
        if type(data) is not bytes: raise TypeError('Bytes required')
        self.sent.append(data)


def frame(payload):
    if type(payload) is not bytes: raise TypeError('Bytes required')
    wire = bytearray()
    for b in payload:
        if b in b'$#}*': wire.extend((125, b ^ 32))
        else: wire.append(b)
    return b'$' + bytes(wire) + b'#' + f'{sum(wire) & 255:02x}'.encode()


def decode_payload(wire, limit=16384):
    result = bytearray(); i = 0
    while i < len(wire):
        b = wire[i]; i += 1
        if b == 125:
            if i == len(wire): raise ProtocolError('Truncated escape')
            result.append(wire[i] ^ 32); i += 1
        elif b == 42:
            if not result or i == len(wire): raise ProtocolError('Invalid RLE')
            count = wire[i]; i += 1
            if count < 32 or count > 126 or count in b'$#+-':
                raise ProtocolError('Invalid RLE count')
            copies = count - 29
            if len(result) + copies > limit: raise ProtocolError('Expansion limit')
            result.extend(bytes([result[-1]]) * copies)
        else: result.append(b)
        if len(result) > limit: raise ProtocolError('Expansion limit')
    return bytes(result)

def fail_closed(method):
    """An unrecovered public operation error permanently invalidates the session."""
    @wraps(method)
    def guarded(self, *args, **kwargs):
        self._assert_healthy()
        try:
            return method(self, *args, **kwargs)
        except (ProtocolError, ValueError, TypeError, OverflowError, RecursionError) as error:
            self._poison()
            if isinstance(error, ProtocolError):
                raise
            raise ProtocolError('Invalid protocol value') from error
    return guarded

class RSPClient:
    """Strict acknowledgement-mode, all-stop, i386 fixture reader."""
    def __init__(self, transport, limits=Limits()):
        if type(transport) is not FixtureTransport: raise TypeError('Exact FixtureTransport required')
        if type(limits) is not Limits: raise TypeError('Limits required')
        self.transport = transport; self.limits = limits
        self.features = {}; self.packet_size = limits.packet
        self.register_bytes = None; self.identity_validated = False
        self.negotiated = False
        self.poisoned = False
    def _assert_healthy(self):
        if self.poisoned: raise ProtocolError('Session poisoned; create a new fixture session')
    def _poison(self):
        self.poisoned = True
        self.negotiated = False
        self.identity_validated = False
        self.register_bytes = None
        self.features = {}
    def _packet(self, attempts=None):
        self._assert_healthy()
        for _ in range(self.limits.attempts if attempts is None else attempts):
            if self.transport.read_byte() != b'$': raise ProtocolError('Expected response packet')
            raw = bytearray()
            while True:
                b = self.transport.read_byte()
                if b == b'#': break
                raw.extend(b)
                if len(raw) > self.limits.packet: raise ProtocolError('Packet limit')
            checksum = self.transport.read_byte() + self.transport.read_byte()
            if not re.fullmatch(b'[0-9a-fA-F]{2}', checksum): raise ProtocolError('Invalid checksum digits')
            if int(checksum,16) != sum(raw) & 255:
                self.transport.send(b'-'); continue
            value = decode_payload(bytes(raw), self.limits.expanded)
            self.transport.send(b'+'); return value
        raise ProtocolError('Checksum retry limit')
    def _exchange(self, command):
        self._assert_healthy()
        allowed = (command == b'g' or command == b'?' or command == b'qSupported:qXfer:features:read+' or
                   re.fullmatch(b'm[0-9a-f]+,[0-9a-f]+',command) or
                   re.fullmatch(b'qXfer:features:read:target.xml:[0-9a-f]+,[0-9a-f]+',command))
        if not allowed: raise ProtocolError('Command forbidden')
        if len(command) > self.packet_size: raise ProtocolError('Command exceeds negotiated packet size')
        if command.startswith(b'm'):
            self._require()
            address,size=(int(v,16) for v in command[1:].split(b','))
            self._memory_bounds(address,size)
        for _ in range(self.limits.attempts):
            self.transport.send(frame(command))
            ack = self.transport.read_byte()
            if ack == b'-': continue
            if ack != b'+': raise ProtocolError('Expected acknowledgement')
            value = self._packet()
            if re.fullmatch(b'E[0-9a-fA-F]{2}',value): raise ProtocolError('Remote error '+value.decode())
            return value
        raise ProtocolError('Acknowledgement retry limit')
    @fail_closed
    def negotiate(self, expected_architecture='i386'):
        if expected_architecture != 'i386': raise ProtocolError('Only explicit i386 schema supported')
        self.negotiated = False; self.identity_validated = False; self.register_bytes = None
        reply = self._exchange(b'qSupported:qXfer:features:read+')
        try: text = reply.decode('ascii')
        except UnicodeError as e: raise ProtocolError('Invalid feature encoding') from e
        features = {}
        for field in text.split(';'):
            if not field: continue
            if '=' in field: key,value = field.split('=',1)
            elif field[-1:] in ['+','-']: key,value = field[:-1],field[-1]
            else: key,value = field,None
            if not key or key in features: raise ProtocolError('Duplicate/empty feature')
            features[key] = value
        if features.get('qXfer:features:read') != '+': raise ProtocolError('Target description unsupported')
        size = features.get('PacketSize')
        if size is None or not re.fullmatch('[0-9a-fA-F]+',size): raise ProtocolError('PacketSize required')
        self.packet_size = min(int(size,16),self.limits.packet)
        if self.packet_size < 64: raise ProtocolError('PacketSize too small')
        xml = bytearray()
        for _ in range(self.limits.chunks):
            amount = min(self.packet_size-1,1024,self.limits.xml-len(xml))
            if amount <= 0: raise ProtocolError('Target description limit')
            chunk = self._exchange(f'qXfer:features:read:target.xml:{len(xml):x},{amount:x}'.encode())
            if not chunk or chunk[:1] not in [b'm',b'l'] or len(chunk)-1 > amount:
                raise ProtocolError('Malformed target description chunk')
            xml.extend(chunk[1:])
            if chunk[:1] == b'l': break
            if len(chunk)==1: raise ProtocolError('Non-progressing XML transfer')
        else: raise ProtocolError('Target description chunk limit')
        if b'<!' in xml: raise ProtocolError('DTD/declarations forbidden')
        try: root = ET.fromstring(xml)
        except ET.ParseError as e: raise ProtocolError('Invalid target XML') from e
        if root.tag != 'target' or root.findtext('architecture') != expected_architecture:
            raise ProtocolError('Architecture mismatch')
        if any('include' in node.tag for node in root.iter()): raise ProtocolError('External register includes unsupported')
        registers = root.findall('./feature/reg')
        if not registers: raise ProtocolError('No registers')
        total = 0; names = set()
        for index,reg in enumerate(registers):
            if set(reg.attrib)-{'name','bitsize','regnum','type','group','save-restore'}:
                raise ProtocolError('Unsupported register attribute')
            name = reg.get('name'); bits = reg.get('bitsize','')
            number = reg.get('regnum',str(index))
            if not name or name in names or not bits.isdecimal() or not number.isdecimal(): raise ProtocolError('Invalid register')
            if int(number)!=index or int(bits) not in [8,16,32,64,80,128]: raise ProtocolError('Unsupported register layout')
            if name in {'eax','ebx','ecx','edx','esp','ebp','esi','edi','eip','eflags'} and int(bits)!=32:
                raise ProtocolError('i386 core registers must be exactly 32 bits')
            names.add(name); total += int(bits)//8
        if total*2 > self.packet_size or not {'eax','ebx','ecx','edx','esp','ebp','esi','edi','eip','eflags'} <= names:
            raise ProtocolError('Incomplete or oversized register layout')
        self.features=features; self.register_bytes=total; self.negotiated=True
        return {'architecture':expected_architecture,'register_bytes':total,'features':dict(features),'identity_validated':False}
    def _require(self):
        if not self.negotiated: raise ProtocolError('Negotiate first')
    def _memory_bounds(self,address,size):
        if type(address) is not int or type(size) is not int or not 0<=address<2**32 or not 1<=size<=self.limits.memory or address+size>2**32:
            raise ProtocolError('Memory bounds')
        if size*2>self.packet_size: raise ProtocolError('Read exceeds packet size')
    @fail_closed
    def read_memory(self,address,size):
        self._require()
        self._memory_bounds(address,size)
        reply=self._exchange(f'm{address:x},{size:x}'.encode())
        if len(reply)!=size*2 or not re.fullmatch(b'[0-9a-fA-F]+',reply): raise ProtocolError('Invalid memory reply')
        return bytes.fromhex(reply.decode())
    @fail_closed
    def validate_identity(self,expected_ranges):
        self._require(); self.identity_validated=False
        if type(expected_ranges) is not dict or not 1<=len(expected_ranges)<=8: raise ProtocolError('Expected bounded identity ranges required')
        for address,expected in expected_ranges.items():
            if type(expected) is not bytes or not expected: raise ProtocolError('Expected bytes required')
            if self.read_memory(address,len(expected)) != expected: raise ProtocolError('Identity mismatch')
        self.identity_validated=True
        return {'matched_ranges':len(expected_ranges),'scope':'Only caller-specified bytes; not whole image identity or guest thread identity'}
    @fail_closed
    def read_registers(self):
        self._require()
        reply=self._exchange(b'g')
        if len(reply)!=self.register_bytes*2 or not re.fullmatch(b'[0-9a-fA-F]+',reply): raise ProtocolError('Invalid register reply')
        return bytes.fromhex(reply.decode())
    @fail_closed
    def read_stop(self):
        self._require(); reply=self._exchange(b'?')
        return parse_stop(reply)

class QMPClient:
    def __init__(self,transport,limits=Limits()):
        if type(transport) is not FixtureTransport: raise TypeError('Exact FixtureTransport required')
        if type(limits) is not Limits: raise TypeError('Limits required')
        self.transport=transport; self.limits=limits; self.ready=False; self.sequence=0
        self.poisoned=False
    def _assert_healthy(self):
        if self.poisoned: raise ProtocolError('Session poisoned; create a new fixture session')
    def _poison(self):
        self.poisoned=True; self.ready=False
    def _receive(self):
        line=bytearray()
        while True:
            c=self.transport.read_byte()
            if c==b'\n':break
            line.extend(c)
            if len(line)>self.limits.packet:raise ProtocolError('JSON line limit')
        def unique(pairs):
            result={}
            for k,v in pairs:
                if k in result:raise ProtocolError('Duplicate JSON key')
                result[k]=v
            return result
        def finite_float(value):
            parsed=float(value)
            if not math.isfinite(parsed): raise ValueError('Non-finite JSON number')
            return parsed
        try: obj=json.loads(line,parse_float=finite_float,object_pairs_hook=unique,parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Non-finite JSON')))
        except (ValueError,UnicodeError) as e:raise ProtocolError('Invalid JSON') from e
        if type(obj) is not dict:raise ProtocolError('JSON object required')
        return obj
    def _request(self,command):
        if command not in ['qmp_capabilities','query-status']:raise ProtocolError('Command forbidden')
        self.sequence+=1
        self.transport.send((json.dumps({'execute':command,'id':self.sequence})+'\r\n').encode())
        for _ in range(self.limits.chunks):
            obj=self._receive()
            if 'event' in obj:
                if 'id' in obj or 'return' in obj or 'error' in obj:raise ProtocolError('Invalid event envelope')
                continue
            if type(obj.get('id')) is not int or obj.get('id')!=self.sequence or 'error' in obj or 'return' not in obj:raise ProtocolError('Invalid QMP response')
            return obj['return']
        raise ProtocolError('Event limit')
    @fail_closed
    def negotiate(self):
        self.ready=False; greeting=self._receive()
        qmp=greeting.get('QMP')
        if type(qmp) is not dict or type(qmp.get('version')) is not dict or type(qmp.get('capabilities')) is not list:
            raise ProtocolError('Invalid QMP greeting')
        version=qmp['version'].get('qemu')
        if type(version) is not dict or any(type(version.get(k)) is not int or not 0<=version[k]<=65535 for k in ['major','minor','micro']): raise ProtocolError('Invalid QEMU version')
        if any(type(v) is not str for v in qmp['capabilities']): raise ProtocolError('Invalid greeting capabilities')
        if self._request('qmp_capabilities')!={}:raise ProtocolError('Invalid capability response')
        self.ready=True;return greeting
    @fail_closed
    def query_status(self):
        if not self.ready:raise ProtocolError('Negotiate first')
        result=self._request('query-status')
        if type(result) is not dict or type(result.get('running')) is not bool or type(result.get('status')) is not str:
            raise ProtocolError('Invalid status result')
        return result


def parse_stop(reply):
    if type(reply) is not bytes or not re.match(b'^[ST][0-9a-fA-F]{2}',reply):
        raise ProtocolError('Unsupported stop reply')
    fields = {}
    if reply[:1] == b'S':
        if len(reply) != 3: raise ProtocolError('Malformed S reply')
    else:
        if reply[3:] and not reply.endswith(b';'): raise ProtocolError('Unterminated T fields')
        for field in reply[3:].split(b';'):
            if not field: continue
            if b':' not in field: raise ProtocolError('Malformed T field')
            key,value=field.split(b':',1)
            if key.decode('ascii',errors='replace') in fields or not key or not value: raise ProtocolError('Duplicate/empty T field')
            if key == b'thread':
                if not re.fullmatch(rb'(?:p[0-9a-fA-F]+\.)?[0-9a-fA-F]+',value): raise ProtocolError('Invalid opaque thread token')
            elif re.fullmatch(b'[0-9a-fA-F]+',key):
                if not re.fullmatch(b'(?:[0-9a-fA-F]{2})+',value): raise ProtocolError('Malformed expedited register')
            else: raise ProtocolError('Unsupported stop field')
            fields[key.decode()]=value.decode()
    return {'signal':int(reply[1:3],16),'opaque_fields':fields,'guest_thread_identity':None}

@dataclass(frozen=True)
class SimulationGrant:
    simulation_only: bool = False
    pause: bool = False
    resume: bool = False
    breakpoints: frozenset = frozenset()
    def __post_init__(self):
        if any(type(v) is not bool for v in [self.simulation_only,self.pause,self.resume]): raise ValueError('Boolean grants required')
        if type(self.breakpoints) is not frozenset or len(self.breakpoints)>16: raise ValueError('Bounded immutable allowlist required')
        for entry in self.breakpoints:
            if type(entry) is not tuple or len(entry)!=3 or any(type(x) is not int for x in entry): raise ValueError('Breakpoint triple required')
            kind,address,length=entry
            if kind not in [0,1] or not 0<=address<2**32 or length!=1: raise ValueError('Only explicit Z0/Z1 one-byte simulation entries supported')

class SimulationController:
    """Fixture-only control formatting. No claims about live breakpoint semantics."""
    def __init__(self,client,grant=None):
        if type(client) is not RSPClient or type(client.transport) is not FixtureTransport: raise TypeError('Exact fixture RSPClient required')
        if grant is not None and type(grant) is not SimulationGrant: raise TypeError('SimulationGrant required')
        self.client=client;self.grant=grant;self.state='unobserved';self.installed=set()
    def _allow(self,operation):
        self.client._assert_healthy()
        if self.grant is None or not self.grant.simulation_only: raise ProtocolError('Explicit simulation-only grant required')
        if self.state=='uncertain': raise ProtocolError('Uncertain control outcome; no further commands permitted')
        if not self.client.negotiated or not self.client.identity_validated: raise ProtocolError('Validated fixture identity required')
        if operation in ['pause','resume'] and not getattr(self.grant,operation): raise ProtocolError('Control not granted')
    def _control_exchange(self,command,expect_reply=True):
        # Enforce the policy here too: private invocation cannot format arbitrary writes.
        if type(command) is not bytes or type(expect_reply) is not bool:
            raise ProtocolError('Exact control arguments required')
        entry=None; insert=None
        if command==b'c':
            self._allow('resume')
            if expect_reply or self.state!='stopped': raise ProtocolError('Invalid resume transition')
        else:
            match=re.fullmatch(rb'([Zz])([01]),([0-9a-f]+),1',command)
            if not match: raise ProtocolError('Control command forbidden')
            self._allow('breakpoint')
            if not expect_reply or self.state!='stopped': raise ProtocolError('Invalid breakpoint transition')
            entry=(int(match[2]),int(match[3],16),1); insert=match[1]==b'Z'
            if entry not in self.grant.breakpoints: raise ProtocolError('Breakpoint not allowlisted')
            if (insert and entry in self.installed) or (not insert and entry not in self.installed):
                raise ProtocolError('Invalid breakpoint transition')
        if len(command)>self.client.packet_size: raise ProtocolError('Command limit')
        # No retransmission after NACK, timeout, checksum error or disconnect.
        try:
            self.client.transport.send(frame(command))
            if self.client.transport.read_byte()!=b'+': raise ProtocolError('Control acknowledgement unavailable')
            answer=self.client._packet(1) if expect_reply else None
            if entry is not None and answer!=b'OK': raise ProtocolError('Breakpoint success not established')
        except ProtocolError:
            self.state='uncertain';self.client._poison();raise
        if entry is None: self.state='running'
        elif insert: self.installed.add(entry)
        else: self.installed.remove(entry)
        return answer
    def pause(self):
        self._allow('pause')
        if self.state=='stopped': raise ProtocolError('Already stopped')
        try:
            self.client.transport.send(b'\x03')
            result=parse_stop(self.client._packet(1))
        except ProtocolError:
            self.state='uncertain';self.client._poison();raise
        self.state='stopped';return result
    def resume(self):
        self._allow('resume')
        if self.state!='stopped': raise ProtocolError('Known stopped state required')
        self._control_exchange(b'c',False);self.state='running'
    def observe_stop(self):
        self._allow('observe')
        if self.state!='running': raise ProtocolError('Running simulation required')
        try: result=parse_stop(self.client._packet(1))
        except ProtocolError:
            self.state='uncertain';self.client._poison();raise
        self.state='stopped';return result
    def breakpoint(self,kind,address,length=1,*,insert=True):
        self._allow('breakpoint')
        if type(insert) is not bool or any(type(v) is not int for v in [kind,address,length]): raise ProtocolError('Exact breakpoint arguments required')
        entry=(kind,address,length)
        if entry not in self.grant.breakpoints: raise ProtocolError('Breakpoint not allowlisted')
        if self.state!='stopped': raise ProtocolError('Known stopped state required')
        if (insert and entry in self.installed) or (not insert and entry not in self.installed): raise ProtocolError('Invalid breakpoint transition')
        answer=self._control_exchange(f'{"Z" if insert else "z"}{kind},{address:x},{length:x}'.encode())
        if answer!=b'OK':
            self.state='uncertain';self.client._poison();raise ProtocolError('Breakpoint success not established')
