"""File-only regression checks. Does not write a new candidate."""
import hashlib, json, struct, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build_menu_font_candidates as b
class MenuFontCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets,cls.report=b.build_data()
        cls.out=b.ROOT/'work/font_menu_candidates_001'
    def test_rebuild_and_readback(self):
        again,_=b.build_data()
        self.assertEqual(self.assets,again)
        for name,data in self.assets.items(): self.assertEqual((self.out/name).read_bytes(),data,name)
    def test_collision_fails_without_changes(self):
        before={n:(self.out/n).read_bytes() for n in self.assets}
        with self.assertRaises(FileExistsError): b.write_outputs(self.out,self.assets)
        self.assertEqual(before,{n:(self.out/n).read_bytes() for n in self.assets})
    def test_geometry_and_independent_lookup(self):
        demand=json.loads((b.ROOT/b.DEMAND).read_text('utf-8'))
        for family,(metric,oldh,*_) in b.PROFILES.items():
            abc=self.assets[f'{family}/fe_font_{family}.abc']; count=struct.unpack_from('<I',abc,24)[0]
            self.assertEqual(struct.unpack_from('<3I',abc,4),(metric,512,oldh*2))
            rs=list(struct.iter_unpack('<4f3hH',abc[28:])); self.assertEqual(len(rs),count)
            wanted={int(c[2:],16) for c in demand['per_font_requirements']['FONT_'+family.upper()]['codepoints']}
            self.assertEqual({r[7] for r in rs[1:]},set(range(32,256))|wanted)
            for r in rs[225:]:
                self.assertEqual(round((r[3]-r[1])*(oldh*2-1))+1,metric+2)
                self.assertEqual(round((r[2]-r[0])*511)+1,r[5]+2)
            for c in range(65536):
                # Independent bisect over sorted code table, no builder lookup helper.
                import bisect
                codes=[r[7] for r in rs[1:]] if c==0 else codes
                i=bisect.bisect_left(codes,c)
                expected=c if i<len(codes) and codes[i]==c else rs[0][7]
                self.assertEqual(b.code(b.lookup(b.records(abc),c)),expected)
    def test_texture_chunk_structure(self):
        for family,(_,oldh,*_) in b.PROFILES.items():
            data=self.assets[f'{family}/fe_font_{family}.native_texture.bin']
            self.assertEqual(struct.unpack_from('<I',data,4)[0]+12,len(data))
            pos=12; ids=[]
            while pos<len(data):
                cid,length,version=struct.unpack_from('<3I',data,pos); ids.append(cid)
                pos+=12+length; self.assertLessEqual(pos,len(data))
            self.assertEqual(pos,len(data)); self.assertEqual(ids,[1,3])
            self.assertEqual(data[116:-12],self.assets[family+'/atlas.bc3'])
            self.assertEqual(len(data[116:-12]),512*oldh*2)
    def test_source_mismatch_fails(self):
        with self.assertRaises(ValueError): b.checked(b.ROOT/b.DEMAND,'0'*64)
if __name__=='__main__': unittest.main(verbosity=2)
