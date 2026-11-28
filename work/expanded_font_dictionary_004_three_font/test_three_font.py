import copy
import json
import struct
import unittest
import build_three_font as m
b=m.b

class ThreeFontContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source,_=b.bind_source();cls.replacements={}
        for family in ('simple','ornate','system'):
            path=f'work/{family}_expanded_candidate_004/assets' if family!='system' else 'work/font_expanded_candidates_002/system'
            cls.replacements['fe_font_'+family]=(b.ROOT/path/f'fe_font_{family}.native_texture.bin').read_bytes()
        cls.plan=m.plan(cls.source,cls.replacements);cls.output=m.assemble(cls.source,cls.replacements,cls.plan)
    def test_three_changes_seventy_preserved(self):
        _,a=b.dictionary(self.source);_,z=b.dictionary(self.output)
        self.assertEqual(sum(x['native_sha256']==y['native_sha256'] for x,y in zip(a,z)),70)
        self.assertEqual({x['name'] for x,y in zip(a,z) if x['native_sha256']!=y['native_sha256']},set(m.TARGETS))
        self.assertEqual(len(self.output),3607720)
    def test_all_three_must_be_supplied(self):
        r=dict(self.replacements);del r['fe_font_system']
        with self.assertRaises(ValueError):m.plan(self.source,r)
    def test_unknown_replacement_rejected(self):
        with self.assertRaises(ValueError):m.plan(self.source,{**self.replacements,'extra':b''})
    def test_system_wrong_family_rejected(self):
        r=dict(self.replacements);r['fe_font_system']=r['fe_font_simple']
        with self.assertRaises(ValueError):m.plan(self.source,r)
    def test_system_wrong_header_rejected(self):
        r=dict(self.replacements);x=bytearray(r['fe_font_system']);x[28]^=1;r['fe_font_system']=bytes(x)
        with self.assertRaises(ValueError):m.plan(self.source,r)
    def test_system_wrong_payload_rejected(self):
        r=dict(self.replacements);x=bytearray(r['fe_font_system']);x[116]^=1;r['fe_font_system']=bytes(x)
        with self.assertRaises(ValueError):m.plan(self.source,r)
    def test_plan_overlap_rejected(self):
        p=copy.deepcopy(self.plan);p[2]['output_offset']-=1
        with self.assertRaises(ValueError):m.assemble(self.source,self.replacements,p)
    def test_plan_source_offset_rejected(self):
        p=copy.deepcopy(self.plan);p[2]['source_offset']+=1
        with self.assertRaises(ValueError):m.assemble(self.source,self.replacements,p)
    def test_plan_extra_tail_rejected(self):
        with self.assertRaises(ValueError):m.assemble(self.source,self.replacements,self.plan+[self.plan[-1]])
    def test_output_extra_tail_rejected(self):
        with self.assertRaises(ValueError):m.verify(self.source,self.output+b'\0',self.replacements,self.plan)
    def test_output_protected_pixel_rejected(self):
        x=bytearray(self.output);x[28+116]^=1
        with self.assertRaises(ValueError):m.verify(self.source,bytes(x),self.replacements,self.plan)
    def test_dictionary_in_native_slot_rejected(self):
        r=dict(self.replacements);r['fe_font_system']=self.output
        with self.assertRaises(ValueError):m.plan(self.source,r)
    def test_repeat_in_memory_exact(self):
        self.assertEqual(m.assemble(self.source,self.replacements,m.plan(self.source,self.replacements)),self.output)
    def test_unreviewed_binding_rejected(self):
        with self.assertRaises(ValueError):m.build({'status':'PENDING_SYSTEM_REVIEW'})

if __name__=='__main__':unittest.main(verbosity=2)
