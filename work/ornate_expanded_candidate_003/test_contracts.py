"""Controlled positive/boundary/negative fixtures. No game or prior artifact writes."""
import copy,io,json,struct,unittest
from pathlib import Path
from unittest.mock import patch
import build_candidate as b
from PIL import Image

def rec(code,v=.125,V=.25):return struct.pack('<4f3hH',.125,v,.25,V,0,26,26,code)
def abc(rs):
    h=bytearray(28);struct.pack_into('<I',h,24,len(rs));return bytes(h)+b''.join(rs)
def native(height=2048):
    payload=bytes(512*height);h=bytearray(116)
    struct.pack_into('<3I',h,0,21,len(payload)+116,0x0c02ffff)
    struct.pack_into('<3I',h,12,1,len(payload)+92,0x0c02ffff)
    struct.pack_into('<I',h,24,5);h[32:46]=b'fe_font_ornate'
    struct.pack_into('<IHHHHBBBBI',h,96,1280,1,0,512,height,32,1,4,15,len(payload))
    return bytes(h)+payload+struct.pack('<3I',3,0,0x0c02ffff)
def fixture():
    old=[rec(127)]+[rec(c) for c in range(32,256)];base=[]
    for r in old:
        rr=bytearray(r)
        for offset in (4,12):struct.pack_into('<f',rr,offset,struct.unpack_from('<f',r,offset)[0]/2)
        base.append(bytes(rr))
    base += [rec(0xac00+i,.5,.6) for i in range(143)]
    final=[b.scaled_record(r,1024) for r in base]
    return old,base,final

