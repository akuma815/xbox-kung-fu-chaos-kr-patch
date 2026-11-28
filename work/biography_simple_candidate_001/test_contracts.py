"""Controlled fixture regression tests; separate from current-asset verification."""
import copy
import io
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
sys.dont_write_bytecode = True
from PIL import Image, ImageFont
import build_candidate as b


def rec(code, v0=.125, v1=.25):
    return struct.pack('<4f3hH',.125,v0,.25,v1,0,18,18,code)


def abc(rs):
    h=bytearray(28);struct.pack_into('<I',h,24,len(rs))
    return bytes(h)+b''.join(rs)


def native(height=1024):
    payload=bytes(512*height)
    h=bytearray(116)
    struct.pack_into('<3I',h,0,21,len(payload)+116,0x0c02ffff)
    struct.pack_into('<3I',h,12,1,len(payload)+92,0x0c02ffff)
    struct.pack_into('<I',h,24,5)
    h[32:46]=b'fe_font_simple'
    struct.pack_into('<IHHHHBBBBI',h,96,1280,1,0,512,height,32,1,4,15,len(payload))
    return bytes(h)+payload+struct.pack('<3I',3,0,0x0c02ffff)


def preserved_fixture():
    original=[rec(0)]+[rec(c) for c in range(32,256)]
    base=[]
    for r in original:
        rr=bytearray(r)
        for off in (4,12):struct.pack_into('<f',rr,off,struct.unpack_from('<f',r,off)[0]/4)
        base.append(bytes(rr))
    base += [rec(0xac00+i,.5,.6) for i in range(261)]
    return original,base


