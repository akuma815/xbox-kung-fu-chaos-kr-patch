"""Offline tests only: no sockets, processes, games or Windows APIs invoked."""
import unittest
from dataclasses import replace
from discovery_adapter import (DedicatedPaths, OwnedInstance, ScopeEvidence,
                               DISCOVERY_SCOPE, EXE_SHA256, _validate_scope, DiscoveryError)
from windows_owned_transport import WindowsOwnedBroker, PreparationProof, TcpRow

NOW = 1_800_000_000_000_000_000


class Process:
    pid = 42


class Socket:
    def __init__(self):
        self.connections = []
        self.sent = []
        self.closed = False
        self.peer = ('127.0.0.1', 12345)
        self.local = ('127.0.0.1', 54321)
    def settimeout(self, value):
        self.timeout = value
    def connect(self, endpoint):
        self.connections.append(endpoint)
        self.on_connect()
    def getpeername(self):
        return self.peer
    def getsockname(self):
        return self.local
    def send(self, data):
        self.sent.append(data)
        return len(data)
    def recv(self, cap):
        return b'+'
    def close(self):
        self.closed = True


class API:
    def __init__(self, instance):
        self.instance = instance
        self.created = instance.started_filetime
        self.sha = EXE_SHA256
        self.sock = Socket()
        self.sock.on_connect = lambda: self.rows.append(self.established)
        self.created_sockets = 0
        self.rows = [TcpRow(2, '127.0.0.1', 12345, '0.0.0.0', 0, 42)]
        self.established = TcpRow(5, '127.0.0.1', 12345, '127.0.0.1', 54321, 42)
    def is_retained_popen(self, process):
        return type(process) is Process
    def process_identity(self, process):
        return process.pid, self.created, self.instance.paths.executable
    def executable_sha256(self, path):
        return self.sha
    def tcp_rows(self):
        return list(self.rows)
    def new_socket(self):
        self.created_sockets += 1
        return self.sock


