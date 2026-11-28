"""Finite entry identity protocol. No socket, process, live CLI or launch authority.
The injected byte channel must be owned by a separately reviewed controller.
Current tests are synthetic. A separate owner_controller supplies future runtime integration; no activation is included.
"""
from pathlib import Path
import hashlib, json, math, re, sys, types, time
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parent
ENTRY = 0x1d8cb0
MANIFEST_SHA = '71a64c1a80eab150cc63dc8b4961d330db04f59a39baca2eb8477cf27698693e'
ISO_SHA = '36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4'
XBE_SHA = '1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'

def load_pinned(relative, digest, name):
    path = ROOT.parent / relative
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Dependency pin mismatch: ' + relative)
    module = types.ModuleType(name); module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module

def dependencies():
    adapter = load_pinned('ending_rsp_discovery_adapter_002/discovery_adapter.py',
        '9faaf5728170e8f377826c8d7c3f5780009c5312663d1d1eb451193d7be2ef98', '_entry_pinned_discovery')
    validator = load_pinned('guest_xbe_identity_manifest_001/validate_capture.py',
        'ae5440e73663028b0e5f80ff75cccff291666935824c2d6d85ddea0f343a00c0', '_entry_pinned_identity')
    return adapter, adapter._load_frozen(), validator

class _TimedChannel:
    """Enforce each supplied timeout even for an incorrect injected channel."""
    def __init__(self, channel, clock):self.channel,self.clock=channel,clock
    def __getattr__(self,name):return getattr(self.channel,name)
    def _call(self,name,args,timeout):
        before=self.clock()
        result=getattr(self.channel,name)(*args,timeout)
        after=self.clock()
        if after-before>=timeout:raise TimeoutError(name+' exceeded its supplied timeout')
        return result
    def send(self,data,timeout):return self._call('send',(data,),timeout)
    def recv(self,cap,timeout):return self._call('recv',(cap,),timeout)
    def close(self,timeout):
        # A broken clock must never suppress transport cleanup.
        return self.channel.close(timeout)

