"""No writes to game inputs; fixtures are immutable-source bytes in memory."""
import copy
import json
import struct
import unittest
from pathlib import Path
import build_dictionary as b

class DictionaryContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, _ = b.bind_source()
        cls.children, cls.textures = b.dictionary(cls.source)
        cls.replacements = {f'fe_font_{family}': (b.ROOT/f'work/{family}_expanded_candidate_003/assets/fe_font_{family}.native_texture.bin').read_bytes() for family in ('simple','ornate')}
        cls.plan = b.make_plan(cls.source, cls.replacements)
        cls.output = b.assemble(cls.source, cls.replacements, cls.plan)

    def reject_source(self, data):
        with self.assertRaises((ValueError, UnicodeDecodeError)):
            b.dictionary(bytes(data))

    def test_source_full_roundtrip(self):
        self.assertEqual(b.assemble(self.source, {}, b.make_plan(self.source, {})), self.source)

    def test_two_targets_seventy_one_preserved(self):
        _, after = b.dictionary(self.output)
        changes = [a['name'] for a,z in zip(self.textures, after) if a['native_sha256'] != z['native_sha256']]
        self.assertEqual(set(changes), set(b.TARGETS))
        self.assertEqual(len(self.output), 3476648)

    def test_deterministic(self):
        self.assertEqual(b.assemble(self.source,self.replacements,b.make_plan(self.source,self.replacements)),self.output)

    def test_reject_single_texture_as_dictionary(self):
        self.reject_source((b.ROOT/'work/simple_expanded_candidate_003/assets/fe_font_simple.txd').read_bytes())

    def test_reject_dictionary_as_native(self):
        with self.assertRaises(ValueError): b.native(self.source)

    def test_reject_missing_target(self):
        with self.assertRaises(ValueError): b.make_plan(self.source,{'fe_font_simple':self.replacements['fe_font_simple']})

    def test_reject_unknown_target(self):
        with self.assertRaises(ValueError): b.make_plan(self.source,{**self.replacements,'bogus':b''})

    def test_reject_swapped_family(self):
        with self.assertRaises(ValueError): b.make_plan(self.source,dict(zip(self.replacements,reversed(list(self.replacements.values())))))

    def test_reject_trailing_bytes(self): self.reject_source(self.source+b'\0')
    def test_reject_truncated_outer(self): self.reject_source(self.source[:-1])
    def test_reject_bad_count(self):
        x=bytearray(self.source);struct.pack_into('<I',x,24,72);self.reject_source(x)
    def test_reject_device_field_change(self):
        x=bytearray(self.source);struct.pack_into('<H',x,26,1);self.reject_source(x)
    def test_reject_outer_length(self):
        x=bytearray(self.source);struct.pack_into('<I',x,4,len(x));self.reject_source(x)
    def test_reject_nested_length(self):
        x=bytearray(self.source);struct.pack_into('<I',x,self.textures[0]['start']+16,0xffffffff);self.reject_source(x)
    def test_reject_duplicate_names(self):
        x=bytearray(self.source);a,z=self.textures[:2];x[z['start']+32:z['start']+64]=x[a['start']+32:a['start']+64];self.reject_source(x)
    def test_reject_unterminated_name(self):
        x=bytearray(self.source);p=self.textures[0]['start']+32;x[p:p+32]=b'X'*32;self.reject_source(x)
    def test_reject_mip_count(self):
        x=bytearray(self.source);x[self.textures[0]['start']+109]=2;self.reject_source(x)
    def test_reject_wrong_payload_size(self):
        x=bytearray(self.source);p=self.textures[0]['start']+112;struct.pack_into('<I',x,p,b.u32(x,p)-16);self.reject_source(x)
    def test_reject_non_bc3(self):
        x=bytearray(self.source);x[self.textures[0]['start']+111]=14;self.reject_source(x)
    def test_reject_wrong_platform(self):
        x=bytearray(self.source);struct.pack_into('<I',x,self.textures[0]['start']+24,8);self.reject_source(x)
    def test_reject_wrong_version(self):
        x=bytearray(self.source);struct.pack_into('<I',x,8,0);self.reject_source(x)
    def test_reject_protected_native_filter(self):
        r=dict(self.replacements);x=bytearray(r['fe_font_simple']);x[28]^=1;r['fe_font_simple']=bytes(x)
        with self.assertRaises(ValueError): b.make_plan(self.source,r)
    def test_reject_changed_original_pixels(self):
        r=dict(self.replacements);x=bytearray(r['fe_font_simple']);x[116]^=1;r['fe_font_simple']=bytes(x)
        with self.assertRaises(ValueError): b.make_plan(self.source,r)
    def test_reject_plan_output_overlap(self):
        p=copy.deepcopy(self.plan);p[2]['output_offset']-=1
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,p)
    def test_reject_plan_source_overlap(self):
        p=copy.deepcopy(self.plan);p[2]['source_offset']-=1
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,p)
    def test_reject_plan_output_gap(self):
        p=copy.deepcopy(self.plan);p[2]['output_offset']+=1
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,p)
    def test_reject_plan_missing_tail(self):
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,self.plan[:-1])
    def test_reject_plan_extra_writer(self):
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,self.plan+[self.plan[-1]])
    def test_reject_plan_bad_hash(self):
        p=copy.deepcopy(self.plan);p[2]['output_sha256']='0'*64
        with self.assertRaises(ValueError): b.assemble(self.source,self.replacements,p)
    def test_reject_unexplained_non_target_write(self):
        x=bytearray(self.output);x[self.textures[0]['start']+116]^=1
        with self.assertRaises(ValueError): b.verify_plan(self.source,bytes(x),self.replacements,self.plan)
    def test_reject_unexplained_output_tail(self):
        with self.assertRaises(ValueError): b.verify_plan(self.source,self.output+b'\0',self.replacements,self.plan)
    def test_reject_unreviewed_freeze(self):
        with self.assertRaises(ValueError): b.build({'status':'PENDING_REVIEW'})
    def test_source_abc_validation(self):
        for family in ('simple','ornate'):
            raw=(b.ROOT/f'work/{family}_expanded_candidate_003/assets/fe_font_{family}.abc').read_bytes()
            self.assertGreater(len(b.abc(raw)[0]),225)
    def test_reject_abc_tail(self):
        raw=(b.ROOT/'work/simple_expanded_candidate_003/assets/fe_font_simple.abc').read_bytes()
        with self.assertRaises(ValueError):b.abc(raw+b'\0')
    def test_reject_abc_nonfinite_uv(self):
        raw=bytearray((b.ROOT/'work/simple_expanded_candidate_003/assets/fe_font_simple.abc').read_bytes());struct.pack_into('<f',raw,28,float('nan'))
        with self.assertRaises(ValueError):b.abc(raw)
    def test_reject_abc_duplicate_codes(self):
        raw=bytearray((b.ROOT/'work/simple_expanded_candidate_003/assets/fe_font_simple.abc').read_bytes());raw[98:100]=raw[74:76]
        with self.assertRaises(ValueError):b.abc(raw)

    def final_fixture(self, family='simple'):
        d=b.ROOT/f'work/{family}_expanded_candidate_004/assets'
        m=json.loads((d/'manifest.json').read_text(encoding='utf-8'))
        names=[f'fe_font_{family}.abc',f'fe_font_{family}.txd',f'fe_font_{family}.native_texture.bin','atlas.bc3','glyph_map.json']
        assets={n:(d/n).read_bytes() for n in names}
        src=next(t for t in self.textures if t['name']=='fe_font_'+family)
        return assets,m,self.source[src['start']:src['end']]
    def test_final004_fonts_match_glyph_sources(self):
        for family in ('simple','ornate'):
            assets,m,source=self.final_fixture(family)
            self.assertEqual(b.validate_font(family,assets,m,source)['records'],937 if family=='simple' else 553)
    def test_reject_abc003_with_glyphmap004(self):
        a,m,s=self.final_fixture();a['fe_font_simple.abc']=(b.ROOT/'work/simple_expanded_candidate_003/assets/fe_font_simple.abc').read_bytes()
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)
    def test_reject_mismatched_glyph_character(self):
        a,m,s=self.final_fixture();g=json.loads(a['glyph_map.json']);g[-1]['character']='?';a['glyph_map.json']=b.js(g)
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)
    def test_reject_mismatched_new_sample(self):
        a,m,s=self.final_fixture();g=json.loads(a['glyph_map.json']);g[-1]['sample'][0]+=1;a['glyph_map.json']=b.js(g)
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)
    def test_reject_overlapping_glyph_cells(self):
        a,m,s=self.final_fixture();g=json.loads(a['glyph_map.json']);g[-1]['allocation']=g[-2]['allocation'];a['glyph_map.json']=b.js(g)
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)
    def test_reject_native_atlas_mismatch(self):
        a,m,s=self.final_fixture();x=bytearray(a['atlas.bc3']);x[-1]^=1;a['atlas.bc3']=bytes(x)
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)
    def test_reject_standalone_wrong_family(self):
        a,m,s=self.final_fixture();a['fe_font_simple.txd']=(b.ROOT/'work/ornate_expanded_candidate_004/assets/fe_font_ornate.txd').read_bytes()
        with self.assertRaises(ValueError):b.validate_font('simple',a,m,s)

if __name__=='__main__': unittest.main(verbosity=2)
