"""Positive and fail-closed checks; no runtime or ISO writes."""
import copy, json, struct, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import build_menu_resource_candidate_003 as b

class ResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=(ROOT/'extracted/disc/global_en.group').read_bytes()
        cls.output=(ROOT/'work/menu_resource_candidate_003/global_en.group').read_bytes()
        cls.report=json.loads((ROOT/'work/menu_resource_candidate_003/verification.json').read_text(encoding='utf-8'))
    def test_full_reproducible_build(self):
        assets,report=b.build_data()
        self.assertEqual(assets['global_en.group'],self.output)
        self.assertEqual(report,self.report)
    def test_collision_refused(self):
        with self.assertRaises(FileExistsError):b.write_outputs(ROOT/'work/menu_resource_candidate_003',{})
    def test_unexplained_source_change_rejected(self):
        x=bytearray(self.output);x[0x100]^=1
        with self.assertRaises(ValueError):b.verify_plan(self.source,bytes(x),self.report['writes'],self.report['appends'])
    def test_append_corruption_rejected(self):
        x=bytearray(self.output);x[-1]^=1
        with self.assertRaises(ValueError):b.verify_plan(self.source,bytes(x),self.report['writes'],self.report['appends'])
    def test_append_tail_rejected(self):
        with self.assertRaises(ValueError):b.verify_plan(self.source,self.output+b'X',self.report['writes'],self.report['appends'])
    def test_write_overlap_rejected(self):
        w=copy.deepcopy(self.report['writes']);w.insert(1,w[0])
        with self.assertRaises(ValueError):b.verify_plan(self.source,self.output,w,self.report['appends'])
    def test_member_overlap_rejected(self):
        x=bytearray(self.source);struct.pack_into('<I',x,0x22c+28+8,2)
        with self.assertRaises(ValueError):b.parse_jam(bytes(x))
    def test_member_range_rejected(self):
        x=bytearray(self.source);struct.pack_into('<I',x,0x22c+12,0xffffffff)
        with self.assertRaises(ValueError):b.parse_jam(bytes(x))
    def test_header_length_rejected(self):
        x=bytearray(self.source);x[8]^=1
        with self.assertRaises(ValueError):b.parse_jam(bytes(x))
    def test_txd_truncation_rejected(self):
        m=b.parse_jam(self.output)['global_en.txd'];x=self.output[m['offset']:m['offset']+m['size']-1]
        with self.assertRaises(ValueError):b.parse_txd(x)
    def test_sequential_contract_regression(self):
        from verify_jam_sequential_003 import regression
        cases=regression(self.output)
        self.assertEqual([v['pass'] for v in cases.values()],[True,False,False,True])
    def test_sequential_corruption_rejected(self):
        from verify_jam_sequential_003 import simulate,directory_view
        expected=directory_view(self.output);x=bytearray(self.output);x[4096]^=1
        self.assertFalse(simulate(bytes(x),expected)['pass'])
    def test_selected_manifest_tamper_rejected(self):
        from build_ui_text_candidate import verify_candidate
        baseline=json.loads((ROOT/'workspace/text/source/global_en_strings.json').read_text(encoding='utf-8'));src=(ROOT/baseline['source_path']).read_bytes();entries=[];idx={r['id']:r for r in baseline['records']}
        for e in self.report['wording_bindings']:
            id='global_en:'+e['wording_id'].split('global_en:',1)[1];r=idx[id];entries.append(dict(id=id,source_key=r['key'],source_line_sha256=b.sha(bytes.fromhex(r['raw_line_hex'])),draft_text=e['text']))
        m=b.parse_jam(self.output)['strings.inf'];out=self.output[m['offset']:m['offset']+m['size']];entries[0]['draft_text']+='X'
        with self.assertRaises(ValueError):verify_candidate(src,out,self.report['inf_segments'],baseline['records'],entries)

class SamplingContractTests(unittest.TestCase):
    def fixture(self):
        old=bytearray(28+225*24);struct.pack_into('<I',old,12,256);struct.pack_into('<I',old,24,225)
        for i in range(225):struct.pack_into('<4f',old,28+24*i,0.0,0.25,0.5,0.75)
        new=bytearray(old);struct.pack_into('<I',new,12,512)
        for i in range(225):
            for v in (4,12):struct.pack_into('<f',new,28+24*i+v,struct.unpack_from('<f',old,28+24*i+v)[0]/2)
        return bytes(old),new
    def test_sampling_valid(self):
        a,bv=self.fixture();b.verify_sampling(a,bytes(bv))
    def test_endpoint_ratio_rejected(self):
        a,bv=self.fixture();struct.pack_into('<f',bv,32,0.25*255/511)
        with self.assertRaisesRegex(ValueError,'Normalized'):b.verify_sampling(a,bytes(bv))
    def test_protected_metric_rejected(self):
        a,bv=self.fixture();bv[44]^=1
        with self.assertRaisesRegex(ValueError,'Protected'):b.verify_sampling(a,bytes(bv))
    def test_nondoubled_height_rejected(self):
        a,bv=self.fixture();struct.pack_into('<I',bv,12,513)
        with self.assertRaisesRegex(ValueError,'dimensions'):b.verify_sampling(a,bytes(bv))

if __name__=='__main__':unittest.main()
