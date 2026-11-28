"""Expanded 002: pinned 170-draft standalone font candidate; file-only, no ISO work."""
import argparse, hashlib, io, json, struct, sys, math
import fontTools
import PIL._imaging, PIL._imagingft
from pathlib import Path
import PIL
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
from build_ui_font_candidate import sha, require, checked, records, code, lookup, rect, bc3
ROOT = Path(__file__).resolve().parents[2]
DEMAND = 'work/analysis/ui_font_requirements_006.json'
DEMAND_SHA = '490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74'
TXD = 'extracted/jam/global_en/global_en.txd'
TXD_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
FONT = ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
PROFILES = {'ornate': (31,512,24,28,36,1205916,'93dad7d728b1546a0f93badbc83edbc1933e5a082414072907f86c012053ac1b'), 'simple': (23,256,16,20,28,1567260,'118cef59396720c070ea424a4202f019929a234e6b9d6e0c70aaab921a0f7520')}
PROFILES['system'] = (26,256,16,20,28,913308,'d328881b3c83f849da9de93d194a6872314ad976502c35ba1ffca3799bcaaf7d')
HEIGHTS = {'ornate':1024,'simple':1024,'system':512}
EXPECTED_ADDITIONS = {'ornate':143,'simple':261,'system':78}
EXPECTED_DELTA = {'ornate':14,'simple':16,'system':0}
PREVIOUS = 'work/font_expanded_candidates_001'
PREVIOUS_SHA = '30df6f6191fb3eb41ccaec1853826fbf25b8935c4ce094120624b811f2ad9437'