class EntryProbe:
    """One consumed channel, fixed command sequence, no recovery or second run.

    Close is attempted unless a successful explicitly requested same-channel continuation is retained. The controller MUST subsequently verify termination
    using its original retained process handle, even after success or close failure.
    This class cannot attest ownership or perform process cleanup.
    """
    def __init__(self, channel, *, clock=time.monotonic, launch_deadline=None, continue_owned=False):
        self.continue_owned = continue_owned
        self.retained_annex = None
        self.continuation_ready = False
        self.clock = clock
        self.launch_deadline = launch_deadline
        self.channel = _TimedChannel(channel,self._time)
        self.used = False
        self.phase = 'new'
        self.ledger = 'absent'
        self.commands = []
        self.sent_phases = set()
        self.capture = None
        self.eip = None
        self.vcpu = None
        self.wire = None

    def _time(self):
        now = self.clock()
        if type(now) not in (int, float) or not math.isfinite(now):
            raise ValueError('Invalid monotonic time')
        if hasattr(self, 'last_time') and now < self.last_time:
            raise ValueError('Clock reversed')
        self.last_time = now
        return now

    def _remaining(self):
        remaining = self.deadline - self._time()
        if remaining <= 0:
            raise TimeoutError('Entry probe total deadline')
        return min(2.0, remaining)

    def _request(self, expected, command):
        # Internal exact phase capability, never accepts arbitrary address/command.
        allowed={'capability':b'vCont?','virtual':b'qqemu.PhyMemMode',
            'insert':b'Z1,1d8cb0,1','continue_uncertain':b'c','stopped_eip':b'g',
            'remove':b'z1,1d8cb0,1','post_remove_entry':b'm1d8cb0,18'}
        for i,r in enumerate(self.reads):
            allowed[f'identity_{i}']=f"m{int(r['address'],16):x},{r['size']:x}".encode()
        if self.phase != expected or allowed.get(expected)!=command or expected in self.sent_phases:
            raise ValueError('Out-of-order, duplicate or forbidden command')
        self._remaining()  # Never begin another command after the cleanup reserve starts.
        self.sent_phases.add(expected)
        self.commands.append(command.decode('ascii'))
        self.wire._send(self.frozen.frame(command))
        if self.wire._byte() != ord('+'):
            raise ValueError('Missing command ACK; no retransmission')

    def _response(self):
        if self.wire._byte() != ord('$'):
            raise ValueError('Expected response frame')
        raw = bytearray()
        while True:
            value = self.wire._byte()
            if value == ord('#'): break
            if value == ord('$') or len(raw) >= self.wire.packet_size:
                raise ValueError('Invalid or oversized response')
            raw.append(value)
        checksum = bytes([self.wire._byte(), self.wire._byte()])
        if not re.fullmatch(rb'[0-9a-fA-F]{2}', checksum) or int(checksum,16) != sum(raw) & 255:
            raise ValueError('Bad response checksum')
        result = self.frozen.decode_payload(bytes(raw), self.wire.packet_size)
        if self.wire.buffer:
            raise ValueError('Unexpected trailing response')
        self.wire._send(b'+')
        return result

    def _query(self, phase, command):
        self._request(phase, command)
        return self._response()

    def _memory(self, index):
        r = self.reads[index]
        command = f"m{int(r['address'],16):x},{r['size']:x}".encode()
        reply = self._query(self.phase, command)
        if not re.fullmatch(rb'[0-9a-fA-F]{%d}' % (r['size']*2), reply):
            raise ValueError('Missing or malformed whitelisted bytes')
        return reply.decode().lower()

    def run(self):
        if self.used: raise ValueError('Attempt consumed; no reconnect or replay')
        self.used = True
        result = {'status':'UNRESOLVED', 'provenance':'synthetic',
            'runtime_integrated':False, 'guest_thread_identity':None,
            'whole_xbe_or_iso_identity_proven':False,
            'owned_process_cleanup_required':True}
        try:
            started=self._time()
            if self.launch_deadline is not None and (type(self.launch_deadline) not in (int,float) or not math.isfinite(self.launch_deadline)):
                raise ValueError('Invalid absolute launch deadline')
            self.deadline=min(started+65.0,self.launch_deadline-10.0) if self.launch_deadline is not None else started+65.0
            self._remaining()
            self.adapter, self.frozen, self.validator = dependencies()
            manifest = self.validator.load_manifest()
            self.reads = manifest['identity_stage']['reads']
            if len(self.reads)!=7 or sum(r['size'] for r in self.reads)!=96:
                raise ValueError('Manifest shape')
            self._remaining()  # Dependency/manifest work consumes the same budget.
            self.phase = 'discovery'
            self.wire = self.adapter._DiscoveryWire(self.channel,self.frozen,
                self.adapter.Limits(), self._time, min(self.deadline,self._time()+15.0))
            metadata = self.wire.discover()
            self.retained_annex = metadata['i386_32bit_xml_raw']
            if hasattr(self.channel,'arm_entry'):self.channel.arm_entry(metadata)
            # Actual discovery XML, not a presumed EIP offset or fixture metadata.
            annex = ET.fromstring(metadata['i386_32bit_xml_raw'])
            offset=0; eip_offset=None
            for r in annex.findall('reg'):
                width=int(r.attrib['bitsize'])//8
                if r.attrib['name']=='eip':
                    if width!=4: raise ValueError('EIP width')
                    eip_offset=offset
                offset+=width
            if offset!=344 or eip_offset is None: raise ValueError('Register layout')
            result['discovery']={'annex_sha256':hashlib.sha256(metadata['i386_32bit_xml_raw']).hexdigest(),
                'register_bytes':344,'register_count':50,'eip_offset':eip_offset}
            self.wire._remaining = self._remaining
            self.phase = 'capability'
            if self._query('capability',b'vCont?')!=b'vCont;c;C;s;S':
                raise ValueError('Unexpected vCont capability')
            self.phase = 'virtual'
            if self._query('virtual',b'qqemu.PhyMemMode')!=b'0':
                raise ValueError('Virtual address mode not established')
            self.phase = 'insert'; self.ledger = 'insertion_uncertain'
            if self._query('insert',b'Z1,1d8cb0,1')!=b'OK':
                raise ValueError('Insertion not acknowledged OK')
            self.ledger = 'installed'
            self.phase = 'continue_uncertain'
            # c is ACK then one deferred stop, never an OK exchange.
            self._request('continue_uncertain',b'c')
            self.phase = 'running'
            stop_deadline=min(self.deadline,self._time()+60.0)
            def natural_remaining():
                left=stop_deadline-self._time()
                if left<=0: raise TimeoutError('Natural stop deadline')
                return min(2.0,left)
            # The only long operation is receive while waiting for this natural stop.
            # No heartbeat, query, ACK, interrupt, reconnect or resend on timeout.
            original_byte=self.wire._byte
            def stop_byte():
                natural_remaining()
                if not self.wire.buffer:
                    left=stop_deadline-self._time()
                    if left<=0: raise TimeoutError('Natural stop deadline')
                    cap=min(4096,self.wire.limits.total_wire_bytes-self.wire.received)
                    if cap<=0: raise ValueError('Wire byte budget')
                    data=self.channel.recv(cap,left)
                    natural_remaining()
                    if type(data) is not bytes or not 1<=len(data)<=cap:
                        raise ValueError('Stop receive EOF/contract')
                    self.wire.received+=len(data);self.wire.buffer.extend(data)
                return original_byte()
            self.wire._byte=stop_byte
            stop=self._response()
            natural_remaining()
            self.wire._byte=original_byte
            self.wire._remaining=self._remaining
            parsed=self.frozen.parse_stop(stop)
            if not re.fullmatch(rb'T05thread:(?:p[0-9a-fA-F]+\.)?[0-9a-fA-F]+;',stop):
                raise ValueError('Not the one expected natural T05 shape')
            self.vcpu=parsed['opaque_fields']['thread']
            self.phase='stopped_eip'
            raw=self._query('stopped_eip',b'g')
            if not re.fullmatch(rb'[0-9a-fA-F]{688}',raw): raise ValueError('g must be exactly 344 bytes')
            self.eip=int.from_bytes(bytes.fromhex(raw[eip_offset*2:eip_offset*2+8].decode()),'little')
            del raw  # Retain only EIP, never the other 340 register bytes.
            if self.eip!=ENTRY: raise ValueError('Unexpected EIP; no repair/resume')
            self.capture={'schema_version':1,'manifest_sha256':MANIFEST_SHA,
                'provenance':'synthetic','address_space':'guest_virtual_current_stopped_cpu',
                'stopped_context_token':'synthetic-entry-epoch-1','reads':[]}
            for i,r in enumerate(self.reads):
                self.phase=f'identity_{i}'
                value=self._memory(i)
                if value!=r['expected_hex']: raise ValueError('Identity mismatch: '+r['id'])
                self.capture['reads'].append({'id':r['id'],'address':r['address'],'data_hex':value})
            result['identity']=self.validator.validate(self.capture)
            self.phase='remove'; self.ledger='removal_uncertain'
            if self._query('remove',b'z1,1d8cb0,1')!=b'OK': raise ValueError('Removal not acknowledged OK')
            self.ledger='cleared_acknowledged'
            self.phase='post_remove_entry'
            if self._memory(0)!=self.capture['reads'][0]['data_hex']:
                raise ValueError('Entry sample changed after removal')
            self.phase='complete'
            result['status']='SYNTHETIC_ENTRY_SEQUENCE_PASS'
            result['sampled_code_unchanged']=True
            if self.wire.buffer: raise ValueError('Continuation requires empty wire buffer')
            self._remaining()
            self.continuation_ready = self.continue_owned
        except Exception as error:
            result['status']='UNRESOLVED'
            self.continuation_ready=False
            result['error']=type(error).__name__+': '+str(error)
            result['failed_phase']=self.phase
            self.phase='terminal_unresolved'
        finally:
            if not self.continuation_ready:
                try:
                    close_timeout=2.0
                    if self.launch_deadline is not None:
                        try:close_timeout=max(0.001,min(2.0,self.launch_deadline-8.0-self._time()))
                        except Exception:pass  # Clock failure never suppresses close.
                    try:before_close=self.clock()
                    except Exception:before_close=None
                    self.channel.close(close_timeout)
                    try:after_close=self.clock()
                    except Exception:after_close=None
                    if (type(before_close) not in (int,float) or type(after_close) not in (int,float)
                            or not math.isfinite(before_close) or not math.isfinite(after_close) or after_close<before_close
                            or after_close-before_close>=close_timeout
                            or (self.launch_deadline is not None and after_close>self.launch_deadline-8.0)):
                        raise TimeoutError('Transport close exceeded reserved launch budget')
                    result['transport_close']='acknowledged_by_channel'
                except Exception as error:
                    result['transport_close']='uncertain'
                    result['close_error']=str(error)
                    result['status']='UNRESOLVED'
            else:
                result['transport_close']='retained_same_channel_for_en'
            result.update(ledger=self.ledger,phase=self.phase,eip=self.eip,vcpu_token=self.vcpu,
                commands=list(self.commands),memory_budget_bytes=120)
        return result

if __name__=='__main__':
    raise SystemExit('FILE-ONLY protocol library. No runtime CLI or connector.')
