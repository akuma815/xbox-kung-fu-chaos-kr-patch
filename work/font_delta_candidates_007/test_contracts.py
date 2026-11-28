import sys
sys.dont_write_bytecode=True
import unittest,copy
import build as b
from PIL import ImageFont

class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.out,cls.plan,cls.report=b.produce()
    def test_replay(self):
        self.assertEqual(self.out,b.produce()[0])
        for n,d in self.out.items():self.assertEqual(d,(b.HERE/'assets'/n).read_bytes())
    def test_source_hash_and_plan_mutations(self):
        with self.assertRaises(ValueError):b.checked(b.HERE/'input_binding.json','0'*64)
        for f in b.P:
            base=b.ROOT/f'work/font_delta_candidates_006/assets/{f}';src=(base/'atlas.bc3').read_bytes();dst=self.out[f+'/atlas.bc3'];p=self.plan[f]['exact_asset_plans']['atlas.bc3']
            altered=bytearray(dst);altered[0]^=1
            with self.assertRaises(ValueError):b.audit_plan(src,bytes(altered),p)
            for change in ['overlap','source','final','truncated']:
                bad=copy.deepcopy(p)
                if change=='overlap':bad['writes'].insert(1,bad['writes'][0])
                elif change=='source':bad['writes'][0]['source_hex']='00'
                elif change=='final':bad['writes'][0]['final_hex']='00'
                else:bad['writes'].pop()
                with self.assertRaises(ValueError):b.audit_plan(src,dst,bad)
    def test_allocation_and_writer_boundaries(self):
        for f,p0 in b.P.items():
            base=b.ROOT/f'work/font_delta_candidates_006/assets/{f}';rs=b.records((base/f'fe_font_{f}.abc').read_bytes());gm=b.json.loads((base/'glyph_map.json').read_bytes());p=dict(p0,prior_slots=[g['slot'] for g in gm],delta=len(b.B['new_codepoints'][f]));slots,res,_=b.allocate(p,rs);p['protected_slots']=[g['slot'] for g in res]
            for v in (-1,p['capacity'],1.5):
                with self.assertRaises(ValueError):b.slot_xy(p,v)
            x,y=b.slot_xy(p,p['capacity']-1);self.assertLessEqual(x+p['cw'],512);self.assertLessEqual(y+p['ch'],2048)
            with self.assertRaises(ValueError):b.allocate(dict(p,delta=p['capacity']),rs)
            src=(base/'atlas.bc3').read_bytes();ws=[dict(z,data=bytes.fromhex(z['final_hex'])) for z in self.plan[f]['bc3_rows']]
            self.assertEqual(b.apply_writes(src,ws,p,slots),self.out[f+'/atlas.bc3'])
            for repl in [dict(ws[0],offset=0),dict(ws[0],offset=ws[1]['offset']),dict(ws[0],expected_sha256='0'*64)]:
                bad=copy.deepcopy(ws);bad[0]=repl
                with self.assertRaises(ValueError):b.apply_writes(src,bad,p,slots)
            with self.assertRaises(ValueError):b.apply_writes(src,ws[:-1],p,slots)
            with self.assertRaises(ValueError):b.apply_writes(src,ws,p,[p['protected_slots'][0]]*p['delta'])
    def test_missing_empty_clipped_glyphs(self):
        for f,p in b.P.items():
            font=ImageFont.truetype(b.B['font'],p['size'])
            with self.assertRaisesRegex(ValueError,'Missing CMAP'):b.raster(font,0xc058,{},p)
            with self.assertRaisesRegex(ValueError,'Empty'):b.raster(font,32,{32:'space'},p)
            with self.assertRaisesRegex(ValueError,'Clipped'):b.raster(ImageFont.truetype(b.B['font'],80),0xc058,{0xc058:'hangul'},p)
            rs=b.records(self.out[f+f'/fe_font_{f}.abc'])
            with self.assertRaisesRegex(ValueError,'fallback forbidden'):b.lookup(rs,0)
            for bad in [b'',self.out[f+f'/fe_font_{f}.abc'][:-1]]:
                with self.assertRaises(ValueError):b.records(bad)
    def test_support_and_lookup_mutations(self):
        for f in b.P:
            rs=b.records(self.out[f+f'/fe_font_{f}.abc']);r=bytearray(rs[-1]);b.struct.pack_into('<f',r,0,float('nan'))
            with self.assertRaises(ValueError):b.support(r)
            m={b.cp(r):r for r in rs[1:]}
            for c in range(65536):
                if c in m:self.assertEqual(b.lookup(rs,c),m[c])
                else:
                    with self.assertRaises(ValueError):b.lookup(rs,c)
if __name__=='__main__':unittest.main(verbosity=2)
