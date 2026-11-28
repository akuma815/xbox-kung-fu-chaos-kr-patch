"""File-only regression checks. Does not write a new candidate."""
import hashlib, json, struct, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build_menu_font_candidates_002 as b
class MenuFontCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets,cls.report=b.build_data()
        cls.out=b.ROOT/'work/font_menu_candidates_002'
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
    def test_all_old_endpoints_exact_float32_texel_coordinates(self):
        for family,(_,oldh,*_) in b.PROFILES.items():
            old=b.records((b.ROOT/f'extracted/jam/global_en/fe_font_{family}.abc').read_bytes())
            new=b.records(self.assets[f'{family}/fe_font_{family}.abc'])[:225]
            for a,z in zip(old,new):
                for offset in (0,4,8,12):
                    oldv=struct.unpack_from('<f',a,offset)[0]
                    newv=struct.unpack_from('<f',z,offset)[0]
                    dim=oldh if offset in (4,12) else 512
                    nd=dim*2 if offset in (4,12) else dim
                    self.assertEqual(struct.pack('<f',dim*oldv),struct.pack('<f',nd*newv))
                    self.assertEqual(dim*oldv,nd*newv)
                self.assertEqual(a[:4]+a[8:12]+a[16:],z[:4]+z[8:12]+z[16:])
    def test_only_old_v_bytes_differ_from_001(self):
        for name,new in self.assets.items():
            if name=='verification.json': continue
            old=(b.ROOT/'work/font_menu_candidates_001'/name).read_bytes()
            if name.endswith('.abc'):
                allowed={28+i*24+o for i in range(225) for o in (*range(4,8),*range(12,16))}
                self.assertEqual(len(old),len(new))
                self.assertTrue(all(i in allowed for i,(a,z) in enumerate(zip(old,new)) if a!=z))
            else: self.assertEqual(old,new,name)
    def test_synthetic_crop_oracle_cannot_prove_sampling(self):
        # Same rounded H-1 crop endpoint, different normalized linear sample.
        # A row-ramp texture returns H*V-0.5 in its interior.
        for h in (256,512):
            v=b.f32(0.5); ratio=b.f32(v*(h-1)/(2*h-1)); half=b.f32(v/2)
            self.assertEqual(round(v*(h-1)),round(ratio*(2*h-1)))
            self.assertEqual(round(v*(h-1)),round(half*(2*h-1)))
            self.assertNotEqual(h*v-0.5,2*h*ratio-0.5)
            self.assertEqual(h*v-0.5,2*h*half-0.5)
    def test_real_old_linear_filter_support_stays_in_original_region(self):
        # Endpoint extrema bound every affine interpolation across each old quad.
        # Top clamp stays unchanged; bottom two-tap support must not enter append.
        import math
        for family,(_,oldh,*_) in b.PROFILES.items():
            old=b.records((b.ROOT/f'extracted/jam/global_en/fe_font_{family}.abc').read_bytes())
            for a in old:
                vs=[struct.unpack_from('<f',a,o)[0] for o in (4,12)]
                self.assertGreaterEqual(min(vs),0)
                self.assertLess(math.floor(max(vs)*oldh-0.5)+1,oldh)
                for k in range(17):
                    v=vs[0]+(vs[1]-vs[0])*k/16
                    self.assertEqual(oldh*v-0.5,oldh*2*(v/2)-0.5)
    def test_non_doubled_height_rejected(self):
        with self.assertRaises(ValueError): b.preserve_old_v(0.5,256,513)
    def test_legacy_default_cli_requires_explicit_historical_flag(self):
        # Inspect parsing without executing another process or modifying old output.
        source=(b.ROOT/'workspace/scripts/build_menu_font_candidates.py').read_text('utf-8')
        self.assertIn("if not args.historical_001: parser.error",source)
if __name__=='__main__': unittest.main(verbosity=2)