class Tests(unittest.TestCase):
    @staticmethod
    def frame(payload):
        return b'$' + payload + b'#' + f'{sum(payload) & 255:02x}'.encode()

    def opened(self):
        return self.broker.open_owned(self.claim(), 1)

    def setUp(self):
        root = r'C:\dedicated\session'
        paths = DedicatedPaths(root, *[root + '\\' + name for name in
                                      ('xemu.exe', 'cfg', 'hdd', 'eeprom', 'iso', 'bios', 'bootrom', 'log')])
        self.instance = OwnedInstance('a' * 32, 42, 123456, EXE_SHA256, '127.0.0.1', 12345, paths)
        self.evidence = ScopeEvidence('approval-message-id', 'b' * 64, NOW - 1,
                                      NOW + 30_000_000_000, self.instance, DISCOVERY_SCOPE)
        self.digest = _validate_scope(self.evidence, NOW)
        self.proof = PreparationProof(self.instance, self.digest, 'fixture-approval',
                                     'fixture-launch', 'fixture-storage', NOW, 'fixture', True, False, True)
        self.process = Process()
        self.api = API(self.instance)
        self.broker = self.new_broker()

    def new_broker(self):
        if not hasattr(self.process, 'args'):
            self.process.args = [self.instance.paths.executable, '-config_path',
                                 self.instance.paths.config, '-gdb', 'tcp:127.0.0.1:12345']
        return WindowsOwnedBroker(self.process, lambda *_: self.proof,
                                  fixture_api=self.api, fixture_clock=lambda: NOW)

    def claim(self):
        return self.broker.claim(self.evidence, self.digest)

    def test_one_connection_and_transport_only_close(self):
        att = self.claim()
        self.assertEqual(att.provenance, 'fixture')
        channel = self.broker.open_owned(att, 1)
        self.assertEqual(self.api.sock.sent, [])
        channel.send(b'+', 1)
        channel.close(1)
        self.assertEqual(self.api.sock.sent, [b'+'])
        self.assertEqual(len(self.api.sock.connections), 1)
        self.assertTrue(self.api.sock.closed)
        with self.assertRaises(DiscoveryError):
            self.broker.open_owned(att, 1)

    def test_replay_across_brokers(self):
        self.claim()
        with self.assertRaises(DiscoveryError):
            self.new_broker().claim(self.evidence, self.digest)

    def test_failed_claim_is_consumed(self):
        self.api.sha = '0' * 64
        with self.assertRaises(DiscoveryError):
            self.claim()
        self.api.sha = EXE_SHA256
        with self.assertRaises(DiscoveryError):
            self.new_broker().claim(self.evidence, self.digest)
        self.assertEqual(self.api.created_sockets, 0)

    def test_stale_pid(self):
        self.api.created += 1
        with self.assertRaises(DiscoveryError):
            self.claim()
        self.assertEqual(self.api.created_sockets, 0)

    def test_wrong_config_endpoint_or_extra_launch_arguments(self):
        for index, replacement in ((2, r'C:\other\config'), (4, 'tcp:0.0.0.0:12345'),
                                   (4, 'tcp:127.0.0.1:9999')):
            self.setUp()
            self.process.args[index] = replacement
            with self.assertRaises(DiscoveryError):
                self.claim()
            self.assertEqual(self.api.created_sockets, 0)
        self.setUp()
        self.process.args += ['-S']
        with self.assertRaises(DiscoveryError):
            self.claim()

    def test_wildcard_or_wrong_listener(self):
        for row in [TcpRow(2, '0.0.0.0', 12345, '0.0.0.0', 0, 42),
                    TcpRow(2, '127.0.0.1', 12345, '0.0.0.0', 0, 99)]:
            self.process = Process()
            self.broker = self.new_broker()
            self.api.rows[0] = row
            with self.assertRaises(DiscoveryError):
                self.claim()
        self.assertEqual(self.api.created_sockets, 0)

    def test_postconnect_wrong_owner_closes_without_packets(self):
        att = self.claim()
        self.api.established = replace(self.api.established, pid=99)
        with self.assertRaises(DiscoveryError):
            self.broker.open_owned(att, 1)
        self.assertTrue(self.api.sock.closed)
        self.assertEqual(self.api.sock.sent, [])
        self.assertEqual(len(self.api.sock.connections), 1)

    def test_peer_mismatch(self):
        att = self.claim()
        self.api.sock.peer = ('127.0.0.1', 9999)
        with self.assertRaises(DiscoveryError):
            self.broker.open_owned(att, 1)
        self.assertTrue(self.api.sock.closed)

    def test_existing_user_instance(self):
        self.proof = replace(self.proof, existing_user_instance=True)
        with self.assertRaises(DiscoveryError):
            self.claim()

    def test_simulated_dependencies_cannot_claim_runtime(self):
        self.proof = replace(self.proof, provenance='runtime')
        self.assertEqual(self.claim().provenance, 'fixture')
        self.assertEqual(self.broker.provenance, 'fixture')
        with self.assertRaises(AttributeError):
            self.broker.provenance = 'runtime'

    def test_scope_and_proof_expiry(self):
        self.proof = replace(self.proof, observed_unix_ns=NOW - 3_000_000_000)
        with self.assertRaises(DiscoveryError):
            self.claim()

    def test_owner_changes_before_packet(self):
        channel = self.broker.open_owned(self.claim(), 1)
        self.api.created += 1
        with self.assertRaises(DiscoveryError):
            channel.send(b'+', 1)
        channel.close(1)
        self.assertEqual(self.api.sock.sent, [])

    def test_existing_connection_rejected_before_connect(self):
        self.api.rows.append(self.api.established)
        with self.assertRaises(DiscoveryError):
            self.claim()
        self.assertEqual(self.api.created_sockets, 0)

    def test_competing_connection_after_open(self):
        channel = self.opened()
        self.api.rows.append(replace(self.api.established, remote_port=54322))
        with self.assertRaises(DiscoveryError):
            channel.send(b'+', 1)
        self.assertEqual(self.api.sock.sent, [])
        channel.close(1)

    def test_partial_send_exact_suffix(self):
        channel = self.opened()
        packet = self.frame(b'qSupported:qXfer:features:read+')
        self.api.sock.send = lambda data: min(3, len(data))
        pending = packet
        while pending:
            pending = pending[channel.send(pending, 1):]
        channel.send(self.frame(b'qXfer:features:read:target.xml:0,400'), 1)
        channel.close(1)

    def test_partial_send_substitution_poisoned(self):
        channel = self.opened()
        self.api.sock.send = lambda data: 3
        channel.send(self.frame(b'qSupported:qXfer:features:read+'), 1)
        with self.assertRaises(DiscoveryError):
            channel.send(b'+', 1)
        self.assertEqual(self.broker._state, 'failed')
        channel.close(1)

    def test_repeated_supported_rejected(self):
        channel = self.opened()
        packet = self.frame(b'qSupported:qXfer:features:read+')
        channel.send(packet, 1)
        with self.assertRaises(DiscoveryError):
            channel.send(packet, 1)
        self.assertEqual(len(self.api.sock.sent), 1)
        channel.close(1)

    def test_forbidden_commands_and_bounds(self):
        for payload in (b'?', b'D', b'c', b'qRcmd,00', b'Z0,0,1',
                        b'qXfer:features:read:other.xml:0,1',
                        b'qXfer:features:read:target.xml:8001,1',
                        b'qXfer:features:read:target.xml:0,401',
                        b'qXfer:features:read:target.xml:0,0'):
            self.setUp()
            channel = self.opened()
            channel.send(self.frame(b'qSupported:qXfer:features:read+'), 1)
            with self.assertRaises(DiscoveryError):
                channel.send(self.frame(payload), 1)
            self.assertEqual(len(self.api.sock.sent), 1)
            channel.close(1)

    def test_checksum_error(self):
        channel = self.opened()
        with self.assertRaises(DiscoveryError):
            channel.send(b'$qSupported:qXfer:features:read+#00', 1)
        self.assertEqual(self.api.sock.sent, [])
        channel.close(1)

    def test_timeout_poison_no_direct_retry(self):
        for operation in ('send', 'recv'):
            self.setUp()
            channel = self.opened()
            def fail(*args):
                raise TimeoutError('fixture timeout')
            setattr(self.api.sock, operation, fail)
            with self.assertRaises(TimeoutError):
                (channel.send(b'+', 1) if operation == 'send' else channel.recv(1, 1))
            self.assertEqual(self.broker._state, 'failed')
            with self.assertRaises(DiscoveryError):
                channel.send(b'+', 1)
            channel.close(1)

    def test_receive_eof_and_bad_contract_poison(self):
        for result in (b'', b'too long', 'text'):
            self.setUp()
            channel = self.opened()
            self.api.sock.recv = lambda cap: result
            with self.assertRaises(DiscoveryError):
                channel.recv(1, 1)
            self.assertEqual(self.broker._state, 'failed')
            channel.close(1)

    def test_expired_validation_budget_prevents_connect(self):
        ticks = iter((0.0, 2.0))
        self.broker = WindowsOwnedBroker(self.process, lambda *_: self.proof,
            fixture_api=self.api, fixture_clock=lambda: NOW,
            fixture_monotonic=lambda: next(ticks))
        with self.assertRaises(DiscoveryError):
            self.broker.open_owned(self.claim(), 1)
        self.assertEqual(self.api.created_sockets, 0)

    def test_expired_validation_budget_prevents_send_and_recv(self):
        for operation in ('send', 'recv'):
            self.setUp()
            channel = self.opened()
            ticks = iter((0.0, 2.0))
            self.broker._monotonic = lambda: next(ticks)
            calls = []
            self.api.sock.recv = lambda cap: calls.append(cap) or b'+'
            with self.assertRaises(DiscoveryError):
                (channel.send(b'+', 1) if operation == 'send' else channel.recv(1, 1))
            self.assertEqual(self.api.sock.sent, [])
            self.assertEqual(calls, [])
            self.assertEqual(self.broker._state, 'failed')
            channel.close(1)


if __name__ == '__main__':
    unittest.main()
