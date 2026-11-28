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
def native(height=2048):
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
    base += [record(0xac00+i) for i in range(653)]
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
        for h in (256,1024,2048):self.assertEqual(b.parse_native(native(h)),(512,h,bytes(512*h)))
    def test_native_extents_and_header_fail_closed(self):
        n=native()
        cases=[n[:-1],n+b'0']
        for off,fmt,val in ((4,'<I',0xffffffff),(112,'<I',1048592),(109,'<B',2),(24,'<I',9),(106,'<H',512)):
            bad=bytearray(n);struct.pack_into(fmt,bad,off,val);cases.append(bytes(bad))
        for bad in cases:
            with self.assertRaises(ValueError):b.parse_native(bad)
    def test_original_and_inherited_preservation(self):
        old,base=preservation_fixture();b.validate_preserved_records(old,base,[b.scale_record(r) for r in base]+[record(0xd700)])
    def test_inherited_mutation_deletion_reject(self):
        old,base=preservation_fixture();scaled=[b.scale_record(r) for r in base];bad=list(scaled);bad[-1]=record(b.cp(base[-1]),.3,.6)
        for final in (scaled[:-1],bad,[record(999)]+scaled[1:]):
            with self.assertRaises(ValueError):b.validate_preserved_records(old,base,final)
    def test_original_wrong_H_minus_1_scaling_reject(self):
        old,base=preservation_fixture();wrong=[]
        for r in old:
            q=bytearray(r)
            for off in (4,12):struct.pack_into('<f',q,off,struct.unpack_from('<f',r,off)[0]*255/1023)
            wrong.append(bytes(q))
        wrong+=base[225:]
        with self.assertRaisesRegex(ValueError,r'H\*V'):b.validate_preserved_records(old,wrong,[b.scale_record(r) for r in wrong])
    def test_capacity_boundary_and_overflow(self):
        b.check_capacity(653,947);b.check_capacity(1600,0)
        for a,z in ((653,948),(1600,1),(-1,2),(653,-1),(1.5,1)):
            with self.assertRaises(ValueError):b.check_capacity(a,z)
        self.assertEqual(b.slot_xy(1599),(480,2020));self.assertEqual(b.slot_xy(675),(0,1012))
        for i in (-1,1600,2000,1.5):
            with self.assertRaises(ValueError):b.slot_xy(i)
    def test_append_writes_and_untouched_bytes(self):
        source=bytes(1048576);writes=b.planned_cell_writes(source,653,bytes([17])*560,0xac00);out=b.apply_writes(source,writes)
        self.assertEqual(sum(a!=z for a,z in zip(source,out)),560)
        self.assertEqual(out[:131072],source[:131072])
    def test_inherited_append_cell_write_reject(self):
        source=bytes(1048576)
        for slot in (0,260,528,652):
            with self.assertRaisesRegex(ValueError,'Protected inherited'):b.apply_writes(source,b.planned_cell_writes(source,slot,bytes(560),0xac00))
    def test_writer_overlap_source_hash_and_range_reject(self):
        source=bytes(1048576);writes=b.planned_cell_writes(source,653,bytes(560),0xac00)
        with self.assertRaisesRegex(ValueError,'Overlapping'):b.apply_writes(source,writes+[writes[0]])
        for mod in ({'offset':0},{'offset':1048576},{'expected_sha256':'0'*64},{'data':b''},{'length':81}):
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
        r=struct.pack('<4f3hH',0,1012/2047,19/511,1036/2047,0,18,18,0xac00)
        self.assertEqual(b.linear_support(r),v.support(r));self.assertEqual(v.support(r),(0,1011,20,1038))
    def test_frozen_code_guard(self):
        with patch.object(Path,'read_bytes',return_value=b.js({'status':'FROZEN_BEFORE_FINAL_OUTPUTS','files':{'x':'0'*64}})), patch.object(b,'checked',side_effect=ValueError('Input identity mismatch')):
            with self.assertRaises(ValueError):b.frozen_inputs()

    def test_driver_geometry_model_and_rejections(self):
        self.assertEqual(b.driver_model(512,2048),(1048576,0x0B910F29))
        for w,h in ((512,2047),(513,2048),(512,65536),(0,2048),(-512,2048),(512.0,2048)):
            with self.assertRaises(ValueError):b.driver_model(w,h)

    def test_wrong_inherited_endpoint_ratio_reject(self):
        old,base=preservation_fixture();final=[]
        for r in base:
            q=bytearray(r)
            for off in (4,12):struct.pack_into('<f',q,off,struct.unpack_from('<f',r,off)[0]*1023/2047)
            final.append(bytes(q))
        with self.assertRaises(ValueError):b.validate_preserved_records(old,base,final)

    def test_independent_parser_UV_header_and_count_reject(self):
        data=(b.ROOT/'work/simple_unified_candidate_002/assets/fe_font_simple.abc').read_bytes()
        self.assertEqual(len(v.parse_abc(data,1024)),878)
        for offset,fmt,value in ((0,'<I',0),(12,'<I',2048),(22,'<H',65535),(24,'<I',879),(28,'<f',float('nan')),(28,'<f',1.5)):
            bad=bytearray(data);struct.pack_into(fmt,bad,offset,value)
            with self.assertRaises(AssertionError):v.parse_abc(bytes(bad),1024)

    def test_independent_native_bounds_reject(self):
        n=native();self.assertEqual(v.native_payload(n,2048),bytes(1048576))
        for offset,fmt,value in ((4,'<I',0xffffffff),(16,'<I',100),(106,'<H',1024),(112,'<I',1048592),(109,'<B',2),(111,'<B',14)):
            bad=bytearray(n);struct.pack_into(fmt,bad,offset,value)
            with self.assertRaises(AssertionError):v.native_payload(bytes(bad),2048)

    def test_scope_counts_and_pin_mutation_fail(self):
        binding=json.loads((b.HERE/'input_binding.json').read_bytes())
        audit=json.loads((b.ROOT/b.AUDIT).read_bytes());catalog=json.loads((b.ROOT/b.CATALOG).read_bytes());prior=json.loads((b.ROOT/b.BASE/'manifest.json').read_bytes())
        simple,bio,entries=b.load_demand(binding,audit,catalog,prior);self.assertEqual((len(simple),len(bio),len(entries),len(simple|bio)),(628,485,335,723))
        for delta in ({'unique_draft_count':668},{'unresolved_consumer_draft_count':0},{'excluded_tentative_combat_round16':False}):
            with self.assertRaises(ValueError):b.load_demand(binding,audit|delta,catalog,prior)

    def test_deep_end_saturation_static_only(self):
        """947 synthetic cells, including all lower rows; never published as glyph assets."""
        import io
        from PIL import ImageFont
        from fontTools.ttLib import TTFont
        fontbytes=b.checked(b.FONT,b.FONT_SHA);font=ImageFont.truetype(io.BytesIO(fontbytes),16)
        with TTFont(io.BytesIO(fontbytes)) as tt:cmap=tt.getBestCmap()
        binding=json.loads((b.HERE/'input_binding.json').read_bytes())
        tiles=[b.encode_bc3(b.raster(font,c,cmap)[0]) for c in binding['new_codepoints']]
        basepixels=(b.ROOT/b.BASE/'atlas.bc3').read_bytes();template=basepixels+bytes(524288);writes=[];added=[]
        old=b.records((b.ROOT/b.BASE/'fe_font_simple.abc').read_bytes())
        for i,slot in enumerate(range(653,1600)):
            x,y=b.slot_xy(slot);c=0xe000+i
            writes.extend(b.planned_cell_writes(template,slot,tiles[i%39],c))
            added.append(struct.pack('<4f3hH',x/511,y/2047,(x+19)/511,(y+24)/2047,0,18,18,c))
        pixels=b.apply_writes(template,writes);self.assertEqual(len(writes),6629)
        raw=v.decode_bc3(pixels,512,2048);self.assertEqual(raw,Image.frombytes('RGBA',(512,2048),pixels,'bcn',3).tobytes())
        im=Image.frombytes('RGBA',(512,2048),raw);before=Image.frombytes('RGBA',(512,1024),v.decode_bc3(basepixels,512,1024))
        final=[b.scale_record(old[0])]+sorted([b.scale_record(r) for r in old[1:]]+added,key=b.cp);mapping={b.cp(r):r for r in final[1:]}
        for i,r in enumerate(old):
            q=final[0] if i==0 else mapping[b.cp(r)];rect=v.support(r,1024)
            self.assertEqual(rect,v.support(q));self.assertEqual(before.crop(rect).tobytes(),im.crop(rect).tobytes())
        boundary=[]
        for i,slot in enumerate(range(653,1600)):
            x,y=b.slot_xy(slot);rect=v.support(mapping[0xe000+i]);ink=im.crop((x,y,x+20,y+28)).getchannel('A').getbbox();self.assertIsNotNone(ink)
            self.assertTrue(rect[0]<=x+ink[0] and rect[1]<=y+ink[1] and rect[2]>=x+ink[2] and rect[3]>=y+ink[3])
            for yy in range(rect[1],rect[3]):
                for xx in range(rect[0],rect[2]):
                    if not(x<=xx<x+20 and y<=yy<y+28):self.assertEqual(im.getpixel((xx,yy))[3],0)
            if slot in (653,674,675,699,700,1125,1575,1599):boundary.append(dict(slot=slot,allocation=[x,y,20,28],support=list(rect),ink_bbox=list(ink)))
        for c in range(65536):
            try:found=b.strict_lookup(final,c)
            except ValueError:found=final[0]
            self.assertEqual(found,mapping.get(c,final[0]))
        # Literal opaque white diagnostic, not a translated letter. Reaches the
        # actual last texel beyond the grid's right gutter, only in memory.
        marked=bytearray(pixels);offset=((2044//4)*128+508//4)*16
        marked[offset:offset+16]=bytes((255,255))+bytes(6)+struct.pack('<HHI',0xffff,0xffff,0)
        markerraw=v.decode_bc3(bytes(marked),512,2048);self.assertEqual(markerraw,Image.frombytes('RGBA',(512,2048),bytes(marked),'bcn',3).tobytes())
        marker=Image.frombytes('RGBA',(512,2048),markerraw)
        for y in range(2044,2048):
            for x in range(508,512):self.assertEqual(marker.getpixel((x,y)),(255,255,255,255))
        global DEEP_REPORT
        DEEP_REPORT=dict(status='PASS_STATIC_SYNTHETIC_ONLY',synthetic_cells=947,synthetic_records=len(final),row_writes=6629,inherited_supports_preserved=878,all_synthetic_cells_nonempty_no_foreign_ink=True,independent_full_RGBA_exact=True,uint16_lookup_checks=65536,boundary_cells=boundary,exact_last_texel=[511,2047],last_texel_RGBA=list(marker.getpixel((511,2047))),fixture_assets_saved=False,claim='Synthetic stress and literal diagnostic marker only; not additional corpus coverage or runtime verification.')

DEEP_REPORT=None
if __name__=='__main__':
    import argparse,io
    parser=argparse.ArgumentParser();parser.add_argument('--write-report',action='store_true');args=parser.parse_args()
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Contracts))
    print(stream.getvalue());sys.stdout.flush()
    if args.write_report:
        report=dict(status='PASS' if result.wasSuccessful() else 'FAIL',tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),deep_end=DEEP_REPORT,code_freeze=b.frozen_inputs())
        target=b.HERE/'test_report.json';data=b.js(report)
        if target.exists():b.need(target.read_bytes()==data,'Test report drift')
        else:
            with target.open('xb') as f:f.write(data)
    sys.exit(0 if result.wasSuccessful() else 1)

