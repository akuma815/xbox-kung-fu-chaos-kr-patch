"""OFFLINE fixture protocol exercise. No network/process/backend extension point."""
from collections import deque
from dataclasses import dataclass
from functools import wraps
import json
import math
import hashlib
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
        allowed = (command == b'g' or command == b'qSupported:qXfer:features:read+' or
                   re.fullmatch(b'm[0-9a-f]+,[0-9a-f]+',command) or
                   re.fullmatch(rb'qXfer:features:read:(?:target\.xml|i386-32bit\.xml):[0-9a-f]+,[0-9a-f]+',command))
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
        budget={'bytes':0,'chunks':0,'documents':0}
        root=self._parse_description(self._read_annex('target.xml',budget))
        if root.tag!='target' or root.findtext('architecture')!=expected_architecture:
            raise ProtocolError('Architecture mismatch')
        if root.attrib or len(root.findall('architecture'))!=1:
            raise ProtocolError('Unsupported target shape')
        registers=[]; included=False
        for node in root:
            if node.tag=='architecture':
                if node.attrib or list(node): raise ProtocolError('Invalid architecture element')
            elif node.tag=='feature':
                if included: raise ProtocolError('Mixed inline and included descriptions unsupported')
                if any(child.tag!='reg' for child in node): raise ProtocolError('Unsupported inline feature construct')
                registers.extend(node.findall('reg'))
            elif node.tag=='bounded-include':
                if included or registers or node.attrib!={'href':'i386-32bit.xml'} or list(node) or (node.text or '').strip():
                    raise ProtocolError('Duplicate/mixed/nested include')
                included=True
                raw=self._read_annex('i386-32bit.xml',budget)
                if len(raw)!=7372 or hashlib.sha256(raw).hexdigest()!='79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a':
                    raise ProtocolError('Feature annex differs from pinned source contract')
                feature=self._parse_description(raw)
                if feature.tag!='feature' or feature.attrib!={'name':'org.gnu.gdb.i386.core'}:
                    raise ProtocolError('Unsupported feature root')
                # Exact hash binds the non-register flag/vector/union definitions.
                registers.extend(feature.findall('reg'))
            else: raise ProtocolError('Unsupported target element')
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
    def _read_annex(self,name,budget):
        # Two documents and one include level only. No filename/URL transport.
        if name not in ['target.xml','i386-32bit.xml']: raise ProtocolError('Annex forbidden')
        budget['documents']+=1
        if budget['documents']>2: raise ProtocolError('Annex document limit')
        raw=bytearray()
        while budget['chunks']<self.limits.chunks:
            amount=min(self.packet_size-1,1024,self.limits.xml-budget['bytes'])
            if amount<=0: raise ProtocolError('Aggregate XML byte limit')
            budget['chunks']+=1
            chunk=self._exchange(f'qXfer:features:read:{name}:{len(raw):x},{amount:x}'.encode())
            if not chunk or chunk[:1] not in [b'm',b'l'] or len(chunk)-1>amount:
                raise ProtocolError('Malformed target description chunk')
            raw.extend(chunk[1:]);budget['bytes']+=len(chunk)-1
            if chunk[:1]==b'l': return bytes(raw)
            if len(chunk)==1: raise ProtocolError('Non-progressing XML transfer')
        raise ProtocolError('Aggregate XML chunk limit')
    def _parse_description(self,raw):
        # Never resolve a DTD or entity. Remove only this inert source-known preamble.
        if len(raw)>self.limits.xml: raise ProtocolError('XML byte limit')
        if b'&' in raw: raise ProtocolError('Entity references forbidden')
        pinned_annex=(len(raw)==7372 and hashlib.sha256(raw).hexdigest()=='79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a')
        if b'<!--' in raw and not pinned_annex:
            raise ProtocolError('Comments outside exact pinned annex unsupported')
        cleaned=(re.sub(rb'<!--(?:(?!-->).)*-->',b'',raw,flags=re.S) if pinned_annex else raw).lstrip()
        preamble=b'<?xml version="1.0"?>'
        doctype=b'<!DOCTYPE target SYSTEM "gdb-target.dtd">'
        if cleaned.startswith(preamble): cleaned=cleaned[len(preamble):].lstrip()
        if cleaned.startswith(doctype): cleaned=cleaned[len(doctype):].lstrip()
        if b'<!' in cleaned or b'<?' in cleaned: raise ProtocolError('Unknown declaration forbidden')
        known=b'<xi:include href="i386-32bit.xml"/>'
        if cleaned.count(known)>1: raise ProtocolError('Duplicate include')
        if b'<bounded-include' in cleaned: raise ProtocolError('Reserved internal marker')
        cleaned=cleaned.replace(known,b'<bounded-include href="i386-32bit.xml"/>')
        # No generic namespace repair: all other xi forms fail XML parsing/schema.
        try: return ET.fromstring(cleaned)
        except ET.ParseError as error: raise ProtocolError('Invalid target XML') from error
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
        raise ProtocolError('read_stop retired: outgoing ? is effectful on the pinned stub; parse received stop packets instead')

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
