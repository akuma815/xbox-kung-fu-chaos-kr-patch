"""Controlled positive/negative fixtures, frozen before final artifact generation."""
import json, struct, sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
from PIL import Image
import build_candidate as b
import verify_independent as v

def record(c,v0=.125,v1=.25):return struct.pack('<4f3hH',.125,v0,.25,v1,0,18,18,c)
def abc(rs):
    h=bytearray(28);struct.pack_into('<I',h,24,len(rs));return bytes(h)+b''.join(rs)
def native(height=1024):
    payload=bytes(512*height);h=bytearray(116)
    struct.pack_into('<III',h,0,21,len(payload)+116,0xc02ffff);struct.pack_into('<III',h,12,1,len(payload)+92,0xc02ffff)
    struct.pack_into('<I',h,24,5);h[32:46]=b'fe_font_simple'
    struct.pack_into('<IHHHHBBBBI',h,96,1280,1,0,512,height,32,1,4,15,len(payload))
    return bytes(h)+payload+struct.pack('<III',3,0,0xc02ffff)
def preservation_fixture():
    original=[record(0)]+[record(c) for c in range(32,256)];base=[]
    for r in original:
        q=bytearray(r)
        for off in (4,12):struct.pack_into('<f',q,off,struct.unpack_from('<f',r,off)[0]/4)
        base.append(bytes(q))
    base += [record(0xac00+i) for i in range(528)]
    return original,base

