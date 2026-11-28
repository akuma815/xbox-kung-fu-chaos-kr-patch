"""Only invented byte captures and static source ordering; no runtime action."""
import unittest
from pathlib import Path
from entry_probe import EntryProbe
from test_entry_probe import FakeChannel
class ProvenanceTests(unittest.TestCase):
 def test_pure_entry_stays_synthetic_unattested(self):
  e=EntryProbe(FakeChannel());r=e.run()
  self.assertEqual(r['status'],'SYNTHETIC_ENTRY_SEQUENCE_PASS')
  self.assertEqual(r['provenance'],'synthetic')
  self.assertFalse(r['runtime_integrated'])
  self.assertEqual(r['identity']['capture_provenance'],'synthetic')
  self.assertFalse(r['identity']['runtime_provenance_attested'])
 def test_real_owner_promotion_follows_attestation_and_detaches_result(self):
  source=(Path(__file__).resolve().parent/'owner_controller.py').read_text()
  promotion=source.index("owned_entry['status']='ENTRY_IDENTITY_REMOVAL_OBSERVED'")
  self.assertLess(source.index("_validate_attestation(attestation,ticket,digest,time.time_ns(), 'runtime')"),promotion)
  self.assertLess(source.index('owned_entry=copy.deepcopy(entry_result)'),promotion)
  self.assertLess(promotion,source.index('channel.arm_en(attempt,entry_result,en_attempt)'))
  self.assertNotIn("runtime_provenance_attested']=True",source)
if __name__=='__main__':unittest.main(verbosity=2)