class Contracts(unittest.TestCase):
    def test_valid_abc_round_trip(self):
        rows=[rec(127),rec(32),rec(65),rec(0xac00)]
        self.assertEqual(b.records(abc(rows)),rows)
    def test_truncated_extended_zero_abc(self):
        good=abc([rec(127),rec(32)])
        for bad in (good[:27],good[:-1],good+b'\0',bytes(28)):
            with self.assertRaises(ValueError):b.records(bad)
    def test_duplicate_unsorted_code_rejection(self):
        for rows in ([rec(127),rec(65),rec(65)],[rec(127),rec(65),rec(32)]):
            with self.assertRaises(ValueError):b.records(abc(rows))
    def test_exact_lookup_and_missing_is_not_fallback(self):
        rows=[rec(127),rec(32),rec(65),rec(0xac00)]
        for c in (32,65,0xac00):self.assertEqual(b.cp(b.strict_lookup(rows,c)),c)
        for c in (0,31,33,66,127,0xabff,65535):
            with self.assertRaisesRegex(ValueError,'fallback forbidden'):b.strict_lookup(rows,c)
    def test_native_valid_three_geometries(self):
        for h in (512,1024,2048):self.assertEqual(b.parse_native(native(h)),(512,h,bytes(512*h)))
    def test_native_lengths_fail_closed(self):
        n=native();bad=bytearray(n);struct.pack_into('<I',bad,4,0xffffffff)
        for x in (n[:-1],n+b'\0',bytes(bad)):
            with self.assertRaises(ValueError):b.parse_native(x)
    def test_native_unexpected_format_mip_width_height_payload(self):
        n=native()
        for offset,fmt,value in ((24,'<I',9),(104,'<H',1024),(106,'<H',2047),(109,'<B',2),(111,'<B',14),(112,'<I',1048576+16)):
            bad=bytearray(n);struct.pack_into(fmt,bad,offset,value)
            with self.assertRaises(ValueError):b.parse_native(bytes(bad))
    def test_native_extension_overlap(self):
        bad=bytearray(native());struct.pack_into('<I',bad,16,len(bad)-24)
        with self.assertRaises(ValueError):b.parse_native(bytes(bad))
    def test_chunks_nonoverlap_and_bounds(self):
        data=struct.pack('<3I',1,4,0)+b'abcd'+struct.pack('<3I',3,0,0)
        self.assertEqual([(v[0],v[1],v[2]) for v in b.chunks(data,0,len(data))],[(1,0,16),(3,16,28)])
        for a,z in ((-1,len(data)),(0,len(data)+1),(1,len(data)),(0,len(data)-1)):
            with self.assertRaises(ValueError):b.chunks(data,a,z)
    def test_source_and_inherited_preservation(self):
        old,base,final=fixture();b.validate_preserved_records(old,base,final)
    def test_source_reassignment_rejected(self):
        old,base,final=fixture();old[10]=rec(1234)
        with self.assertRaises(ValueError):b.validate_preserved_records(old,base,final)
    def test_original_or_inherited_metric_uv_deletion_mutation_rejected(self):
        old,base,final=fixture()
        for i in (0,10,300):
            for offset,fmt,value in ((4,'<f',.0401),(8,'<f',.3),(18,'<h',25),(22,'<H',65000)):
                bad=list(final);r=bytearray(bad[i]);struct.pack_into(fmt,r,offset,value);bad[i]=bytes(r)
                with self.assertRaises(ValueError):b.validate_preserved_records(old,base,bad)
        with self.assertRaises(ValueError):b.validate_preserved_records(old,base,final[:-1])
    def test_height_minus_one_scaling_is_rejected(self):
        old,base,final=fixture();bad=list(final)
        for i in range(225):
            r=bytearray(old[i])
            for offset in (4,12):struct.pack_into('<f',r,offset,struct.unpack_from('<f',r,offset)[0]*511/2047)
            bad[i]=bytes(r)
        with self.assertRaises(ValueError):b.validate_preserved_records(old,base,bad)
    def test_sampling_support_does_not_use_height_minus_one_crop(self):
        r=rec(65,.25,.75);nr=b.scaled_record(r,512)
        self.assertEqual(b.linear_support(r,512),b.linear_support(nr,2048))
        self.assertNotEqual(round(.75*511),round(struct.unpack_from('<f',nr,12)[0]*2047))
    def test_nonfinite_inverted_outside_uv(self):
        for a,z in ((float('nan'),.5),(-.1,.2),(.2,1.1),(.8,.2)):
            with self.assertRaises(ValueError):b.validate_uv(rec(65,a,z))
    def test_capacity_first_last_overflow(self):
        self.assertEqual(b.slot_xy(0),(0,512));self.assertEqual(b.slot_xy(755),(476,1988))
        for i in (-1,756,1000,1.5):
            with self.assertRaises(ValueError):b.slot_xy(i)
        self.assertTrue(all(x%4==y%4==0 for x,y in map(b.slot_xy,range(756))))
        r=b.new_record(755,0xd7a3);b.validate_uv(r)
        support=b.linear_support(r);self.assertLessEqual(support[3],2048)
    def test_all_capacity_cells_disjoint_and_within_atlas(self):
        blocks=set()
        for slot in range(756):
            x,y=b.slot_xy(slot);self.assertLessEqual(x+28,512);self.assertLessEqual(y+36,2048)
            cell={(yy*128+xx)*16 for yy in range(y//4,(y+36)//4) for xx in range(x//4,(x+28)//4)}
            self.assertFalse(blocks&cell);blocks|=cell
        self.assertEqual(len(blocks),756*63)
    def test_planned_writes_untouched_template(self):
        source=bytes(1048576);data=bytes([17])*(28*36)
        writes=b.planned_cell_writes(source,143,data,0xac01);result=b.apply_writes(source,writes)
        self.assertEqual(sum(a!=z for a,z in zip(source,result)),1008)
        self.assertEqual(len(writes),9)
        for w in writes:self.assertEqual(result[w['offset']:w['offset']+w['length']],w['data'])
    def test_overlapping_writers(self):
        source=bytes(1048576);writes=b.planned_cell_writes(source,143,bytes(1008),0xac01)
        with self.assertRaises(ValueError):b.apply_writes(source,writes+[writes[0]])
    def test_protected_source_out_of_bounds_expected_byte_drift(self):
        source=bytes(1048576);good=b.planned_cell_writes(source,143,bytes(1008),0xac01)[0]
        for changes in ({'offset':0},{'offset':1048576},{'expected_sha256':'0'*64},{'data':b''}):
            with self.assertRaises(ValueError):b.apply_writes(source,[good|changes])
    def test_invalid_cell_payload(self):
        for source,payload in ((bytes(1048576),bytes(1007)),(bytes(16),bytes(1008))):
            with self.assertRaises(ValueError):b.planned_cell_writes(source,143,payload,0xac01)
    def test_missing_cmap_notdef(self):
        for cmap in ({},{0xac00:'.notdef'}):
            with self.assertRaises(ValueError):b.raster(None,0xac00,cmap)
    def test_empty_raster(self):
        class Draw:
            def text(self,*a,**k):pass
        with patch.object(b.ImageDraw,'Draw',return_value=Draw()):
            with self.assertRaisesRegex(ValueError,'Empty raster'):b.raster(None,0xac00,{0xac00:'fixture'})
    def test_overflowing_raster(self):
        class Draw:
            def __init__(self,image):self.image=image
            def text(self,*a,**k):self.image.putalpha(255)
        with patch.object(b.ImageDraw,'Draw',side_effect=Draw):
            with self.assertRaisesRegex(ValueError,'Clipped raster'):b.raster(None,0xac00,{0xac00:'fixture'})
    def test_bc3_boundaries_and_determinism(self):
        tile=Image.new('RGBA',(28,36),(255,255,255,255));encoded=b.encode_bc3(tile)
        self.assertEqual(len(encoded),1008);self.assertEqual(encoded,b.encode_bc3(tile))
        self.assertEqual(Image.frombytes('RGBA',(28,36),encoded,'bcn',3).getchannel('A').getextrema(),(255,255))
        with self.assertRaises(ValueError):b.encode_bc3(Image.new('RGBA',(27,36)))
    def test_neighbor_ink_sampling_rejected(self):
        image=Image.new('RGBA',(512,2048));record=b.new_record(143,0xac00)
        x,y=b.slot_xy(143);image.putpixel((504,y+10),(255,255,255,255))
        with self.assertRaisesRegex(ValueError,'neighboring ink'):b.sampling_check(image,record,[x,y,28,36],[2,7,24,29])
    def test_source_hash_guard(self):
        with self.assertRaises(ValueError):b.checked(Path(__file__),'0'*64)
    def test_output_collision_escape_names_fail_before_write(self):
        with self.assertRaises(FileExistsError):b.write_outputs(b.HERE/'assets',{})
        with self.assertRaises(ValueError):b.write_outputs(b.ROOT/'outside',{})
        with self.assertRaises(ValueError):b.write_outputs(b.HERE/'never_created',{'../escape':b'a'})
        self.assertFalse((b.HERE/'never_created').exists())
    def test_audit_missing_or_unknown_cannot_be_promoted(self):
        audit=json.loads((b.ROOT/b.AUDIT).read_text(encoding='utf8'))
        entries,demand=b.demand_from_audit(audit);self.assertEqual(len(demand),300)
        for change in ({'unique_draft_count':373},{'known_consumer_draft_count':372},{'human_approval_count':1}):
            with self.assertRaises(ValueError):b.demand_from_audit(audit|change)
        bad=copy.deepcopy(audit);entry=next(e for e in bad['entries'] if 'FONT_ORNATE' in e['required_font_families'])
        entry['rendered_glyph_repertoire']['characters']+='\uffff'
        with self.assertRaises(ValueError):b.demand_from_audit(bad)

if __name__=='__main__':unittest.main(verbosity=2)