class Contracts(unittest.TestCase):
    def test_abc_positive(self):
        r=[record(0),record(32),record(65),record(0xac00)];self.assertEqual(b.records(abc(r)),r)
    def test_abc_extents_reject(self):
        data=abc([record(0),record(32)])
        for x in (data[:-1],data+b'0',data[:20],bytes(28)):
            with self.assertRaises(ValueError):b.records(x)
    def test_abc_unsorted_duplicate_reject(self):
        for rs in ([record(0),record(65),record(65)],[record(0),record(65),record(32)]):
            with self.assertRaises(ValueError):b.records(abc(rs))
    def test_strict_lookup_no_fallback(self):
        rs=[record(0),record(32),record(65),record(0xac00)]
        for c in (32,65,0xac00):self.assertEqual(b.cp(b.strict_lookup(rs,c)),c)
        for c in (0,31,33,66,65535):
            with self.assertRaisesRegex(ValueError,'fallback forbidden'):b.strict_lookup(rs,c)
    def test_native_valid(self):
        for h in (256,1024):self.assertEqual(b.parse_native(native(h)),(512,h,bytes(512*h)))
    def test_native_extents_and_header_fail_closed(self):
        n=native()
        cases=[n[:-1],n+b'0']
        for off,fmt,val in ((4,'<I',0xffffffff),(112,'<I',524304),(109,'<B',2),(24,'<I',9),(106,'<H',512)):
            bad=bytearray(n);struct.pack_into(fmt,bad,off,val);cases.append(bytes(bad))
        for bad in cases:
            with self.assertRaises(ValueError):b.parse_native(bad)
    def test_original_and_inherited_preservation(self):
        old,base=preservation_fixture();b.validate_preserved_records(old,base,base+[record(0xd700)])
    def test_inherited_mutation_deletion_reject(self):
        old,base=preservation_fixture();bad=list(base);bad[-1]=record(b.cp(base[-1]),.3,.6)
        for final in (base[:-1],bad,[record(999)]+base[1:]):
            with self.assertRaises(ValueError):b.validate_preserved_records(old,base,final)
    def test_original_wrong_H_minus_1_scaling_reject(self):
        old,base=preservation_fixture();wrong=[]
        for r in old:
            q=bytearray(r)
            for off in (4,12):struct.pack_into('<f',q,off,struct.unpack_from('<f',r,off)[0]*255/1023)
            wrong.append(bytes(q))
        wrong+=base[225:]
        with self.assertRaisesRegex(ValueError,r'H\*V'):b.validate_preserved_records(old,wrong,wrong)
    def test_capacity_boundary_and_overflow(self):
        b.check_capacity(528,147);b.check_capacity(675,0)
        for a,z in ((528,148),(675,1),(-1,2),(528,-1),(1.5,1)):
            with self.assertRaises(ValueError):b.check_capacity(a,z)
        self.assertEqual(b.slot_xy(674),(480,984))
        for i in (-1,675,1000,1.5):
            with self.assertRaises(ValueError):b.slot_xy(i)
    def test_append_writes_and_untouched_bytes(self):
        source=bytes(524288);writes=b.planned_cell_writes(source,528,bytes([17])*560,0xac00);out=b.apply_writes(source,writes)
        self.assertEqual(sum(a!=z for a,z in zip(source,out)),560)
        self.assertEqual(out[:131072],source[:131072])
    def test_inherited_append_cell_write_reject(self):
        source=bytes(524288)
        for slot in (0,260,261,527):
            with self.assertRaisesRegex(ValueError,'Protected inherited'):b.apply_writes(source,b.planned_cell_writes(source,slot,bytes(560),0xac00))
    def test_writer_overlap_source_hash_and_range_reject(self):
        source=bytes(524288);writes=b.planned_cell_writes(source,528,bytes(560),0xac00)
        with self.assertRaisesRegex(ValueError,'Overlapping'):b.apply_writes(source,writes+[writes[0]])
        for mod in ({'offset':0},{'offset':524288},{'expected_sha256':'0'*64},{'data':b''},{'length':81}):
            with self.assertRaises(ValueError):b.apply_writes(source,[writes[0]|mod])
    def test_missing_cmap_reject(self):
        for cm in ({},{0xac00:'.notdef'}):
            with self.assertRaisesRegex(ValueError,'Missing CMAP'):b.raster(None,0xac00,cm)
    def test_empty_and_clipped_rasters_reject(self):
        class Empty:
            def text(self,*a,**kw):pass
        class Full:
            def __init__(self,im):self.im=im
            def text(self,*a,**kw):self.im.putalpha(255)
        with patch.object(b.ImageDraw,'Draw',return_value=Empty()):
            with self.assertRaisesRegex(ValueError,'Empty raster'):b.raster(None,0xac00,{0xac00:'x'})
        with patch.object(b.ImageDraw,'Draw',side_effect=Full):
            with self.assertRaisesRegex(ValueError,'Clipped raster'):b.raster(None,0xac00,{0xac00:'x'})
    def test_source_guard(self):
        with self.assertRaisesRegex(ValueError,'Input identity mismatch'):b.checked(Path(__file__),'0'*64)
    def test_output_collision_and_escape_reject_before_write(self):
        with patch.object(Path,'exists',return_value=True):
            with self.assertRaises(FileExistsError):b.write_outputs(b.HERE/'never_written',{})
        with self.assertRaises(ValueError):b.write_outputs(b.ROOT/'outside',{})
        with self.assertRaises(ValueError):b.write_outputs(b.HERE/'never_written',{'../escape':b'1'})
        self.assertFalse((b.HERE/'never_written').exists())
    def test_demand_representation_mismatch_reject(self):
        b.repertoire(dict(characters=' A',codepoints=['U+0020','U+0041'],count=2))
        for x in (dict(characters='B',codepoints=['U+0041'],count=1),dict(characters='AA',codepoints=['U+0041','U+0041'],count=2),dict(characters='\n',codepoints=['U+000A'],count=1)):
            with self.assertRaises(ValueError):b.repertoire(x)
    def test_full_RGBA_decoder_handcrafted_alpha8_color4(self):
        indices=sum((j%8)<<(3*j) for j in range(16));colors=sum((j%4)<<(2*j) for j in range(16))
        block=bytes((255,0))+indices.to_bytes(6,'little')+struct.pack('<HHI',0xf800,0x001f,colors)
        raw=v.decode_bc3(block,4,4);alpha=[255,0,218,182,145,109,72,36];rgb=[(255,0,0),(0,0,255),(170,0,85),(85,0,170)]
        self.assertEqual(raw,b''.join(bytes((*rgb[j%4],alpha[j%8])) for j in range(16)))
    def test_full_RGBA_decoder_handcrafted_alpha6_reversed_color(self):
        indices=sum((j%8)<<(3*j) for j in range(16));colors=sum((j%4)<<(2*j) for j in range(16))
        block=bytes((0,255))+indices.to_bytes(6,'little')+struct.pack('<HHI',0x001f,0xf800,colors)
        raw=v.decode_bc3(block,4,4);alpha=[0,255,51,102,153,204,0,255];rgb=[(0,0,255),(255,0,0),(85,0,170),(170,0,85)]
        self.assertEqual(raw,b''.join(bytes((*rgb[j%4],alpha[j%8])) for j in range(16)))
    def test_bc3_bad_dimensions_fail(self):
        for blob,w,h in ((bytes(15),4,4),(bytes(16),3,4),(b'',0,4)):
            with self.assertRaises(AssertionError):v.decode_bc3(blob,w,h)
    def test_bc3_encoder_reproducible(self):
        tile=Image.new('RGBA',(20,28),(255,255,255,255));x=b.encode_bc3(tile)
        self.assertEqual(x,b.encode_bc3(tile));self.assertEqual(len(x),560)
        self.assertEqual(v.decode_bc3(x,20,28),tile.tobytes())
        with self.assertRaises(ValueError):b.encode_bc3(Image.new('RGBA',(19,28)))
    def test_actual_WU_HV_support_not_endpoint_scaled(self):
        r=struct.pack('<4f3hH',0,984/1023,19/511,1008/1023,0,18,18,0xac00)
        self.assertEqual(b.linear_support(r),v.support(r));self.assertEqual(v.support(r),(0,984,20,1010))
    def test_frozen_code_guard(self):
        with patch.object(b,'checked',side_effect=ValueError('Input identity mismatch')):
            with self.assertRaises(ValueError):b.frozen_inputs()
if __name__=='__main__':unittest.main(verbosity=2)
