"""Future-use Windows transport; importing never opens a socket or process.

No launcher, PID attachment, enumeration of processes, CLI, or debugger commands.
Only a retained subprocess.Popen from an independently authorized dedicated launch
is accepted. The caller must provide a trusted external approval/storage verifier.
The verifier is an authority boundary, NOT a boolean supplied by an end user: it
must independently check the approval transcript, fresh launch record, effective
configuration, final paths/non-aliasing and dedicated writable storage preparation.
The runtime controller verifies current user-message references under the
confirmation policy. Standalone Python cannot authenticate that conversation;
the required verifier is trusted application code, not an untrusted extension.
No actual runtime approval or prepared-storage evidence is supplied here.

Threat model: accidental attachment on a non-malicious Windows host. TCP table
snapshots and connect are NOT atomic; endpoint replacement between checks remains
a TOCTOU risk. Post-connect checks prevent packets after detected replacement but
cannot undo the connection's pause side effect. A malicious host is out of scope.
Deadlines are cooperative: validation time is subtracted before socket I/O, but
synchronous Win32 queries and executable reads cannot be forcibly preempted here.
Opening xemu RSP pauses it. Closing is transport-only and does not restore it.
No ?, D, interrupt, shutdown, monitor or generic debugger access. After exact discovery, only the fixed entry Z1/c/g/whitelist/z1 sequence is admitted.
"""
from dataclasses import dataclass
import hashlib
import math
import re
import threading
import time

from discovery_adapter import (DiscoveryError, OwnerAttestation, EXE_SHA256,
                               _validate_scope)


@dataclass(frozen=True)
class PreparationProof:
    """Result of a trusted external verifier, never constructed by this backend.

    References must identify auditable external records, not self-assertion. The
    verifier must compare retained Popen object identity with its own launch record
    and reject every existing-user instance, even if all other fields match.
    """
    instance: object
    evidence_sha256: str
    approval_record: str
    dedicated_launch_record: str
    storage_record: str
    observed_unix_ns: int
    provenance: str
    fresh_dedicated_launch: bool
    existing_user_instance: bool
    final_paths_and_storage_verified: bool


@dataclass(frozen=True)
class TcpRow:
    state: int  # MIB_TCP_STATE_LISTEN=2, ESTAB=5
    local_ip: str
    local_port: int
    remote_ip: str
    remote_port: int
    pid: int


# Retain strong references for this interpreter's lifetime, including failed
# claims. New brokers/attempts cannot reuse a Popen object. This is intentionally
# not persisted across interpreter restarts (Popen handles are not transferable).
_CLAIM_LOCK = threading.Lock()
_CLAIMED = []


