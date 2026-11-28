"""Expanded candidate regression: file-only; no product writes or runtime actions."""
import bisect, io, json, math, struct, sys, unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build_expanded_font_candidates_002 as b

class ExpandedFontCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets,cls.report=b.build_data()
        cls.out=b.ROOT/'work/font_expanded_candidates_002'

    def test_repeat_build_and_disk_readback(self):
        self.assertEqual(self.assets,b.build_data()[0])
        for n,v in self.assets.items(): self.assertEqual((self.out/n).read_bytes(),v,n)

    def test_collision_and_escape(self):
        before={n:(self.out/n).read_bytes() for n in self.assets}
        with self.assertRaises(FileExistsError): b.write_outputs(self.out,self.assets)
        with self.assertRaises(ValueError): b.write_outputs(b.ROOT/'outside',self.assets)
        self.assertEqual(before,{n:(self.out/n).read_bytes() for n in self.assets})

    def test_exact_repertoire_and_all_uint16_lookups(self):
        demand=json.loads((b.ROOT/b.DEMAND).read_text('utf8'))
        for f in b.PROFILES:
            rs=b.records(self.assets[f'{f}/fe_font_{f}.abc']); codes=[b.code(r) for r in rs[1:]]
            wanted={int(c[2:],16) for c in demand['per_font_requirements']['FONT_'+f.upper()]['demand']['codepoints']}
            self.assertEqual(set(codes),set(range(32,256))|wanted)
            self.assertEqual(codes,sorted(set(codes)))
            for c in range(65536):
                i=bisect.bisect_left(codes,c)
                expected=rs[i+1] if i<len(codes) and codes[i]==c else rs[0]
                self.assertEqual(b.lookup(rs,c),expected)

    def test_headers_and_only_allowed_original_abc_writes(self):
        for f,(metric,oldh,*_) in b.PROFILES.items():
            src=(b.ROOT/f'extracted/jam/global_en/fe_font_{f}.abc').read_bytes()
            dst=self.assets[f'{f}/fe_font_{f}.abc']; h=b.HEIGHTS[f]
            self.assertEqual(struct.unpack_from('<3I',dst,4),(metric,512,h))
            self.assertEqual(h&(h-1),0)
            allowed=set(range(12,16))|set(range(22,28))|{28+i*24+j for i in range(225) for j in (*range(4,8),*range(12,16))}
            self.assertTrue(all(i in allowed for i,(a,z) in enumerate(zip(src,dst)) if a!=z))
            self.assertEqual(len(dst),28+24*(225+b.EXPECTED_ADDITIONS[f]))
            self.assertEqual(struct.unpack_from('<H',dst,22)[0],max(map(b.code,b.records(dst))))

    def test_native_chunk_walk_and_protected_bytes(self):
        txd=(b.ROOT/b.TXD).read_bytes()
        for f,(_,oldh,_,_,_,offset,_) in b.PROFILES.items():
            n=self.assets[f'{f}/fe_font_{f}.native_texture.bin']; h=b.HEIGHTS[f]
            src=txd[offset:offset+128+512*oldh]
            self.assertEqual(struct.unpack_from('<2I',n),(21,len(n)-12))
            pos=12; ids=[]
            while pos<len(n):
                cid,size,version=struct.unpack_from('<3I',n,pos);ids.append(cid);pos+=12+size
                self.assertLessEqual(pos,len(n))
            self.assertEqual(pos,len(n));self.assertEqual(ids,[1,3])
            self.assertEqual(struct.unpack_from('<HHBBBBI',n,104),(512,h,32,1,4,15,512*h))
            allowed=set(range(4,8))|set(range(16,20))|set(range(106,108))|set(range(112,116))
            self.assertTrue(all(i in allowed for i,(a,z) in enumerate(zip(src[:116],n[:116])) if a!=z))
            self.assertEqual(src[-12:],n[-12:]);self.assertEqual(n[116:-12],self.assets[f+'/atlas.bc3'])
            self.assertEqual(n[116:116+512*oldh],src[116:-12])

    def test_old_exact_positions_and_complete_linear_support_pixels(self):
        txd=(b.ROOT/b.TXD).read_bytes()
        for f,(_,oldh,_,_,_,offset,_) in b.PROFILES.items():
            h=b.HEIGHTS[f]
            old=b.records((b.ROOT/f'extracted/jam/global_en/fe_font_{f}.abc').read_bytes())
            new=b.records(self.assets[f'{f}/fe_font_{f}.abc'])[:225]
            a=Image.frombytes('RGBA',(512,oldh),txd[offset+116:offset+116+512*oldh],'bcn',3)
            z=Image.frombytes('RGBA',(512,h),self.assets[f+'/atlas.bc3'],'bcn',3)
            self.assertEqual(a.tobytes(),z.crop((0,0,512,oldh)).tobytes())
            for r,s in zip(old,new):
                uv=struct.unpack_from('<4f',r);nv=struct.unpack_from('<4f',s)
                for i in (1,3):
                    self.assertEqual(s[i*4:i*4+4],struct.pack('<f',uv[i]*oldh/h))
                    self.assertEqual(uv[i]*oldh,nv[i]*h)
                low=max(0,math.floor(min(uv[1],uv[3])*oldh-.5)); high=math.floor(max(uv[1],uv[3])*oldh-.5)+1
                self.assertLess(high,oldh)
                self.assertEqual(a.crop((0,low,512,high+1)).tobytes(),z.crop((0,low,512,high+1)).tobytes())
                for k in range(33):
                    t=k/32
                    self.assertEqual(oldh*(uv[1]*(1-t)+uv[3]*t)-.5,h*(nv[1]*(1-t)+nv[3]*t)-.5)

    def test_quarter_scale_crop_diagnostic_not_sampling_oracle(self):
        src=b.records((b.ROOT/'extracted/jam/global_en/fe_font_simple.abc').read_bytes())
        dst=b.records(self.assets['simple/fe_font_simple.abc'])[:225]
        mismatches=sum(b.rect(a,256)!=b.rect(z,1024) for a,z in zip(src,dst))
        self.assertGreater(mismatches,0)
        self.assertEqual(mismatches,self.report['families']['simple']['old_rounded_crop_mismatches'])

    def test_new_glyph_coverage_nonempty_and_unclipped(self):
        for f,(_,oldh,_,cw,ch,*_) in b.PROFILES.items():
            gm=json.loads(self.assets[f+'/glyph_map.json']); rs=b.records(self.assets[f'{f}/fe_font_{f}.abc'])[225:]
            image=Image.frombytes('RGBA',(512,b.HEIGHTS[f]),self.assets[f+'/atlas.bc3'],'bcn',3)
            self.assertEqual(len(gm),b.EXPECTED_ADDITIONS[f])
            for g,r in zip(gm,rs):
                box=g['ink_bbox'];self.assertTrue(0<box[0]<box[2]<cw and 0<box[1]<box[3]<g['sample'][3])
                self.assertEqual(g['codepoint'],b.code(r))
                self.assertTrue(image.crop(b.rect(r,b.HEIGHTS[f])).getchannel('A').getbbox())
            self.assertEqual(Image.open(io.BytesIO(self.assets[f+'/atlas_preview.png'])).tobytes(),image.tobytes())

    def test_missing_glyph_fails_without_fallback(self):
        class MissingFont:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def getBestCmap(self): return {}
            def __getitem__(self,key): return self.actual[key]
        with b.TTFont(io.BytesIO(b.FONT.read_bytes())) as actual:
            MissingFont.actual=actual
            with patch.object(b,'TTFont',return_value=MissingFont()):
                with self.assertRaisesRegex(ValueError,'Missing CMAP'): b.build_data()

    def test_source_hash_fail_closed(self):
        with patch.object(b,'DEMAND_SHA','0'*64):
            with self.assertRaises(ValueError): b.build_data()

    def test_reject_invalid_transform(self):
        for v,old,new in ((.5,256,513),(.5,256,256),(.5,0,512),(float('nan'),256,512),(-1,256,512)):
            with self.assertRaises(ValueError): b.preserve_old_v(v,old,new)

    def test_manifest_hashes_dependencies_and_claims(self):
        r=self.report
        self.assertEqual(r['expected_writes'],sorted(self.assets))
        for n,h in r['payload_hashes'].items(): self.assertEqual(h,b.sha(self.assets[n]))
        for p,h in r['dependency_hashes'].items(): self.assertEqual(h,b.sha(Path(p).read_bytes()))
        self.assertEqual(r['font']['license_metadata_sha256'],b.sha(r['font']['license_metadata'].encode('utf8')))
        self.assertEqual(r['draft_entries'],170)
        self.assertFalse(r['runtime_verified']);self.assertFalse(r['design_approved']);self.assertFalse(r['distribution_eligible'])
        self.assertEqual([r['families'][f]['unused_slots'] for f in ('ornate','simple','system')],[109,414,147])

    def test_pinned_170_contract_and_exact_30_family_additions(self):
        demand=json.loads((b.ROOT/b.DEMAND).read_bytes())
        b.validate_demand(demand)
        union=set()
        for family in b.PROFILES:
            prior=b.records((b.ROOT/b.PREVIOUS/family/f'fe_font_{family}.abc').read_bytes())
            final=b.records(self.assets[f'{family}/fe_font_{family}.abc'])
            delta=set(map(b.code,final[1:]))-set(map(b.code,prior[1:]))
            self.assertEqual(len(delta),b.EXPECTED_DELTA[family])
            self.assertEqual(delta,set(self.report['families'][family]['additional_vs_001']))
            self.assertTrue(all(0xac00<=c<=0xd7a3 for c in delta))
            union.update(delta)
        self.assertEqual(len(union),29)

    def test_system_all_five_payloads_identical_to_001(self):
        names=[n for n in self.assets if n.startswith('system/')]
        self.assertEqual(len(names),5)
        for n in names:self.assertEqual(self.assets[n],(b.ROOT/b.PREVIOUS/n).read_bytes())
        self.assertTrue(self.report['families']['system']['previous_payloads_unchanged'])

    def test_demand_scope_and_approval_fail_closed(self):
        import copy
        original=json.loads((b.ROOT/b.DEMAND).read_bytes())
        for field,value in [('unique_draft_count',169),('human_approval_count',1),('iso_changed',True),('runtime_verified',True),('expanded132_font_changed',True)]:
            demand=copy.deepcopy(original); demand[field]=value
            with self.assertRaises(ValueError): b.validate_demand(demand)
        demand=copy.deepcopy(original);demand['entries'][0]['human_approved']=True
        with self.assertRaises(ValueError): b.validate_demand(demand)

    def test_original_and_new_font_metrics_exact(self):
        for family,(metric,oldh,size,cw,ch,*_) in b.PROFILES.items():
            old=b.records((b.ROOT/f'extracted/jam/global_en/fe_font_{family}.abc').read_bytes())
            new=b.records(self.assets[f'{family}/fe_font_{family}.abc'])
            self.assertEqual([r[16:22] for r in old],[r[16:22] for r in new[:225]])
            for r in new[225:]:self.assertEqual(struct.unpack_from('<3h',r,16),(0,cw-2,cw-2))
            self.assertEqual(self.report['families'][family]['metric_height'],metric)

    def test_oversized_raster_independently_fits_cells(self):
        from PIL import ImageDraw, ImageFont
        for family,(_,oldh,size,cw,ch,*_) in b.PROFILES.items():
            font=ImageFont.truetype(str(b.FONT),size)
            for glyph in json.loads(self.assets[family+'/glyph_map.json']):
                canvas=Image.new('RGBA',(cw*3,ch*3))
                ImageDraw.Draw(canvas).text((cw+2,ch+5),glyph['character'],font=font,fill='white')
                bbox=canvas.getchannel('A').getbbox(); self.assertIsNotNone(bbox)
                box=[bbox[0]-cw,bbox[1]-ch,bbox[2]-cw,bbox[3]-ch]
                self.assertEqual(box,glyph['ink_bbox'])
                self.assertTrue(0<box[0]<box[2]<cw and 0<box[1]<box[3]<glyph['sample'][3])

if __name__=='__main__': unittest.main(verbosity=2)