def js(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def f32(value):
    return struct.unpack('<f',struct.pack('<f',value))[0]

def preserve_old_v(value,oldh,newh):
    require(oldh > 0 and newh > oldh and oldh & (oldh-1)==0 and newh & (newh-1)==0,'Power-of-two height expansion required')
    require(math.isfinite(value) and 0 <= value <= 1,'Invalid normalized coordinate')
    result=f32(value*oldh/newh)
    # All source coordinates and dimensions here are binary32-exact powers-of-two
    # products. Check stored binary32 texel coordinates, not rounded crop indices.
    require(struct.pack('<f',f32(newh*result))==struct.pack('<f',f32(oldh*value)), 'Old normalized texel coordinate changed')
    require(newh*result==oldh*value,'Exact old texel coordinate changed')
    return result

def validate_demand(demand):
    require(demand['audit_id']=='ui_font_requirements_006' and demand['unique_draft_count']==170 and len(demand['entries'])==170 and len({e['id'] for e in demand['entries']})==170,'Demand scope')
    require(demand['human_approval_count']==0 and not demand['iso_changed'] and not demand['runtime_verified'] and not demand['game_operation_pass'] and not demand['expanded132_font_changed'],'Demand policy')
    require(all(e['human_approved'] is False for e in demand['entries']),'Unexpected approved entry')
    require(demand['rendered_union']['count']==329 and demand['rendered_union']['hangul_count']==308 and demand['current_missing_union']['count']==29,'Union contract')
    require(not demand['per_font_requirements']['UNRESOLVED']['demand']['count'] and not demand['per_font_requirements']['FONT_NUMBER']['demand']['count'],'Unimplemented font demand')
    for family in PROFILES:
        key='FONT_'+family.upper(); req=demand['per_font_requirements'][key]
        chars=set(''.join(e['rendered_glyph_repertoire']['characters'] for e in demand['entries'] if key in e['required_font_families']))
        require(chars==set(req['demand']['characters']) and len(chars)==req['demand']['count'],'Entry/family demand mismatch')
        require(req['missing_from_current']['count']==EXPECTED_DELTA[family] and req['missing_from_current']['hangul_count']==EXPECTED_DELTA[family],'Delta repertoire')
        require(req['current_asset']['path']==f'{PREVIOUS}/{family}/fe_font_{family}.abc','Comparison asset drift')

def build_data():
    inputs={DEMAND:DEMAND_SHA,TXD:TXD_SHA}
    demand=json.loads(checked(ROOT/DEMAND,DEMAND_SHA)); txd=checked(ROOT/TXD,TXD_SHA)
    validate_demand(demand)
    previous=json.loads(checked(ROOT/PREVIOUS/'verification.json',PREVIOUS_SHA))
    inputs[PREVIOUS+'/verification.json']=PREVIOUS_SHA
    for name,h in previous['payload_hashes'].items():
        checked(ROOT/PREVIOUS/name,h); inputs[PREVIOUS+'/'+name]=h
    for entry in demand['entries']:
        path=entry['draft_path']; h=entry['draft_sha256']
        inputs[path]=h; draft=json.loads(checked(ROOT/path,h))
        require(all(e.get('selected_for_build',draft.get('selected_for_build')) is False and e.get('distribution_eligible',draft.get('distribution_eligible')) is False and e.get('human_approval',draft.get('human_approval'))=='not_received' for e in draft['entries']),'Draft approval policy')
    # Guard the complete source provenance recorded by the demand contract.
    for path,h in demand['source_hashes'].items():
        if isinstance(h,dict): h=h['sha256']
        checked(ROOT/path,h); inputs[path]=h
    fontbytes=checked(FONT,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap()
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
        require('OFL' in license_text or 'Open Font License' in license_text,'License metadata')
        font_versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
    assets={}; reports={}
    for family,(metric,oldh,size,cw,ch,offset,abcsha) in PROFILES.items():
        path=f'extracted/jam/global_en/fe_font_{family}.abc'; inputs[path]=abcsha
        abc=checked(ROOT/path,abcsha); old=records(abc); h=HEIGHTS[family]; sampleh=metric+2
        require(len(old)==225 and [code(r) for r in old[1:]]==list(range(32,256)),'Original repertoire')
        require(struct.unpack_from('<3I',abc,4)==(metric,512,oldh),'Original geometry')
        for r in old:
            x0,y0,x1,y1=rect(r,oldh)
            require(y1-y0==sampleh and x1-x0==struct.unpack_from('<h',r,18)[0]+2,'Original crop convention')
        req=demand['per_font_requirements']['FONT_'+family.upper()]['demand']
        needed=[int(c[2:],16) for c in req['codepoints']]
        require(needed==sorted(set(map(ord,req['characters']))),'Demand set mismatch')
        additions=sorted(set(needed)-set(map(code,old[1:])))
        require(len(additions)==EXPECTED_ADDITIONS[family],'Addition count drift')
        prior_abc=checked(ROOT/PREVIOUS/family/f'fe_font_{family}.abc',previous['payload_hashes'][family+f'/fe_font_{family}.abc'])
        prior_codes=set(map(code,records(prior_abc)[1:]))
        delta=sorted(set(needed)-prior_codes)
        require(len(delta)==EXPECTED_DELTA[family] and delta==[int(c[2:],16) for c in demand['per_font_requirements']['FONT_'+family.upper()]['missing_from_current']['codepoints']],'Delta contract changed')
        require(prior_codes<=set(map(code,old[1:]))|set(additions),'Existing candidate codepoints dropped')
        require(all(c in cmap and cmap[c]!='.notdef' for c in additions),'Missing CMAP')
        nbytes=512*oldh
        native=txd[offset:offset+128+nbytes]
        require(struct.unpack_from('<2I',native)==(21,nbytes+116),'Native bounds')
        require(struct.unpack_from('<2I',native,12)==(1,92+nbytes),'Struct bounds')
        require(struct.unpack_from('<I',native,24)[0]==5,'Xbox platform')
        require(native[32:64].split(b'\0')[0]==('fe_font_'+family).encode(),'Texture name')
        require(struct.unpack_from('<IHHHHBBBBI',native,96)==(1280,1,0,512,oldh,32,1,4,15,nbytes),'Texture header')
        original=native[116:116+nbytes]; tail=native[116+nbytes:]
        require(len(tail)==12 and struct.unpack_from('<2I',tail)==(3,0),'Extension bounds')
        original_image=Image.frombytes('RGBA',(512,oldh),original,'bcn',3)
        lower=Image.new('RGBA',(512,h-oldh),(255,255,255,0)); font=ImageFont.truetype(io.BytesIO(fontbytes),size)
        cols=512//cw; capacity=cols*((h-oldh)//ch)
        require(len(additions)<=capacity,'Capacity overflow')
        new=[]; glyphs=[]
        for i,c in enumerate(additions):
            x,y=(i%cols)*cw,(i//cols)*ch
            canvas=Image.new('RGBA',(cw*3,ch*3),(255,255,255,0))
            ImageDraw.Draw(canvas).text((cw+2,ch+5),chr(c),font=font,fill=(255,255,255,255))
            fullbox=canvas.getchannel('A').getbbox()
            require(fullbox is not None,'Empty glyph U+%04X'%c)
            box=(fullbox[0]-cw,fullbox[1]-ch,fullbox[2]-cw,fullbox[3]-ch)
            require(0<box[0]<box[2]<cw and 0<box[1]<box[3]<sampleh,'Clipped glyph U+%04X'%c)
            tile=canvas.crop((cw,ch,cw*2,ch*2))
            lower.paste(tile,(x,y))
            new.append(struct.pack('<4f3hH',x/511,(y+oldh)/(h-1),(x+cw-1)/511,(y+oldh+sampleh-1)/(h-1),0,cw-2,cw-2,c))
            glyphs.append(dict(codepoint=c,character=chr(c),allocation=[x,y+oldh,cw,ch],sample=[x,y+oldh,cw,sampleh],ink_bbox=list(box)))
        lowerblocks=bc3(lower); require(lowerblocks==bc3(lower),'BC3 reproducibility')
        pixels=original+lowerblocks; image=Image.frombytes('RGBA',(512,h),pixels,'bcn',3)
        require(image.crop((0,0,512,oldh)).tobytes()==original_image.tobytes(),'Top pixels changed')
        modified=[]; crop_mismatches=0; support_max=-1
        for r in old:
            r2=bytearray(r)
            for off in (4,12): struct.pack_into('<f',r2,off,preserve_old_v(struct.unpack_from('<f',r,off)[0],oldh,h))
            r2=bytes(r2)
            require(r2[:4]==r[:4] and r2[8:12]==r[8:12] and r2[16:]==r[16:],'Old U/metrics/code changed')
            # H-1 rounded crops are diagnostic only, not normalized sampling.
            crop_mismatches += rect(r,oldh)!=rect(r2,h)
            vs=[struct.unpack_from('<f',r,o)[0] for o in (4,12)]
            support=max(0,math.floor(max(vs)*oldh-0.5)+1)
            require(min(vs)>=0 and support<oldh,'Old linear support reaches appended region')
            support_max=max(support_max,support)
            # Endpoint equality implies equality for every affine interpolation.
            # Both images have identical source rows, including all linear taps.
            for k in range(17):
                t=k/16
                ov=vs[0]*(1-t)+vs[1]*t
                nv=struct.unpack_from('<f',r2,4)[0]*(1-t)+struct.unpack_from('<f',r2,12)[0]*t
                require(oldh*ov-0.5==h*nv-0.5,'Affine texel position changed')
            modified.append(r2)
        allrecords=modified+new
        require([code(r) for r in allrecords[1:]]==sorted(set(code(r) for r in allrecords[1:])),'Ordering/duplicates')
        expected={code(r):r for r in allrecords[1:]}
        for c in range(65536): require(lookup(allrecords,c)==expected.get(c,allrecords[0]),'uint16 lookup regression')
        require(set(additions)==set(expected)-set(range(32,256)) and set(needed)<=set(expected),'Exact demand coverage')
        for r in allrecords:
            x0,y0,x1,y1=rect(r,h); require(0<=x0<x1<=512 and 0<=y0<y1<=h,'UV bounds')
        for r,g in zip(new,glyphs):
            box=image.crop(rect(r,h)).getchannel('A').getbbox()
            require(box is not None and list(box)==g['ink_bbox'],'Compressed glyph bounds changed')
        header=bytearray(abc[:28]); struct.pack_into('<I',header,12,h); struct.pack_into('<H',header,22,max(expected)); struct.pack_into('<I',header,24,len(allrecords))
        finalabc=bytes(header)+b''.join(allrecords)
        th=bytearray(native[:116]); struct.pack_into('<I',th,4,116+len(pixels)); struct.pack_into('<I',th,16,92+len(pixels)); struct.pack_into('<H',th,106,h); struct.pack_into('<I',th,112,len(pixels))
        finalnative=bytes(th)+pixels+tail
        require(records(finalabc)==allrecords and finalabc[4:12]==abc[4:12],'ABC serialization')
        require(len(finalnative)==12+struct.unpack_from('<I',finalnative,4)[0] and 24+struct.unpack_from('<I',finalnative,16)[0]==len(finalnative)-12,'Native serialization bounds')
        png=io.BytesIO(); image.save(png,format='PNG')
        outputs={f'fe_font_{family}.abc':finalabc,f'fe_font_{family}.native_texture.bin':finalnative,'atlas.bc3':pixels,'atlas_preview.png':png.getvalue(),'glyph_map.json':js(glyphs)}
        if family=='system':
            require(all(sha(data)==previous['payload_hashes'][family+'/'+name] for name,data in outputs.items()),'SYSTEM payloads changed despite identical demand')
        for name,data in outputs.items(): assets[family+'/'+name]=data
        reports[family]=dict(additional_vs_001=delta,additional_count_vs_001=len(delta),previous_payloads_unchanged=all(sha(data)==previous['payload_hashes'][family+'/'+name] for name,data in outputs.items()),required_codepoints=needed,new_codepoints=additions,new_glyphs=len(new),hangul=sum(0xAC00<=c<=0xD7A3 for c in additions),original_records=225,final_records=len(allrecords),atlas=[512,h],metric_height=metric,sample_height=sampleh,allocation=[cw,ch],font_size=size,draw_origin=[2,5],advance=cw-2,capacity=capacity,unused_slots=capacity-len(new),old_bc3_preserved=nbytes,old_bc3_sha256=sha(original),old_rounded_crop_mismatches=crop_mismatches,old_linear_support_max_row=support_max,old_affine_quad_checks=225*17,old_normalized_texel_endpoints_exact=450,old_uv_components_checked=900,old_metrics_and_codes_preserved=225,lookup_checks=65536,cmap_coverage=len(new),compressed_nonempty=len(new),uv_transform=f'float32(originalV * {oldh} / {h}); U unchanged',new_glyph_uv_profile='Historical endpoint-denominator profile retained; runtime sampling unverified',outputs={k:dict(bytes=len(v),sha256=sha(v)) for k,v in outputs.items()})
    for p,h in inputs.items(): checked(ROOT/p,h)
    checked(FONT,FONT_SHA)
    report=dict(candidate_version='expanded_002',sampling_review='docs/font_sampling_review_001.md',sampling_invariant='binary32(newH * newV) == binary32(oldH * oldV), with exact real equality also checked',status='STATIC_ONLY_UNAPPROVED_ENGINEERING_CANDIDATE',runtime_verified=False,design_approved=False,distribution_eligible=False,demand_sha256=DEMAND_SHA,draft_entries=170,previous_candidate_sha256=PREVIOUS_SHA,additional_unique_hangul=29,iso_selection_changed=False,inputs=inputs,font=dict(path=str(FONT),sha256=FONT_SHA,versions=font_versions,license='SIL OFL 1.1',license_url='https://github.com/quiple/galmuri/blob/main/ofl.md',license_metadata=license_text),families=reports,dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2')),limits=['No container/ISO repack or runtime work.','Galmuri profiles are engineering candidates, not approved original-style matches.','Pixel-crop equality does not prove GPU filtering/sampling equivalence.','Baseline, legibility, spacing, actual texture loading, residency, upload and geometry interaction remain unverified.','170 authored draft entries only; dynamic values and full corpus not covered.','Conditional lock SIMPLE demand retained; exact lock-key join unresolved.'])
    report['font']['license_metadata_sha256']=sha(license_text.encode('utf8'))
    report['dependencies']['fonttools']=fontTools.__version__
    report['dependency_hashes']={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes()) for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
    report['builder_hashes']={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in (Path(__file__),ROOT/'workspace/scripts/build_ui_font_candidate.py')}
    report['expected_writes']=sorted([*assets,'verification.json'])
    report['payload_hashes']={n:sha(v) for n,v in assets.items()}
    assets['verification.json']=js(report)
    return assets,report

def write_outputs(out,assets):
    require(out.is_relative_to((ROOT/'work').resolve()) and out!=(ROOT/'work').resolve(),'Output outside work child')
    if out.exists(): raise FileExistsError('Refuse output collision: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for name,data in assets.items():
        target=out/name; target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f: f.write(data)
        require(target.read_bytes()==data,'Readback mismatch: '+name)

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--output-dir',default='work/font_expanded_candidates_002'); args=parser.parse_args()
    out=(ROOT/args.output_dir).resolve()
    if out.exists(): raise FileExistsError('Refuse output collision: '+str(out))
    assets,report=build_data(); write_outputs(out,assets)
    print(json.dumps({k:{a:b for a,b in v.items() if a in ('new_glyphs','hangul','final_records','capacity')} for k,v in report['families'].items()}))
if __name__=='__main__': main()