def _timeout(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= 5:
        raise DiscoveryError('Bounded positive I/O timeout required')
    return value


class _WindowsAPI:
    """Loaded lazily on explicit runtime construction, never on module import."""
    def __init__(self):
        import os
        if os.name != 'nt':
            raise DiscoveryError('Windows required')
        import ctypes as c
        from ctypes import wintypes as w
        import socket
        import subprocess
        self.c, self.w, self.socket, self.popen_type = c, w, socket, subprocess.Popen
        self.kernel = c.WinDLL('kernel32', use_last_error=True)
        self.ip = c.WinDLL('iphlpapi', use_last_error=True)
        self.kernel.GetProcessId.argtypes = [w.HANDLE]
        self.kernel.GetProcessId.restype = w.DWORD
        self.kernel.GetProcessTimes.argtypes = [w.HANDLE] + [c.POINTER(w.FILETIME)] * 4
        self.kernel.GetProcessTimes.restype = w.BOOL
        self.kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD)]
        self.kernel.QueryFullProcessImageNameW.restype = w.BOOL
        self.kernel.GetExitCodeProcess.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
        self.kernel.GetExitCodeProcess.restype = w.BOOL
        self.kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
        self.kernel.WaitForSingleObject.restype = w.DWORD
        self.ip.GetExtendedTcpTable.argtypes = [c.c_void_p, c.POINTER(w.DWORD), w.BOOL,
                                              w.ULONG, c.c_int, w.ULONG]
        self.ip.GetExtendedTcpTable.restype = w.DWORD

    def is_retained_popen(self, process):
        return type(process) is self.popen_type and getattr(process, '_handle', None) is not None

    def process_identity(self, process):
        # Never OpenProcess(pid): all queries use the original retained handle.
        c, w = self.c, self.w
        handle = w.HANDLE(int(process._handle))
        pid = self.kernel.GetProcessId(handle)
        times = [w.FILETIME() for _ in range(4)]
        code = w.DWORD()
        path = c.create_unicode_buffer(32768)
        count = w.DWORD(len(path))
        if (not pid or not self.kernel.GetProcessTimes(handle, *[c.byref(x) for x in times])
                or not self.kernel.GetExitCodeProcess(handle, c.byref(code))
                or code.value != 259 or self.kernel.WaitForSingleObject(handle, 0) != 258
                or not self.kernel.QueryFullProcessImageNameW(handle, 0, path, c.byref(count))):
            raise DiscoveryError('Retained process handle unavailable or no longer running')
        created = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        return pid, created, path.value

    def executable_sha256(self, path):
        # Only the executable, never game/ISO/HDD/EEPROM. Verifier is responsible
        # for final-path identity and no replacement/aliasing of prepared files.
        digest = hashlib.sha256()
        with open(path, 'rb') as source:
            import os
            if os.fstat(source.fileno()).st_size != 22_258_780:
                raise DiscoveryError('Pinned executable size mismatch')
            total = 0
            while True:
                block = source.read(1024 * 1024)
                if not block:
                    if total != 22_258_780:
                        raise DiscoveryError('Executable changed size during hashing')
                    return digest.hexdigest()
                total += len(block)
                if total > 22_258_780:
                    raise DiscoveryError('Executable grew during bounded hashing')
                digest.update(block)

    def tcp_rows(self):
        c, w = self.c, self.w
        class Row(c.Structure):
            _fields_ = [(name, w.DWORD) for name in
                        ('state', 'local_addr', 'local_port', 'remote_addr', 'remote_port', 'pid')]
        size = w.DWORD()
        # TCP_TABLE_OWNER_PID_ALL=5, AF_INET=2; these are actual IP Helper APIs.
        result = self.ip.GetExtendedTcpTable(None, c.byref(size), False, 2, 5, 0)
        if result != 122 or not 4 <= size.value <= 16 * 1024 * 1024:
            raise DiscoveryError('TCP owner table sizing failed')
        buffer = c.create_string_buffer(size.value)
        result = self.ip.GetExtendedTcpTable(buffer, c.byref(size), False, 2, 5, 0)
        # Fail closed if the table grows; no discovery/reconnect retry loop.
        if result:
            raise DiscoveryError('TCP owner table changed or unavailable')
        if not 4 <= size.value <= len(buffer):
            raise DiscoveryError('Invalid returned TCP owner table size')
        count = w.DWORD.from_buffer(buffer).value
        if 4 + count * c.sizeof(Row) > size.value:
            raise DiscoveryError('Malformed TCP owner table')
        rows = []
        for index in range(count):
            raw = Row.from_buffer(buffer, 4 + index * c.sizeof(Row))
            address = lambda value: self.socket.inet_ntoa(value.to_bytes(4, 'little'))
            port = lambda value: self.socket.ntohs(value & 0xffff)
            rows.append(TcpRow(raw.state, address(raw.local_addr), port(raw.local_port),
                               address(raw.remote_addr), port(raw.remote_port), raw.pid))
        return rows

    def new_socket(self):
        return self.socket.socket(self.socket.AF_INET, self.socket.SOCK_STREAM,
                                  self.socket.IPPROTO_TCP)


