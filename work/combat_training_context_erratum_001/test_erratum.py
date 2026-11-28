import copy
import json
import unittest
import build_erratum as e

class ErratumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.err=e.build();cls.original=json.loads((e.ROOT/e.CTX).read_bytes());cls.fixed=e.apply_erratum(cls.original,cls.err)
    def test_old_question_is_rejected(self):
        with self.assertRaises(ValueError):e.validate_corrected_context(self.original)
    def test_correct_question(self):
        e.validate_corrected_context(self.fixed)
        q=next(q for q in self.fixed['semantic_questions'] if q['id']=='taunt_threshold')
        self.assertIn(e.RIGHT_KEY,q['evidence_keys']);self.assertNotIn(e.OLD_KEY,q['evidence_keys'])
    def test_regression_wrong_key_rejected(self):
        changed=copy.deepcopy(self.fixed);q=next(q for q in changed['semantic_questions'] if q['id']=='taunt_threshold')
        q['evidence_keys']=[e.OLD_KEY if k==e.RIGHT_KEY else k for k in q['evidence_keys']]
        with self.assertRaises(ValueError):e.validate_corrected_context(changed)
    def test_regression_wrong_finding_rejected(self):
        changed=copy.deepcopy(self.fixed);q=next(q for q in changed['semantic_questions'] if q['id']=='taunt_threshold')
        q['finding']=self.err['old_question']['finding']
        with self.assertRaises(ValueError):e.validate_corrected_context(changed)
    def test_complete_source_identity(self):
        for row in self.err['exact_source_evidence']:
            self.assertEqual(set(row['languages']),{'en','fr','de'})
            for r in row['languages'].values():
                raw=(e.ROOT/r['source_path']).read_bytes()
                self.assertEqual(raw[r['line_offset']:r['line_offset']+r['line_size']].hex(),r['raw_line_hex'])
                self.assertEqual(e.sha(raw),r['source_sha256'])
    def test_scope_and_order(self):
        self.assertEqual(len(self.fixed['records']),200)
        self.assertEqual(self.fixed['authoring_scope'],self.original['authoring_scope'])
        offsets=[r['languages']['en']['line_offset'] for r in self.fixed['records'] if 'line_offset' in r['languages']['en']]
        self.assertEqual(offsets,sorted(offsets))
    def test_only_one_question_changed(self):
        changes=[(a,b) for a,b in zip(self.original['semantic_questions'],self.fixed['semantic_questions']) if a!=b]
        self.assertEqual(len(changes),1);self.assertEqual(changes[0][0]['id'],'taunt_threshold')
        self.assertEqual(self.original['training_units'],self.fixed['training_units'])
        self.assertEqual(self.original['pending_draft_binding'],self.fixed['pending_draft_binding'])
    def test_frozen_artifacts_unchanged(self):
        for p,h in e.PINS.items():self.assertEqual(e.sha((e.ROOT/p).read_bytes()),h)
    def test_loader_and_reproduction(self):
        self.assertEqual(e.load_corrected_context(),self.fixed)
        for path,raw in e.outputs(self.err).items():self.assertEqual(path.read_bytes(),raw)

if __name__=='__main__':unittest.main(verbosity=2)