class FormatAndCoverageContracts(unittest.TestCase):
    def test_abc_valid_fixture(self):
        r=[rec(0),rec(32),rec(65),rec(0xac00)]
        self.assertEqual(b.records(abc(r)),r)

    def test_abc_truncation_and_count_fail_closed(self):
        data=abc([rec(0),rec(32)])
        for bad in (data[:27],data[:-1],data+b'\0',bytes(28)):
            with self.assertRaises(ValueError):b.records(bad)

    def test_duplicate_and_unsorted_codes_fail(self):
        for r in ([rec(0),rec(65),rec(65)],[rec(0),rec(65),rec(32)]):
            with self.assertRaisesRegex(ValueError,'Unsorted/duplicate'):b.records(abc(r))

    def test_lookup_is_exact_and_missing_never_uses_fallback(self):
        rs=[rec(0),rec(32),rec(65),rec(0xac00)]
        for c in (32,65,0xac00):self.assertEqual(b.cp(b.strict_lookup(rs,c)),c)
        for c in (0,31,33,66,0xabff,65535):
            with self.assertRaisesRegex(ValueError,'fallback forbidden'):b.strict_lookup(rs,c)

    def test_native_valid_fixture(self):
        for h in (256,1024):self.assertEqual(b.parse_native(native(h)),(512,h,bytes(512*h)))

    def test_native_short_long_and_integer_overflow_rejected(self):
        n=native()
        large=bytearray(n);struct.pack_into('<I',large,4,0xffffffff)
        for bad in (n[:-1],n+b'\0',bytes(large)):
            with self.assertRaises(ValueError):b.parse_native(bad)

    def test_native_declared_size_mip_and_platform_rejected(self):
        n=native()
        for offset,fmt,value in ((112,'<I',512*1024+16),(109,'<B',2),(24,'<I',9),(106,'<H',512)):
            bad=bytearray(n);struct.pack_into(fmt,bad,offset,value)
            with self.assertRaises(ValueError):b.parse_native(bytes(bad))

    def test_native_extension_overlap_rejected(self):
        bad=bytearray(native());struct.pack_into('<I',bad,16,len(bad)-24)
        with self.assertRaises(ValueError):b.parse_native(bytes(bad))

    def test_chunk_walk_requires_complete_nonoverlap(self):
        data=struct.pack('<3I',1,4,0)+b'abcd'+struct.pack('<3I',3,0,0)
        self.assertEqual([(x[0],x[1],x[2]) for x in b.chunks(data,0,len(data))],[(1,0,16),(3,16,28)])
        for start,end in ((-1,len(data)),(0,len(data)+1),(1,len(data)),(0,len(data)-1)):
            with self.assertRaises(ValueError):b.chunks(data,start,end)

    def test_original_and_inherited_records_preserve_exactly(self):
        old,base=preserved_fixture();final=[base[0]]+sorted(base[1:]+[rec(0xd700)],key=b.cp)
        b.validate_preserved_records(old,base,final)

    def test_original_code_reassignment_rejected(self):
        old,base=preserved_fixture();bad=list(old);bad[10]=rec(1000)
        with self.assertRaisesRegex(ValueError,'Original character'):b.validate_preserved_records(bad,base,base)

    def test_original_uv_and_metrics_mutation_rejected(self):
        old,base=preserved_fixture()
        for offset,fmt,value in ((4,'<f',.03126),(8,'<f',.3),(18,'<h',17),(22,'<H',999)):
            bad=list(base);r=bytearray(bad[20]);struct.pack_into(fmt,r,offset,value);bad[20]=bytes(r)
            with self.assertRaises(ValueError):b.validate_preserved_records(old,bad,bad)

    def test_inherited_deletion_or_mutation_rejected(self):
        old,base=preserved_fixture()
        final=list(base);final[-1]=rec(b.cp(base[-1]),.4,.6)
        for bad in (base[:-1],final,[rec(65535)]+base[1:]):
            with self.assertRaises(ValueError):b.validate_preserved_records(old,base,bad)

    def test_nonfinite_outside_and_inverted_uv_rejected(self):
        for v0,v1 in ((float('nan'),.5),(-.1,.2),(.2,1.1),(.8,.2)):
            with self.assertRaises(ValueError):b.crop_rect(rec(65,v0,v1))

    def test_capacity_boundary_and_block_alignment(self):
        self.assertEqual(b.slot_xy(0),(0,256));self.assertEqual(b.slot_xy(674),(480,984))
        for i in (-1,675,700,1.5):
            with self.assertRaises(ValueError):b.slot_xy(i)
        self.assertTrue(all(x%4==y%4==0 for x,y in map(b.slot_xy,range(675))))

    def test_expected_write_valid_and_untouched_bytes(self):
        source=bytes(512*1024);data=bytes([17])*(20*28)
        writes=b.planned_cell_writes(source,261,data,0xac01)
        final=b.apply_writes(source,writes)
        affected=set()
        for w in writes:
            self.assertEqual(final[w['offset']:w['offset']+w['length']],w['data'])
            affected.update(range(w['offset'],w['offset']+w['length']))
        self.assertEqual(len(affected),560)
        self.assertEqual(sum(a!=z for a,z in zip(source,final)),560)

    def test_overlapping_writers_rejected(self):
        source=bytes(512*1024);writes=b.planned_cell_writes(source,261,bytes(560),0xac01)
        with self.assertRaisesRegex(ValueError,'Overlapping'):b.apply_writes(source,writes+[writes[0]])

    def test_protected_region_out_of_bounds_and_source_drift_rejected(self):
        source=bytes(512*1024);good=b.planned_cell_writes(source,261,bytes(560),0xac01)[0]
        for changes in ({'offset':0},{'offset':len(source)},{'expected_sha256':'0'*64},{'data':b''}):
            bad=good|changes
            with self.assertRaises(ValueError):b.apply_writes(source,[bad])

    def test_cell_payload_size_rejected(self):
        for source,payload in ((bytes(512*1024),bytes(559)),(bytes(16),bytes(560))):
            with self.assertRaises(ValueError):b.planned_cell_writes(source,261,payload,0xac01)

    def test_raster_missing_cmap_rejected_before_font_call(self):
        for cmap in ({},{0xac00:'.notdef'}):
            with self.assertRaisesRegex(ValueError,'Missing CMAP'):b.raster(None,0xac00,cmap)

    def test_empty_raster_rejected(self):
        class EmptyDraw:
            def text(self,*args,**kwargs):pass
        with patch.object(b.ImageDraw,'Draw',return_value=EmptyDraw()):
            with self.assertRaisesRegex(ValueError,'Empty raster'):b.raster(None,0xac00,{0xac00:'fixture'})

    def test_oversized_raster_rejected(self):
        class OversizedDraw:
            def __init__(self,image):self.image=image
            def text(self,*args,**kwargs):self.image.putalpha(255)
        with patch.object(b.ImageDraw,'Draw',side_effect=OversizedDraw):
            with self.assertRaisesRegex(ValueError,'Clipped raster'):b.raster(None,0xac00,{0xac00:'fixture'})

    def test_bc3_fixture_dimensions_and_reproducibility(self):
        tile=Image.new('RGBA',(20,28),(255,255,255,255))
        payload=b.encode_bc3(tile)
        self.assertEqual(len(payload),560);self.assertEqual(payload,b.encode_bc3(tile))
        decoded=Image.frombytes('RGBA',(20,28),payload,'bcn',3)
        self.assertEqual(decoded.getchannel('A').getextrema(),(255,255))
        with self.assertRaises(ValueError):b.encode_bc3(Image.new('RGBA',(19,28)))

    def test_source_hash_guard(self):
        with self.assertRaisesRegex(ValueError,'Input identity mismatch'):b.checked(Path(__file__),'0'*64)

    def test_output_collision_escape_and_unsafe_names_rejected_before_write(self):
        with self.assertRaises(FileExistsError):b.write_outputs(b.HERE/'assets',{})
        with self.assertRaises(ValueError):b.write_outputs(b.ROOT/'outside',{})
        with self.assertRaises(ValueError):b.write_outputs(b.HERE/'never_created',{'../escape':b'a'})
        self.assertFalse((b.HERE/'never_created').exists())


if __name__=='__main__':unittest.main(verbosity=2)