class WindowsOwnedBroker:
    """One retained Popen, one explicit approved scope, at most one connect.

    verify_preparation(process, evidence, digest) must return PreparationProof.
    No default/fabricated approval exists here. The required verifier is trusted
    controller code. Injected OS/process/socket/clock dependencies ALWAYS yield
    fixture provenance; the verifier alone is not a simulated runtime dependency.
    """
    def __init__(self, process, verify_preparation, *, fixture_api=None,
                 fixture_clock=None, fixture_monotonic=None):
        if not callable(verify_preparation):
            raise DiscoveryError('Independent approval/storage verifier required')
        self._fixture = any(value is not None for value in
                            (fixture_api, fixture_clock, fixture_monotonic))
        self._api = fixture_api if fixture_api is not None else _WindowsAPI()
        self._clock = fixture_clock if fixture_clock is not None else time.time_ns
        self._monotonic = fixture_monotonic if fixture_monotonic is not None else time.monotonic
        if not self._api.is_retained_popen(process):
            raise DiscoveryError('Exact retained launched subprocess.Popen required; no PID attach')
        self._process, self._verify = process, verify_preparation
        self._state, self._channel = 'new', None
        self._post_open_hashed = False
        self._evidence = self._digest = self._attestation = None

    @property
    def provenance(self):
        return 'fixture' if self._fixture else 'runtime'

    def _remaining(self, started, timeout):
        now = self._monotonic()
        if (type(started) not in (int, float) or type(now) not in (int, float)
                or not math.isfinite(started) or not math.isfinite(now)
                or now < started or now - started >= timeout):
            raise DiscoveryError('Cooperative transport deadline expired or invalid clock')
        return timeout - (now - started)

    def _identity(self, *, hash_executable=False):
        instance = self._evidence.instance
        argv = getattr(self._process, 'args', None)
        expected = [instance.paths.executable, '-config_path', instance.paths.config,
                    '-gdb', f'tcp:{instance.host}:{instance.port}', '-accel', 'tcg', '-S']
        if type(argv) not in (list, tuple) or list(argv) != expected:
            raise DiscoveryError('Retained launch argv must bind exact dedicated config and endpoint')
        pid, created, path = self._api.process_identity(self._process)
        if (pid != instance.pid or pid != self._process.pid
                or created != instance.started_filetime
                or path.casefold() != instance.paths.executable.casefold()):
            raise DiscoveryError('Retained process/executable identity mismatch')
        # Hash establishes on-disk image identity, not loaded-memory integrity.
        if hash_executable and self._api.executable_sha256(path) != EXE_SHA256:
            raise DiscoveryError('Pinned executable hash mismatch')

    def _authority(self):
        before = self._clock()
        if _validate_scope(self._evidence, before) != self._digest:
            raise DiscoveryError('Scope digest mismatch')
        proof = self._verify(self._process, self._evidence, self._digest)
        # A real verifier stamps its observation during the callback, after
        # `before`. Validate against completion time without resetting any budget.
        now = self._clock()
        if type(now) is not int or now < before:
            raise DiscoveryError('Invalid or reversed authority observation clock')
        if _validate_scope(self._evidence, now) != self._digest:
            raise DiscoveryError('Scope expired or changed during authority verification')
        if (type(proof) is not PreparationProof or proof.instance != self._evidence.instance
                or proof.evidence_sha256 != self._digest
                or any(type(ref) is not str or not ref.strip() for ref in
                       (proof.approval_record, proof.dedicated_launch_record, proof.storage_record))
                or type(proof.observed_unix_ns) is not int
                or not 0 <= now - proof.observed_unix_ns <= 2_000_000_000
                or proof.provenance not in ('fixture', 'runtime')
                or (not self._fixture and proof.provenance != 'runtime')
                or proof.fresh_dedicated_launch is not True
                or proof.existing_user_instance is not False
                or proof.final_paths_and_storage_verified is not True):
            raise DiscoveryError('Independent fresh launch, approval and storage proof required')
        return 'fixture' if self._fixture else 'runtime'

    def _listener(self, *, established_tuple=None):
        instance = self._evidence.instance
        table = self._api.tcp_rows()
        rows = [row for row in table
                if row.state == 2 and row.local_port == instance.port
                and row.local_ip in ('0.0.0.0', instance.host)]
        if (len(rows) != 1 or rows[0].local_ip != instance.host
                or rows[0].pid != instance.pid):
            raise DiscoveryError('Exclusive exact loopback listener ownership not established')
        active = [row for row in table if row.state != 2
                  and row.local_port == instance.port and row.local_ip == instance.host]
        if established_tuple is None:
            if active:
                raise DiscoveryError('Owned endpoint already has an active connection')
        elif (len(active) != 1 or active[0].state != 5 or active[0].pid != instance.pid
              or (active[0].remote_ip, active[0].remote_port) != established_tuple):
            raise DiscoveryError('Competing or uncertain connection at owned endpoint')

    def _attest(self, *, hash_executable=False):
        provenance = self._authority()
        self._identity(hash_executable=hash_executable)
        # Hashing can take time; never stamp stale scope as a fresh observation.
        if _validate_scope(self._evidence, self._clock()) != self._digest:
            raise DiscoveryError('Scope changed during identity verification')
        return OwnerAttestation(self._evidence.instance, self._digest, self._clock(),
                                provenance, True, True)

    def claim(self, evidence, digest):
        with _CLAIM_LOCK:
            if self._state != 'new' or any(p is self._process for p in _CLAIMED):
                raise DiscoveryError('Retained launch already consumed; no replay')
            _CLAIMED.append(self._process)
            self._state = 'claimed'
        self._evidence, self._digest = evidence, digest
        try:
            attestation = self._attest(hash_executable=True)
            self._listener()
            self._attestation = attestation
            return attestation
        except BaseException:
            self._state = 'failed'
            raise

    def open_owned(self, attestation, timeout):
        _timeout(timeout)
        started = self._monotonic()
        if self._state != 'claimed' or attestation is not self._attestation:
            raise DiscoveryError('Exact one-shot claim required')
        self._state = 'opening'
        sock = None
        try:
            if type(self._api) is _WindowsAPI and self._fixture:
                raise DiscoveryError('Simulated clock cannot authorize a real connection')
            self._attest(hash_executable=True)
            self._listener()
            self._identity()  # Last retained-handle check immediately before connect.
            _validate_scope(self._evidence, self._clock())
            self._remaining(started, timeout)
            sock = self._api.new_socket()
            sock.settimeout(self._remaining(started, timeout))
            instance = self._evidence.instance
            sock.connect((instance.host, instance.port))  # Exactly once, no retries.
            self._channel = _OwnedChannel(self, sock)
            self._state = 'open'
            self.revalidate(self._channel)  # No packets before this check.
            self._remaining(started, timeout)
            return self._channel
        except BaseException as original:
            self._state = 'failed'
            if sock is not None:
                try:
                    sock.close()  # No shutdown or cleanup RSP.
                except BaseException as close_error:
                    failure = DiscoveryError('Open failed; transport close outcome uncertain')
                    failure.close_error = close_error
                    raise failure from original
            raise

    def revalidate(self, channel):
        if self._state != 'open' or channel is not self._channel or channel._closed:
            raise DiscoveryError('Exact open owned channel required')
        try:
            instance = self._evidence.instance
            peer, local = channel._sock.getpeername(), channel._sock.getsockname()
            if (peer != (instance.host, instance.port) or len(local) != 2
                    or local[0] != instance.host or not 1 <= local[1] <= 65535):
                raise DiscoveryError('Connected socket tuple mismatch')
            rows = self._api.tcp_rows()
            matching = [row for row in rows if row.state == 5
                        and (row.local_ip, row.local_port) == peer
                        and (row.remote_ip, row.remote_port) == local]
            if len(matching) != 1 or matching[0].pid != instance.pid:
                raise DiscoveryError('Server-side established owner mismatch')
            self._listener(established_tuple=local)
            result = self._attest(hash_executable=not self._post_open_hashed)
            self._post_open_hashed = True
            return result
        except BaseException:
            self._state = 'failed'
            raise


