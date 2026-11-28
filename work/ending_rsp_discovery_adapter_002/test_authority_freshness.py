"""Independent callback-time regression tests. Injected in-memory dependencies only."""
from dataclasses import replace
import unittest
import discovery_adapter as a
import windows_owned_transport as w
import test_windows_owned_transport as fixtures


class AuthorityFreshnessTests(unittest.TestCase):
    def setup_case(self, *, advance=1_000_000, stamp_offset=0, rollback=False):
        f=fixtures.Tests(); f.setUp()
        wall=[fixtures.NOW]; mono=[1.0]; callbacks=[]
        def verify(process,evidence,digest):
            callbacks.append(1)
            wall[0] += -advance if rollback else advance
            mono[0] += advance/1_000_000_000
            return replace(f.proof, observed_unix_ns=wall[0]+stamp_offset)
        f.broker=w.WindowsOwnedBroker(f.process,verify,fixture_api=f.api,
            fixture_clock=lambda:wall[0],fixture_monotonic=lambda:mono[0])
        return f,wall,mono,callbacks

    def test_advancing_callback_timestamp_is_accepted(self):
        f,wall,mono,calls=self.setup_case()
        att=f.claim()
        self.assertEqual(att.observed_unix_ns,wall[0])
        self.assertEqual(att.provenance,'fixture')
        self.assertEqual(len(calls),1)
        self.assertEqual(f.api.created_sockets,0)

    def test_future_proof_timestamp_is_rejected(self):
        f,*_=self.setup_case(stamp_offset=1)
        with self.assertRaises(a.DiscoveryError): f.claim()
        self.assertEqual(f.api.created_sockets,0)

    def test_stale_proof_timestamp_is_rejected(self):
        f,*_=self.setup_case(stamp_offset=-2_000_000_001)
        with self.assertRaises(a.DiscoveryError): f.claim()
        self.assertEqual(f.api.created_sockets,0)

    def test_clock_rollback_even_with_fresh_proof_is_rejected(self):
        f,*_=self.setup_case(advance=1,rollback=True)
        with self.assertRaises(a.DiscoveryError): f.claim()
        self.assertEqual(f.api.created_sockets,0)

    def test_ticket_expiring_inside_callback_is_rejected(self):
        f,*_=self.setup_case(advance=30_000_000_001)
        with self.assertRaises(a.DiscoveryError): f.claim()
        self.assertEqual(f.api.created_sockets,0)

    def test_ticket_aging_inside_callback_is_rejected(self):
        f,wall,mono,calls=self.setup_case(advance=61_000_000_000)
        f.evidence=replace(f.evidence,expires_unix_ns=fixtures.NOW+100_000_000_000)
        f.digest=a._validate_scope(f.evidence,wall[0])
        f.proof=replace(f.proof,evidence_sha256=f.digest)
        with self.assertRaises(a.DiscoveryError): f.claim()
        self.assertEqual(f.api.created_sockets,0)

    def test_callback_elapsed_time_charged_to_attempt_deadline(self):
        f,wall,mono,calls=self.setup_case(advance=16_000_000_000)
        attempt=a.DiscoveryAttempt(f.broker,f.evidence,wall_clock=lambda:wall[0],
                                   monotonic=lambda:mono[0])
        with self.assertRaises(a.DiscoveryError): attempt.run()
        self.assertEqual(len(calls),1)
        self.assertEqual(f.api.created_sockets,0)
        self.assertEqual(f.broker._state,'claimed')
        self.assertEqual(attempt.state,'failed')
        with self.assertRaises(a.DiscoveryError): attempt.run()

    def test_callback_elapsed_time_charged_before_connect(self):
        f,wall,mono,calls=self.setup_case(advance=1_100_000_000)
        att=f.claim()
        with self.assertRaises(a.DiscoveryError): f.broker.open_owned(att,1)
        self.assertEqual(len(calls),2)
        self.assertEqual(f.api.created_sockets,0)
        self.assertEqual(f.broker._state,'failed')


if __name__=='__main__': unittest.main(verbosity=2)
