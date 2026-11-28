"""Candidate005 regression and failure checks. File-only, no game integration."""
import copy, importlib.util, io, json, struct, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_candidate as b
class Candidate005(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets,cls.report=b.build_data();cls.bind=json.loads((b.HERE/'input_binding.json').read_bytes());cls.f=cls.bind['family'];cls.p=b.PROFILES[cls.f];cls.base=b.ROOT/cls.bind['base'];cls.rs=b.records(cls.assets[f'fe_font_{cls.f}.abc'])
    def test_01_repeat_all_bytes_and_final_readback(self):
        self.assertEqual(self.assets,b.build_data()[0])
        for n,data in self.assets.items():self.assertEqual(data,(b.HERE/'assets'/n).read_bytes(),n)
    def test_02_write_collision_and_escape_fail(self):
        with self.assertRaises(FileExistsError):b.write_outputs(b.HERE/'assets',self.assets)
        with self.assertRaises(ValueError):b.write_outputs(b.ROOT/'outside',self.assets)
        with self.assertRaises(ValueError):b.write_outputs(b.HERE/'unsafe',{'../escape':b'x'})
    def test_03_demand_hash_pin_fail(self):
        with self.assertRaisesRegex(ValueError,'identity'):b.checked(b.ROOT/b.AUDIT,'0'*64)
    def test_04_scope_and_policy_fail(self):
        a=json.loads((b.ROOT/b.AUDIT).read_bytes());cat=json.loads((b.ROOT/b.CAT).read_bytes())
        for k,v in [('unique_draft_count',667),('known_consumer_draft_count',663),('unresolved_consumer_draft_count',5),('human_approval_count',1),('font_changed',True),('runtime_verified',True)]:
            bad=copy.deepcopy(a);bad[k]=v
            with self.assertRaises(ValueError,msg=k):b.load_demand(self.bind,bad,cat,self.f)
    def test_05_unproved_control_fail(self):
        for s in ('x<0.8>','<0.1>x','a\\q','a\nb','a\\','x{a}'):
            with self.assertRaises(ValueError,msg=s):b.rendered(s)
        self.assertEqual(b.rendered('<0.8>A\\nB\\h'),{65,66})
    def test_06_fallback_for_demand_forbidden(self):
        with self.assertRaisesRegex(ValueError,'fallback forbidden'):b.lookup(self.rs,0)
    def test_07_full_uint16_lookup(self):
        expected={b.cp(r):r for r in self.rs[1:]}
        for c in range(65536):
            if c in expected:self.assertEqual(b.lookup(self.rs,c),expected[c])
            else:
                with self.assertRaises(ValueError):b.lookup(self.rs,c)
    def test_08_prior_records_bytes_and_slots_exact(self):
        old=b.records((self.base/f'fe_font_{self.f}.abc').read_bytes());m={b.cp(r):r for r in self.rs[1:]}
        self.assertEqual(old[0],self.rs[0]);self.assertEqual([m[b.cp(r)] for r in old[1:]],old[1:])
        gm=json.loads(self.assets['glyph_map.json']);prior=json.loads((self.base/'glyph_map.json').read_bytes())
        self.assertEqual(gm[:len(prior)],prior);self.assertEqual(len(gm),self.p['prior_cells']+self.p['delta'])
    def test_09_only_header_max_and_count_change(self):
        old=(self.base/f'fe_font_{self.f}.abc').read_bytes();new=self.assets[f'fe_font_{self.f}.abc']
        self.assertEqual(old[:22],new[:22]);self.assertEqual(len(new)-len(old),self.p['delta']*24)
    def test_10_native_headers_tails_and_txd_envelope_exact(self):
        old=(self.base/f'fe_font_{self.f}.native_texture.bin').read_bytes();new=self.assets[f'fe_font_{self.f}.native_texture.bin']
        self.assertEqual(old[:116],new[:116]);self.assertEqual(old[-12:],new[-12:]);self.assertEqual(b.native(new,self.f),self.assets['atlas.bc3'])
        txd=self.assets[f'fe_font_{self.f}.txd'];prior=(self.base/f'fe_font_{self.f}.txd').read_bytes();kids=b.chunks(txd,12,len(txd));_,a,z,_=kids[1]
        self.assertEqual(txd[:a],prior[:a]);self.assertEqual(txd[z:],prior[z:]);self.assertEqual(txd[a:z],new)
    def test_11_complete_rgba_decode_and_png(self):
        from PIL import Image
        raw=b.decode_bc3(self.assets['atlas.bc3'],512,2048)
        self.assertEqual(raw,Image.frombytes('RGBA',(512,2048),self.assets['atlas.bc3'],'bcn',3).tobytes())
        self.assertEqual(raw,Image.open(io.BytesIO(self.assets['atlas_decoded.png'])).tobytes())
    def test_12_all_inherited_sampling_support_pixels(self):
        from PIL import Image
        old=(self.base/'atlas.bc3').read_bytes();a=Image.frombytes('RGBA',(512,2048),old,'bcn',3);z=Image.frombytes('RGBA',(512,2048),self.assets['atlas.bc3'],'bcn',3)
        for r in b.records((self.base/f'fe_font_{self.f}.abc').read_bytes()):self.assertEqual(a.crop(b.support(r)).tobytes(),z.crop(b.support(r)).tobytes())
    def test_13_non_target_bytes_and_exact_writer_hashes(self):
        old=(self.base/'atlas.bc3').read_bytes();new=self.assets['atlas.bc3'];owned=bytearray(len(old));writes=json.loads(self.assets['bc3_expected_writes.json'])
        self.assertEqual(len(writes),self.p['delta']*self.p['ch']//4)
        for w in writes:
            a=w['offset'];z=a+w['length'];self.assertFalse(any(owned[a:z]));owned[a:z]=b'\1'*(z-a)
            self.assertEqual(b.sha(old[a:z]),w['expected_sha256']);self.assertEqual(b.sha(new[a:z]),w['final_sha256'])
        self.assertTrue(all(x==y or owned[i] for i,(x,y) in enumerate(zip(old,new))))
    def test_14_append_geometry_boundaries(self):
        p=self.p
        for s in (-1,p['capacity'],1.5):
            with self.assertRaises(ValueError):b.slot_xy(p,s)
        x,y=b.slot_xy(p,p['capacity']-1);self.assertLessEqual(x+p['cw'],512);self.assertLessEqual(y+p['ch'],2048)
    def test_15_missing_cmap_empty_and_clipped_raster(self):
        from PIL import ImageFont
        f=ImageFont.truetype(str(b.FONT),self.p['size'])
        with self.assertRaisesRegex(ValueError,'Missing CMAP'):b.raster(f,0xac00,{},self.p)
        with self.assertRaisesRegex(ValueError,'Empty'):b.raster(f,32,{32:'space'},self.p)
        with self.assertRaisesRegex(ValueError,'Clipped'):b.raster(ImageFont.truetype(str(b.FONT),80),0xac00,{0xac00:'hangul'},self.p)
    def test_16_reject_missing_overlapping_protected_writers(self):
        old=(self.base/'atlas.bc3').read_bytes();meta=json.loads(self.assets['bc3_expected_writes.json']);ws=[dict(w,data=self.assets['atlas.bc3'][w['offset']:w['offset']+w['length']]) for w in meta]
        self.assertEqual(b.apply_writes(old,ws,self.p,self.bind['new_slots']),self.assets['atlas.bc3'])
        with self.assertRaises(ValueError):b.apply_writes(old,ws[:-1],self.p,self.bind['new_slots'])
        for replacement in (dict(ws[0],offset=0),dict(ws[0],offset=ws[1]['offset']),dict(ws[0],expected_sha256='0'*64)):
            bad=copy.deepcopy(ws);bad[0]=replacement
            with self.assertRaises(ValueError):b.apply_writes(old,bad,self.p,self.bind['new_slots'])
    def test_17_output_manifest_and_scope(self):
        r=self.report
        self.assertEqual(set(r['expected_outputs']),set(self.assets));self.assertEqual(r['coverage']['missing_after'],0)
        self.assertEqual(r['scope']['catalog_primary_records'],self.bind['audit_scope'][1]);self.assertEqual(r['scope']['statically_joined_primary_records'],self.bind['audit_scope'][2])
        self.assertEqual(r['scope']['unresolved_primary_records'],self.bind['audit_scope'][3]);self.assertFalse(r['scope']['unknown_family_allocation'])
        for k in ('runtime_verified','human_approval','design_approval','selected_for_game_build','distribution_eligible'):self.assertIs(r[k],False)
        for n,h in r['payload_hashes'].items():self.assertEqual(b.sha(self.assets[n]),h)
    def test_18_payload_and_offline_memory_scope(self):
        r=self.report['memory'];self.assertEqual(r['bc3_payload_bytes'],1048576);self.assertEqual(r['bc3_delta_vs004'],0)
        self.assertEqual(r['offline_RGBA_bytes'],4194304);self.assertEqual(r['abc_delta_vs004'],self.p['delta']*24)
        self.assertFalse(r['gpu_fit_proven']);self.assertFalse(r['total_peak_memory_verified'])
    def test_19_exact_new_historical_uv_profile(self):
        m={b.cp(r):r for r in self.rs[1:]};p=self.p
        for i,c in enumerate(self.bind['new_codepoints']):
            x,y=b.slot_xy(p,self.bind['new_slots'][i])
            self.assertEqual(m[c],struct.pack('<4f3hH',x/511,y/2047,(x+p['cw']-1)/511,(y+p['sh']-1)/2047,0,p['cw']-2,p['cw']-2,c))
    def test_20_all_inventory_nonempty(self):
        gm=json.loads(self.assets['glyph_map.json']);inv=json.loads(self.assets['complete_glyph_inventory.json'])
        self.assertEqual(len(gm),len(inv));self.assertTrue(all(g['ink_bbox'] for g in inv))
        self.assertEqual(sum(g['inherited'] for g in inv),self.p['prior_cells'])
    def test_21_guard_cell_allocation_is_disjoint_from_old_support(self):
        old=b.records((self.base/f'fe_font_{self.f}.abc').read_bytes());slots,reserved,free=b.allocate(self.p,old)
        self.assertEqual(slots,self.bind['new_slots']);self.assertEqual(reserved,self.bind['reserved_guard_cells']);self.assertEqual(len(reserved),2 if self.f=='simple' else 1)
        self.assertEqual(free,self.report['profile']['unused_pool_against_prior_support'])
        self.assertEqual(slots[0],714 if self.f=='simple' else 329)
        for slot in slots:
            x,y=b.slot_xy(self.p,slot);z=(x,y,x+self.p['cw'],y+self.p['ch'])
            for r in old:
                q=b.support(r);self.assertFalse(z[0]<q[2] and q[0]<z[2] and z[1]<q[3] and q[1]<z[3])
    def test_22_guard_cell_bytes_and_rgba_untouched(self):
        from PIL import Image
        a=Image.frombytes('RGBA',(512,2048),(self.base/'atlas.bc3').read_bytes(),'bcn',3)
        z=Image.frombytes('RGBA',(512,2048),self.assets['atlas.bc3'],'bcn',3)
        for g in self.bind['reserved_guard_cells']:
            box=g['allocation'];self.assertEqual(a.crop(box).tobytes(),z.crop(box).tobytes());self.assertIsNone(z.crop(box).getchannel('A').getbbox())
    def test_23_final_future_capacity_recomputed(self):
        gm=json.loads(self.assets['glyph_map.json']);p=dict(self.p,prior_slots=[g['slot'] for g in gm],delta=0)
        _,reserved,free=b.allocate(p,self.rs)
        self.assertEqual(free,self.report['profile']['safely_appendable_free_cells'])
        self.assertEqual(reserved,self.report['profile']['future_reserved_guard_cells'])
    def test_24_credits_binding_and_policy_mutations(self):
        a=json.loads((b.ROOT/b.AUDIT).read_bytes());cat=json.loads((b.ROOT/b.CAT).read_bytes());family='FONT_'+self.f.upper()
        for field,value in [('draft_text','changed'),('rendered_body','changed'),('required_font_families',['FONT_WRONG']),('line',-1)]:
            bad=copy.deepcopy(a);bad['credits']['per_font_requirements'][family]['row_bindings'][0][field]=value
            with self.assertRaises(ValueError):b.load_demand(self.bind,bad,cat,self.f)
    def test_25_saved_source_raster_reconstruction(self):
        from PIL import ImageFont
        from fontTools.ttLib import TTFont
        font=ImageFont.truetype(str(b.FONT),self.p['size'])
        with TTFont(str(b.FONT)) as tt:cmap=tt.getBestCmap()
        expected=b''.join(b.raster(font,c,cmap,self.p)[0].tobytes() for c in self.bind['new_codepoints'])
        self.assertEqual(expected,self.assets['new_source_rasters.rgba'])
        checks=json.loads(self.assets['raster_decode_checks.json'])
        self.assertTrue(all(c['alpha_max_abs_error']<=64 and c['binary_ink_mask_equal'] for c in checks))
if __name__=='__main__':unittest.main(verbosity=2)