class _OwnedChannel:
    def __init__(self, broker, sock):
        self._broker, self._sock, self._closed = broker, sock, False
        self._pending = b''
        self._supported_started = False
        self._entry_commands = None
        self._entry_cursor = 0
        self._ack_budget = 0
        self._en_probe = None
        self._en_cursor = 0
        self._en_control = False
        self._en_inbound = b''
        self._en_received = 0

    def arm_entry(self, metadata):
        # Same live owned channel, no reconnect. Hash actual received XML again.
        from entry_probe import dependencies
        adapter, _, validator = dependencies()
        if (self._entry_commands is not None or self._pending or self._closed
                or not self._supported_started or metadata['register_bytes'] != 344
                or metadata['register_count'] != 50
                or metadata['target_xml_raw'] != adapter.TARGET_XML
                or hashlib.sha256(metadata['i386_32bit_xml_raw']).hexdigest() != adapter.ANNEX_SHA256):
            raise DiscoveryError('Exact completed discovery required to arm entry sequence')
        self._broker.revalidate(self)
        reads=validator.load_manifest()['identity_stage']['reads']
        self._entry_commands=[b'vCont?',b'qqemu.PhyMemMode',b'Z1,1d8cb0,1',b'c',b'g']
        self._entry_commands += [f"m{int(r['address'],16):x},{r['size']:x}".encode() for r in reads]
        self._entry_commands += [b'z1,1d8cb0,1',b'm1d8cb0,18']

    def arm_en(self, entry, entry_result, probe):
        from entry_probe import EntryProbe
        from probe import Probe
        if (type(entry) is not EntryProbe or type(probe) is not Probe
                or entry.channel.channel is not self or probe.channel is not self
                or not entry.continuation_ready or entry.phase != 'complete'
                or entry.ledger != 'cleared_acknowledged' or entry.wire.buffer
                or entry_result.get('status') != 'SYNTHETIC_ENTRY_SEQUENCE_PASS'
                or entry_result.get('transport_close') != 'retained_same_channel_for_en'
                or self._closed or self._pending or self._ack_budget
                or self._entry_cursor != len(self._entry_commands or [])
                or self._en_probe is not None or probe.used
                or probe.launch_deadline != entry.launch_deadline
                or probe.annex != entry.retained_annex):
            raise DiscoveryError('Exact successful owned entry continuation required')
        self._broker.revalidate(self)
        self._en_probe = probe
        probe.vcpu = entry.vcpu
        entry.continuation_ready = False  # consume the only transfer

    def _admit_en(self, payload):
        probe=self._en_probe
        if (not probe.used or probe.state not in ('stopped','control_uncertain')
                or len(probe.commands) != self._en_cursor+1
                or probe.commands[-1].encode('ascii') != payload):
            raise DiscoveryError('Only next command from bound finite EN protocol permitted')
        fixed={b'g',b'qqemu.PhyMemMode',b'qqemu.sstep',b'c',b's',
               b'Z1,1f5592,1',b'z1,1f5592,1',b'Z1,1947e9,1',b'z1,1947e9,1',
               b'Z1,1947bf,1',b'z1,1947bf,1',
               b'Z1,1a163e,1',b'z1,1a163e,1',b'Z1,1a1643,1',b'z1,1a1643,1',
               b'Z1,1833fd,1',b'z1,1833fd,1',b'Z1,1f28d5,1',b'z1,1f28d5,1'}
        if payload not in fixed:
            m=re.fullmatch(rb'm([0-9a-f]{1,8}),([0-9a-f]{1,2})',payload)
            if not m or not probe.reads: raise DiscoveryError('EN command outside bounds')
            address,size=int(m[1],16),int(m[2],16)
            read=probe.reads[-1]
            if (not 1<=size<=16 or address+size>0x100000000
                    or read['address']!=address or read['size']!=size
                    or probe.memory_bytes>32768):
                raise DiscoveryError('EN read outside bounded current provenance')
        if (len(probe.events)>578 or probe.hits>80 or probe.txd_hits>32 or self._en_cursor>=12000
                or probe.frame_calls>24 or probe.drain_hits>72 or probe.teardown_hits>32):
            raise DiscoveryError('Finite EN budget exceeded')
        probe.remaining()
        self._en_control=payload in (b'c',b's')
        if self._en_control != (probe.state=='control_uncertain'):
            raise DiscoveryError('EN control state mismatch')
        self._en_cursor += 1

    def _admit_outbound(self, data):
        if type(data) is not bytes or not 1 <= len(data) <= 256:
            raise DiscoveryError('Bounded discovery bytes required')
        if self._pending:
            if data != self._pending:
                raise DiscoveryError('Partial send requires exact remaining permitted suffix')
            return
        if self._en_probe is not None and self._en_inbound:
            raise DiscoveryError('Trailing EN response bytes; no next send')
        if data == b'+':
            if self._ack_budget != 1: raise DiscoveryError('No response ACK outstanding')
            self._ack_budget = 0
            self._pending = data
            return
        match = re.fullmatch(rb'\$([\x20-\x7e]+)#([0-9a-fA-F]{2})', data)
        if not match or (sum(match[1]) & 255) != int(match[2], 16):
            raise DiscoveryError('Complete checksummed ASCII discovery frame required')
        payload = match[1]
        if self._ack_budget: raise DiscoveryError('Previous response unacknowledged')
        if self._en_probe is not None:
            self._admit_en(payload)
            self._ack_budget=1
            self._pending=data
            return
        if self._entry_commands is not None:
            if self._entry_cursor >= len(self._entry_commands) or payload != self._entry_commands[self._entry_cursor]:
                raise DiscoveryError('Only next fixed entry command permitted')
            self._entry_cursor += 1  # consume before even a partial socket write
            self._ack_budget = 1
            self._pending = data
            return
        if payload == b'qSupported:qXfer:features:read+':
            if self._supported_started:
                raise DiscoveryError('qSupported may be sent only once')
            self._supported_started = True
        else:
            query = re.fullmatch(
                rb'qXfer:features:read:(?:target\.xml|i386-32bit\.xml):([0-9a-f]{1,5}),([0-9a-f]{1,4})',
                payload)
            if (not self._supported_started or not query
                    or int(query[1], 16) > 32768 or not 1 <= int(query[2], 16) <= 1024):
                raise DiscoveryError('Only bounded first-discovery XML queries permitted')
        self._ack_budget = 1
        self._pending = data

    def send(self, data, timeout):
        try:
            _timeout(timeout)
            started = self._broker._monotonic()
            self._broker.revalidate(self)
            self._admit_outbound(data)
            self._sock.settimeout(self._broker._remaining(started, timeout))
            written = self._sock.send(data)
            self._broker._remaining(started, timeout)
            if type(written) is not int or not 1 <= written <= len(data):
                raise DiscoveryError('Send EOF or invalid partial-send count')
            self._pending = data[written:]
            return written
        except BaseException:
            self._broker._state = 'failed'
            raise

    def recv(self, cap, timeout):
        try:
            if self._en_probe is not None and self._en_control:
                if type(timeout) not in (int,float) or not math.isfinite(timeout) or not 0 < timeout <= 65.:
                    raise DiscoveryError('Bounded EN natural-stop receive required')
            elif self._entry_commands is not None and self._entry_cursor == 4:
                if type(timeout) not in (int,float) or not math.isfinite(timeout) or not 0 < timeout <= 60:
                    raise DiscoveryError('Bounded natural-stop receive required')
            else:
                _timeout(timeout)
            started = self._broker._monotonic()
            if type(cap) is not int or not 1 <= cap <= 4096 or self._pending:
                raise DiscoveryError('Bounded receive after complete send required')
            # EN frames are read in bounded chunks on this same socket. Each
            # actual socket read and every send revalidates retained ownership.
            # Serving already received bytes needs only the same deadline. A send
            # with trailing buffered bytes is forbidden, including response ACKs.
            if self._en_probe is not None and self._en_inbound:
                self._en_probe.remaining()
                data=self._en_inbound[:cap];self._en_inbound=self._en_inbound[cap:]
                self._broker._remaining(started,timeout)
                return data
            self._broker.revalidate(self)
            self._sock.settimeout(self._broker._remaining(started, timeout))
            requested=cap
            if self._en_probe is not None:
                requested=min(4096,524288-self._en_received)
                if requested<=0:raise DiscoveryError('EN actual inbound byte budget')
            data = self._sock.recv(requested)
            self._broker._remaining(started, timeout)
            if type(data) is not bytes or not 1 <= len(data) <= requested:
                raise DiscoveryError('Receive EOF or invalid receive contract')
            if self._en_probe is not None:
                self._en_received+=len(data)
                self._en_inbound=data[cap:]
                return data[:cap]
            return data
        except BaseException:
            self._broker._state = 'failed'
            raise

    def close(self, timeout):
        _timeout(timeout)
        if not self._closed:
            self._closed = True
            self._broker._state = 'closed'
            self._sock.close()
