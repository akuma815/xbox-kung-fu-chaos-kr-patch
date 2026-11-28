"""Guarded first-discovery adapter. Import and normal CLI never connect.

Import is inert. Only an explicitly supplied trusted ownership broker can open
a channel. The concrete Windows binding is separately lazy. See FUTURE_PROCEDURE.md.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path, PureWindowsPath
import re
import sys
import time
import types

EXE_SHA256 = '7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7'
CLIENT_SHA256 = 'bf0aaf7222f499c3021baa1747ed23db79a6b167a2c6756faa52795e667a44de'
FREEZE_SHA256 = 'bd2953ffe273c20bb0319fd115fb022aede02a7216e46d5cf310fb9eacb4cef3'
ANNEX_SHA256 = '79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a'
TARGET_XML = (b'<?xml version="1.0"?><!DOCTYPE target SYSTEM "gdb-target.dtd">'
              b'<target><architecture>i386</architecture>'
              b'<xi:include href="i386-32bit.xml"/></target>')
DISCOVERY_SCOPE = ('open_owned_rsp_pauses_vm', 'qSupported_and_two_qXfer_documents',
                   'close_transport_without_detach_or_execution_restoration')


class DiscoveryError(Exception):
    """Attempt terminal. Any connection/VM outcome must be read from its events."""


@dataclass(frozen=True)
class DedicatedPaths:
    root: str
    executable: str
    config: str
    hdd: str
    eeprom: str
    iso: str
    bios: str
    bootrom: str
    log: str


@dataclass(frozen=True)
class OwnedInstance:
    launch_id: str
    pid: int
    started_filetime: int
    executable_sha256: str
    host: str
    port: int
    paths: DedicatedPaths


@dataclass(frozen=True)
class ScopeEvidence:
    """Internally issued admission ticket referencing independently verified scope.

    Ticket freshness is not user-consent expiry. A new owned launch can receive
    a fresh bound ticket under the same still-valid user-authorized task scope.
    """
    message_id: str
    transcript_sha256: str
    issued_unix_ns: int
    expires_unix_ns: int
    instance: OwnedInstance
    actions: tuple


@dataclass(frozen=True)
class OwnerAttestation:
    """Trusted broker must hold the exact fresh process and exclusive endpoint."""
    instance: OwnedInstance
    evidence_sha256: str
    observed_unix_ns: int
    provenance: str  # 'runtime' or 'fixture'; fixture results never become runtime.
    exclusive_fresh_instance: bool
    dedicated_storage_verified: bool


@dataclass(frozen=True)
class Limits:
    packet: int = 4096
    xml_bytes: int = 16384
    xml_chunks: int = 32
    total_wire_bytes: int = 65536
    io_seconds: float = 2.0
    total_seconds: float = 15.0

    def __post_init__(self):
        for name, low, high in [('packet', 688, 4096), ('xml_bytes', 7519, 32768),
                                ('xml_chunks', 2, 64), ('total_wire_bytes', 8192, 131072)]:
            value = getattr(self, name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError('Invalid bounded limit: ' + name)
        for name in ['io_seconds', 'total_seconds']:
            value = getattr(self, name)
            if type(value) not in [int, float] or not math.isfinite(value) or value <= 0:
                raise ValueError('Finite positive deadline required')
        if self.io_seconds > 5 or not self.io_seconds <= self.total_seconds <= 30:
            raise ValueError('Deadline exceeds conservative maximum')


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _hex(value, length):
    return type(value) is str and re.fullmatch('[0-9a-f]{' + str(length) + '}', value)


def _path(value):
    # Lexical checking only. The broker must prove final paths and non-aliasing.
    if type(value) is not str or not 3 <= len(value) <= 240:
        raise DiscoveryError('Explicit bounded Windows path required')
    p = PureWindowsPath(value)
    if (not p.is_absolute() or not re.fullmatch('[A-Za-z]:', p.drive)
            or '/' in value or any(c in value for c in '\x00*?<>|"')
            or ':' in value[2:] or '..' in value.split('\\')
            or any(part.endswith((' ', '.')) for part in p.parts[1:])
            or any(PureWindowsPath(part).is_reserved() for part in p.parts[1:])
            or str(p) != value):
        raise DiscoveryError('Canonical local drive path required')
    return p


def _validate_scope(evidence, now):
    if type(evidence) is not ScopeEvidence or type(now) is not int:
        raise DiscoveryError('Exact scope evidence and integer time required')
    if (type(evidence.message_id) is not str or not evidence.message_id.strip()
            or len(evidence.message_id) > 256 or not _hex(evidence.transcript_sha256, 64)
            or type(evidence.actions) is not tuple or evidence.actions != DISCOVERY_SCOPE):
        raise DiscoveryError('Explicit discovery/intervention admission ticket required')
    issued, expires = evidence.issued_unix_ns, evidence.expires_unix_ns
    if (type(issued) is not int or type(expires) is not int
            or not 0 < issued <= now < expires
            or expires - issued > 120_000_000_000 or now - issued > 60_000_000_000):
        raise DiscoveryError('Admission ticket expired, future-dated or older than 60 seconds')
    instance = evidence.instance
    if (type(instance) is not OwnedInstance or not _hex(instance.launch_id, 32)
            or type(instance.pid) is not int or not 1 <= instance.pid <= 0xffffffff
            or type(instance.started_filetime) is not int
            or not 0 < instance.started_filetime < 2**64
            or instance.executable_sha256 != EXE_SHA256
            or type(instance.host) is not str or instance.host != '127.0.0.1'
            or type(instance.port) is not int or not 1 <= instance.port <= 65535
            or type(instance.paths) is not DedicatedPaths):
        raise DiscoveryError('Exact owned pinned xemu identity and IPv4 loopback required')
    root = _path(instance.paths.root)
    if len(root.parts) < 3:
        raise DiscoveryError('A dedicated instance directory is required')
    seen = set()
    for name, value in asdict(instance.paths).items():
        if name == 'root':
            continue
        p = _path(value)
        if p == root or root not in p.parents or p in seen:
            raise DiscoveryError('Distinct dedicated paths must stay below the instance root')
        seen.add(p)
    return _hash(json.dumps(asdict(evidence), sort_keys=True, separators=(',', ':')).encode())


def _validate_attestation(attestation, evidence, digest, now, provenance=None):
    if (type(attestation) is not OwnerAttestation or attestation.instance != evidence.instance
            or attestation.evidence_sha256 != digest
            or type(attestation.observed_unix_ns) is not int
            or not 0 <= now - attestation.observed_unix_ns <= 2_000_000_000
            or attestation.provenance not in ['fixture', 'runtime']
            or (provenance is not None and attestation.provenance != provenance)
            or attestation.exclusive_fresh_instance is not True
            or attestation.dedicated_storage_verified is not True):
        raise DiscoveryError('Fresh exact owner/endpoint/storage attestation required')


def _load_frozen():
    # Explicit run-time authored-code reads only. Import/normal CLI do not call this.
    folder = Path(__file__).resolve().parent.parent / 'ending_diagnostic_client_003'
    source = (folder / 'diagnostic_client.py').read_bytes()
    manifest = (folder / 'PACKAGE_FREEZE.json').read_bytes()
    if _hash(source) != CLIENT_SHA256 or _hash(manifest) != FREEZE_SHA256:
        raise DiscoveryError('Frozen003 source/manifest pin mismatch')
    name = '_kfc_frozen003_discovery_validator'
    module = types.ModuleType(name)
    sys.modules[name] = module
    # Compile the already verified snapshot, not a second file read.
    exec(compile(source, str(folder / 'diagnostic_client.py'), 'exec'), module.__dict__)
    return module


class _DiscoveryWire:
    """Not a debugger. Only two internally sequenced discovery query forms exist."""
    def __init__(self, channel, frozen, limits, clock, deadline):
        self.channel, self.frozen, self.limits = channel, frozen, limits
        self.clock, self.deadline = clock, deadline
        self.buffer = bytearray()
        self.received = 0
        self.packet_size = limits.packet
        self.xml_total = 0
        self.chunk_total = 0

    def _remaining(self):
        now = self.clock()
        if type(now) not in [int, float] or not math.isfinite(now):
            raise DiscoveryError('Invalid monotonic clock')
        left = self.deadline - now
        if left <= 0:
            raise DiscoveryError('Total discovery deadline expired')
        return min(left, self.limits.io_seconds)

    def _send(self, data):
        pending = data
        while pending:
            written = self.channel.send(pending, self._remaining())
            self._remaining()
            if type(written) is not int or not 1 <= written <= len(pending):
                raise DiscoveryError('Partial-send contract/connection failure')
            pending = pending[written:]

    def _byte(self):
        if not self.buffer:
            cap = min(4096, self.limits.total_wire_bytes - self.received)
            if cap <= 0:
                raise DiscoveryError('Aggregate wire byte limit')
            data = self.channel.recv(cap, self._remaining())
            self._remaining()
            if type(data) is not bytes or not 1 <= len(data) <= cap:
                raise DiscoveryError('Receive contract violation or EOF')
            self.received += len(data)
            self.buffer.extend(data)
        self._remaining()
        value = self.buffer[0]
        del self.buffer[0]
        return value

    def _exchange(self, command):
        if not (command == b'qSupported:qXfer:features:read+' or re.fullmatch(
                rb'qXfer:features:read:(?:target\.xml|i386-32bit\.xml):[0-9a-f]+,[0-9a-f]+', command)):
            raise DiscoveryError('Only first-discovery packets permitted')
        if len(command) > self.packet_size:
            raise DiscoveryError('Request packet limit')
        self._send(self.frozen.frame(command))
        if self._byte() != ord('+') or self._byte() != ord('$'):
            raise DiscoveryError('Expected ACK then response; no retry or resynchronization')
        raw = bytearray()
        while True:
            value = self._byte()
            if value == ord('#'):
                break
            if value == ord('$'):
                raise DiscoveryError('Unexpected nested frame')
            raw.append(value)
            if len(raw) > self.packet_size:
                raise DiscoveryError('Response wire packet limit')
        checksum = bytes((self._byte(), self._byte()))
        if not re.fullmatch(b'[0-9a-fA-F]{2}', checksum) or int(checksum, 16) != sum(raw) & 255:
            raise DiscoveryError('Bad checksum; no NACK/retry')
        answer = self.frozen.decode_payload(bytes(raw), self.packet_size)
        if self.buffer:
            raise DiscoveryError('Unsolicited data after response; no outstanding request')
        self._send(b'+')
        if re.fullmatch(b'E[0-9a-fA-F]{2}', answer):
            raise DiscoveryError('Remote discovery error')
        return answer

    def _document(self, name):
        if name not in ['target.xml', 'i386-32bit.xml']:
            raise DiscoveryError('Annex forbidden')
        raw = bytearray()
        while self.chunk_total < self.limits.xml_chunks:
            # Reserve worst-case binary escaping plus m/l marker inside wire cap.
            amount = min(1024, (self.packet_size - 1) // 2,
                         self.limits.xml_bytes - self.xml_total)
            if amount <= 0:
                raise DiscoveryError('Aggregate XML byte limit')
            self.chunk_total += 1
            answer = self._exchange(f'qXfer:features:read:{name}:{len(raw):x},{amount:x}'.encode())
            if not answer or answer[:1] not in [b'm', b'l'] or len(answer) - 1 > amount:
                raise DiscoveryError('Invalid XML chunk')
            raw.extend(answer[1:])
            self.xml_total += len(answer) - 1
            if answer[:1] == b'l':
                return bytes(raw)
            if len(answer) == 1:
                raise DiscoveryError('Non-progressing XML chunk')
        raise DiscoveryError('Aggregate XML chunk limit')

    def discover(self):
        supported = self._exchange(b'qSupported:qXfer:features:read+')
        fields = supported.decode('ascii').split(';')
        features = {}
        for field in fields:
            if not field:
                continue
            if not re.fullmatch(r'[A-Za-z0-9_.:-]+(?:=[A-Za-z0-9_.:+-]+|[+-])?', field):
                raise DiscoveryError('Malformed capability')
            if '=' in field:
                key, value = field.split('=', 1)
            elif field[-1:] in ['+', '-']:
                key, value = field[:-1], field[-1:]
            else:
                key, value = field, None
            if key in features:
                raise DiscoveryError('Duplicate capability')
            features[key] = value
        size = features.get('PacketSize')
        if (features.get('qXfer:features:read') != '+' or type(size) is not str
                or not re.fullmatch('[0-9a-fA-F]{1,8}', size)):
            raise DiscoveryError('Required bounded discovery capabilities unavailable')
        self.packet_size = min(int(size, 16), self.limits.packet)
        if self.packet_size < 688:
            raise DiscoveryError('PacketSize too small for pinned 344-byte register map')
        target = self._document('target.xml')
        if target != TARGET_XML:
            raise DiscoveryError('target.xml differs from exact source-derived first-discovery shape')
        annex = self._document('i386-32bit.xml')
        if len(annex) != 7372 or _hash(annex) != ANNEX_SHA256:
            raise DiscoveryError('Pinned annex mismatch')
        if self.buffer:
            raise DiscoveryError('Unsolicited trailing data; protocol state uncertain')
        # Frozen003 sees only a newly built exact FixtureTransport, never the channel.
        events = [b'+' + self.frozen.frame(supported)]
        for doc in [target, annex]:
            offset = 0
            while offset < len(doc):
                part = doc[offset:offset + min(self.packet_size - 1, 1024)]
                offset += len(part)
                marker = b'l' if offset == len(doc) else b'm'
                events.append(b'+' + self.frozen.frame(marker + part))
        fixture = self.frozen.FixtureTransport(events)
        validated = self.frozen.RSPClient(fixture).negotiate()
        if validated['register_bytes'] != 344:
            raise DiscoveryError('Frozen parser map mismatch')
        self._remaining()
        return {'qSupported_raw': supported, 'target_xml_raw': target,
                'i386_32bit_xml_raw': annex, 'register_bytes': 344, 'register_count': 50,
                'packet_size': self.packet_size, 'xml_chunks': self.chunk_total,
                'guest_identity_validated': False, 'guest_thread_identity': None}


class DiscoveryAttempt:
    """One use, no reconnect. Broker contract is a trust boundary, not a plugin API.

    claim(evidence, digest) must consume authoritative approval once, verify owned
    launch/process/file/storage/endpoint identities and hold them through open.
    open_owned(attestation, timeout) must revalidate immediately before connecting;
    on failure it owns closing any partial channel. revalidate(channel) binds that
    actual channel to the retained process. windows_owned_transport implements this
    for a retained externally launched Windows Popen object, never PID attachment.
    Channel send/recv/close must honor supplied timeouts and never send cleanup RSP.
    """
    def __init__(self, broker, evidence, *, limits=Limits(), wall_clock=time.time_ns,
                 monotonic=time.monotonic):
        if type(limits) is not Limits:
            raise TypeError('Exact limits required')
        self._broker, self._evidence, self._limits = broker, evidence, limits
        self._wall_clock, self._clock = wall_clock, monotonic
        self.state = 'new'
        self.events = []

    def run(self):
        if self.state != 'new':
            raise DiscoveryError('Attempt consumed; no re-entry or reconnect')
        self.state = 'admitting'
        channel = None
        result = None
        failure = None
        try:
            now = self._wall_clock()
            digest = _validate_scope(self._evidence, now)
            frozen = _load_frozen()
            # An arbitrary injected fake broker cannot promote its output to runtime.
            # Only the concrete retained-process backend chooses production provenance.
            from windows_owned_transport import WindowsOwnedBroker
            provenance = (self._broker.provenance if type(self._broker) is WindowsOwnedBroker
                          else 'fixture')
            start = self._clock()
            if type(start) not in [int, float] or not math.isfinite(start):
                raise DiscoveryError('Finite monotonic clock required')
            deadline = start + min(self._limits.total_seconds,
                                   (self._evidence.expires_unix_ns - now) / 1_000_000_000)
            attestation = self._broker.claim(self._evidence, digest)
            now = self._wall_clock()
            _validate_scope(self._evidence, now)
            _validate_attestation(attestation, self._evidence, digest, now, provenance)
            self.events.append('admitted_' + attestation.provenance)
            remaining = min(self._limits.io_seconds, deadline - self._clock())
            if not 0 < remaining <= self._limits.io_seconds:
                raise DiscoveryError('Admission exceeded total deadline')
            self.state = 'opening'
            self.events.append('open_attempted_may_pause_vm')
            channel = self._broker.open_owned(attestation, remaining)
            if channel is None:
                raise DiscoveryError('No channel; opening outcome uncertain')
            now = self._wall_clock()
            _validate_scope(self._evidence, now)
            after = self._broker.revalidate(channel)
            now = self._wall_clock()
            _validate_scope(self._evidence, now)
            _validate_attestation(after, self._evidence, digest, now, attestation.provenance)
            self.events.append('channel_identity_revalidated_vm_state_unobserved')
            self.state = 'discovering'
            result = _DiscoveryWire(channel, frozen, self._limits, self._clock, deadline).discover()
            result['provenance'] = attestation.provenance
            result['claim'] = ('offline_fixture_only' if attestation.provenance == 'fixture'
                               else 'first_discovery_only_not_full_diagnostic_readiness')
        except BaseException as error:
            # Terminal even for interruption during an effectful open or partial send.
            failure = error
            self.events.append('failed_terminal_vm_and_protocol_state_unobserved')
        finally:
            if channel is not None:
                self.events.append('transport_close_attempted_no_D_no_restore')
                try:
                    channel.close(self._limits.io_seconds)
                except BaseException as error:
                    self.events.append('transport_close_outcome_uncertain')
                    failure = failure or error
                else:
                    self.events.append('transport_closed_vm_state_unobserved')
            self.state = 'failed' if failure is not None else 'complete'
        if failure is not None:
            if isinstance(failure, (KeyboardInterrupt, SystemExit)):
                raise failure
            raise DiscoveryError('Discovery terminated; inspect attempt.events; never auto-retry') from failure
        result['events'] = tuple(self.events)
        result['vm_state'] = 'unobserved; connection pauses by pinned source; closure does not restore it'
        return result


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args:
        print('No live CLI or connection flags. See FUTURE_PROCEDURE.md.', file=sys.stderr)
        return 2
    print('Offline preparation only. No runtime entry called; no connection made.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
