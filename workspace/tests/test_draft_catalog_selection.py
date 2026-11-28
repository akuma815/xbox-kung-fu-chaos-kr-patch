import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from catalog_ui_drafts import observed_selection

class TestCatalogSelection(unittest.TestCase):
    def setUp(self):
        self.words={f'draft:global_en:{i}':f'문구{i}' for i in range(63)}
        self.report=dict(human_approved=False,distribution_eligible=False,runtime_verified=False,wording_bindings=[dict(wording_id=k,text=v) for k,v in self.words.items()])
    def test_exact_selection(self):self.assertEqual(observed_selection(self.report,self.words),set(self.words))
    def test_wrong_wording(self):
        self.report['wording_bindings'][0]['text']='다른 문구'
        with self.assertRaises(ValueError):observed_selection(self.report,self.words)
    def test_duplicate(self):
        self.report['wording_bindings'][-1]=self.report['wording_bindings'][0]
        with self.assertRaises(ValueError):observed_selection(self.report,self.words)
    def test_false_runtime_claim(self):
        self.report['runtime_verified']=True
        with self.assertRaises(ValueError):observed_selection(self.report,self.words)
    def test_partial_selection(self):
        self.report['wording_bindings'].pop()
        with self.assertRaises(ValueError):observed_selection(self.report,self.words)

if __name__=='__main__':unittest.main()
