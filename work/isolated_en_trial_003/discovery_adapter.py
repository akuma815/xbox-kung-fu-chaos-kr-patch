"""Entry-scope ownership evidence types and validators copied from pinned discovery002. Import never connects.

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
DISCOVERY_SCOPE = ('owned_tcg_entry_then_en_acquisition_once', 'actual_discovery_and_virtual_mode',
                   'one_Z1_entry_one_plain_c_natural_T05_g_344',
                   'seven_identity_reads_96_bytes_z1_entry_reread_24_bytes',
                   'same_channel_bounded_en_reader_dictionary_metadata_and_verified_steps',
                   'close_transport_and_terminate_original_owned_handle')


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
            or expires - issued > 120_000_000_000 or now - issued > 120_000_000_000):
        raise DiscoveryError('Admission ticket expired, future-dated or older than 120 seconds')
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

