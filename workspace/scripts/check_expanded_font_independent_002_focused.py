"""Focused independent candidate002 audit. Never imports/runs a candidate builder.

The BC3 decoder below is implemented here; Pillow is used only for PNG loading,
image region operations and the pinned FreeType font rasterizer. No UI actions.
Run from any directory with python -B. Only its new focused JSON/log are written.
"""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import bisect
import hashlib
import json
import math
import struct
import sys
import time

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / 'work/font_expanded_candidates_002'
PREVIOUS = ROOT / 'work/font_expanded_candidates_001'
LOG = ROOT / 'qa/logs/expanded_font_independent_002_focused.log'
REPORT = ROOT / 'qa/logs/expanded_font_independent_002_focused.json'
DEMAND_SHA = '490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74'
VERIFICATION_SHA = 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
ISO003_SHA = 'e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf'
PROFILES = [('ornate',512,1024,31,28,36,24,143,14),
            ('simple',256,1024,23,20,28,16,261,16),
            ('system',256,512,26,20,28,16,78,0)]
MESSAGES = []


def say(message):
    MESSAGES.append(message)
    print(message, flush=True)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(path):
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256')
    return digest.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def snapshot(paths):
    return {str(p.relative_to(ROOT)).replace('\\','/'):
            {'sha256':sha(p),'size':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns}
            for p in sorted(set(paths))}


def word(data, offset):
    return struct.unpack_from('<H', data, offset)[0]


def dword(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


def f32(data, offset):
    return struct.unpack_from('<f', data, offset)[0]


def abc(data):
    check(len(data) >= 28, 'ABC truncated header')
    count = dword(data,24)
    check(len(data)==28+24*count, 'ABC exact final length')
    records = [data[28+24*i:52+24*i] for i in range(count)]
    check(all(math.isfinite(f32(r,o)) for r in records for o in (0,4,8,12)), 'finite ABC UVs')
    return records


def code(record):
    return word(record,22)


def rw_chunks(data, start, end):
    while start < end:
        check(start+12 <= end, 'RW header truncation')
        kind, size, version = struct.unpack_from('<III',data,start)
        stop = start + 12 + size
        check(stop <= end, 'RW chunk overflow')
        yield kind, start, stop, version
        start = stop
    check(start==end, 'RW exact boundary')


def native_fields(data):
    check(len(data)>=128, 'native minimum size')
    outer = list(rw_chunks(data,0,len(data)))
    check(len(outer)==1 and outer[0][0]==21, 'native outer chunk')
    inner = list(rw_chunks(data,12,len(data)))
    check(len(inner)==2 and inner[0][0]==1 and inner[1][0]==3, 'native struct/extension chunks')
    check(inner[1][2]-inner[1][1]==12, 'empty source extension')
    check(dword(data,24)==5, 'Xbox platform id')
    check(inner[0][2]==116+dword(data,112), 'native payload endpoint')
    return {'name':data[32:64].split(b'\0')[0].decode('ascii'),
            'format':struct.unpack_from('<IHHHHBBBBI',data,96),
            'payload':data[116:inner[0][2]],'extension':data[inner[1][1]:]}


def rgb565(value):
    r, g, b = (value>>11)&31, (value>>5)&63, value&31
    return ((r<<3)|(r>>2), (g<<2)|(g>>4), (b<<3)|(b>>2))


def decode_bc3_block(block):
    check(len(block)==16, 'BC3 block length')
    a0,a1 = block[:2]
    if a0>a1:
        alpha = [a0,a1]+[((7-i)*a0+i*a1)//7 for i in range(1,7)]
    else:
        alpha = [a0,a1]+[((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255]
    alpha_bits = int.from_bytes(block[2:8],'little')
    c0,c1 = rgb565(word(block,8)),rgb565(word(block,10))
    # BC3 always uses four RGB colors, including when endpoint0 <= endpoint1.
    colors = [c0,c1,tuple((2*a+b)//3 for a,b in zip(c0,c1)),
                    tuple((a+2*b)//3 for a,b in zip(c0,c1))]
    color_bits = dword(block,12)
    return [(*colors[(color_bits>>(2*i))&3],alpha[(alpha_bits>>(3*i))&7]) for i in range(16)]


def decode_bc3(data,width,height):
    check(width%4==0 and height%4==0 and len(data)==width*height,'BC3 geometry and length')
    rgba = bytearray(width*height*4)
    index = 0
    for y in range(0,height,4):
        for x in range(0,width,4):
            block = decode_bc3_block(data[index:index+16]); index+=16
            for j in range(4):
                offset = ((y+j)*width+x)*4
                rgba[offset:offset+16] = bytes(v for pixel in block[j*4:j*4+4] for v in pixel)
    return bytes(rgba)


def decoder_vectors():
    # Hand-constructed blocks test both alpha branches and all selectors.
    abits=sum((i%8)<<(3*i) for i in range(16))
    cbits=sum((i%4)<<(2*i) for i in range(16))
    first=bytes([255,0])+abits.to_bytes(6,'little')+struct.pack('<HHI',0xf800,0x001f,cbits)
    pixels=decode_bc3_block(first)
    check([p[3] for p in pixels[:8]]==[255,0,218,182,145,109,72,36], 'BC3 8-alpha known vector')
    check([p[:3] for p in pixels[:4]]==[(255,0,0),(0,0,255),(170,0,85),(85,0,170)],'BC3 RGB known vector')
    second=bytes([0,255])+abits.to_bytes(6,'little')+struct.pack('<HHI',0,0xffff,cbits)
    pixels=decode_bc3_block(second)
    check([p[3] for p in pixels[:8]]==[0,255,51,102,153,204,0,255],'BC3 6-alpha known vector')
    check([p[:3] for p in pixels[:4]]==[(0,0,0),(255,255,255),(85,85,85),(170,170,170)],'BC3 unconditional four-color vector')


def main():
    decoder_vectors()
    vpath=CANDIDATE/'verification.json'; dpath=ROOT/'work/analysis/ui_font_requirements_006.json'
    check(sha(vpath)==VERIFICATION_SHA,'fixed candidate manifest identity')
    check(sha(dpath)==DEMAND_SHA,'fixed demand006 identity')
    v,d = read_json(vpath),read_json(dpath)
    check(v['candidate_version']=='expanded_002' and v['draft_entries']==170,'candidate scope')
    check(v['status']=='STATIC_ONLY_UNAPPROVED_ENGINEERING_CANDIDATE','candidate policy')
    check(all(v[k] is False for k in ('runtime_verified','design_approved','distribution_eligible','iso_selection_changed')),'candidate unapproved flags')
    check(len(d['entries'])==d['unique_draft_count']==170 and len({e['id'] for e in d['entries']})==170,'170 distinct demand entries')
    check(d['human_approval_count']==0 and all(e['human_approved'] is False for e in d['entries']),'no human wording approval')
    check(all(d[k] is False for k in ('runtime_verified','game_operation_pass','iso_changed','expanded132_font_changed')),'demand policy')
    check(set(v['payload_hashes'])|{'verification.json'}==set(v['expected_writes']),'manifest inventory consistency')
    actual={p.relative_to(CANDIDATE).as_posix() for p in CANDIDATE.rglob('*') if p.is_file()}
    check(actual==set(v['expected_writes']) and len(actual)==16,'exact candidate 16-file inventory')
    identities={}
    for group in ('inputs','builder_hashes','dependency_hashes'):
        for path,expected in v[group].items():
            p=Path(path); p=p if p.is_absolute() else ROOT/p
            check(sha(p)==expected,'bound identity '+path);identities[str(p)]=expected
    for path,expected in d['source_hashes'].items():
        check(sha(ROOT/path)==(expected['sha256'] if isinstance(expected,dict) else expected),'demand source '+path)
    for path,expected in v['payload_hashes'].items():
        check(sha(CANDIDATE/path)==expected,'candidate payload '+path)
    prior=read_json(PREVIOUS/'verification.json')
    check(sha(PREVIOUS/'verification.json')==v['previous_candidate_sha256'],'previous manifest identity')
    for path,expected in prior['payload_hashes'].items():
        check(sha(PREVIOUS/path)==expected,'previous payload identity '+path)
    # Fixed existing paths only. Other workers may add independent drafts/reports/tests.
    protected=set(Path(p) for p in identities if Path(p).is_relative_to(ROOT))
    protected.update(p for p in CANDIDATE.rglob('*') if p.is_file())
    protected.update(p for p in PREVIOUS.rglob('*') if p.is_file())
    protected.update(ROOT/e['draft_path'] for e in d['entries'])
    protected.update((ROOT/'docs/font_sampling_review_001.md',ROOT/'docs/expanded_font_independent_001.md'))
    for name in ('build/poc_menu_003','build/poc_menu_002','build/poc_menu_001','build/poc_hangul_001'):
        protected.update(p for p in (ROOT/name).rglob('*') if p.is_file())
    baseline_path=ROOT/'qa/logs/expanded_font_candidates_002_preservation_before.json'
    baseline=read_json(baseline_path)
    before=snapshot(protected)
    historical={p:info for p,info in before.items() if p in baseline}
    check(all(baseline[p]==info for p,info in historical.items()),'fixed protected paths equal pre-build inventory')
    iso003=ROOT/'build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso'
    check(sha(iso003)==ISO003_SHA==read_json(ROOT/'build/poc_menu_003/verification.json')['output_sha256'],'ISO003 exact fixed identity')
    say('Pinned demand006 and candidate002 identities pass; protected fixed-path snapshot captured.')

    per_family={name:set() for name,*_ in PROFILES}; coverage=[]
    for entry in d['entries']:
        check(sha(ROOT/entry['draft_path'])==entry['draft_sha256'],'draft file identity')
        text=entry['draft_text']
        check(hashlib.sha256(text.encode('utf-8')).hexdigest()==entry['text_sha256'],'draft text identity')
        rendered=set(ord(c) for c in entry['rendered_glyph_repertoire']['characters'])
        check(rendered=={int(c[2:],16) for c in entry['rendered_glyph_repertoire']['codepoints']},'entry character/codepoint agreement')
        check(len(rendered)==entry['rendered_glyph_repertoire']['count'],'entry repertoire count')
        required=entry['required_font_families']
        check(required and all(f in ('FONT_ORNATE','FONT_SIMPLE','FONT_SYSTEM') for f in required),'known family for each entry')
        for f in required: per_family[f.removeprefix('FONT_').lower()] |= rendered
        coverage.append({'id':entry['id'],'fonts':required,'required_codepoints':len(rendered),'missing':[]})
    for key in ('UNRESOLVED','FONT_NUMBER'):
        check(d['per_font_requirements'][key]['demand']['count']==0,'no unimplemented demand '+key)
    fontpath=Path(v['font']['path']);check(sha(fontpath)==FONT_SHA,'pinned Galmuri11 identity')
    with TTFont(fontpath) as font_file:
        cmap=font_file.getBestCmap()
        license_text='\n'.join(n.toUnicode() for n in font_file['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
        check(hashlib.sha256(license_text.encode()).hexdigest()==v['font']['license_metadata_sha256'],'font embedded license identity')
    source_txd=(ROOT/'extracted/jam/global_en/global_en.txd').read_bytes()
    top=list(rw_chunks(source_txd,0,len(source_txd)))
    check(len(top)==1 and top[0][0]==22,'TXD dictionary complete boundary')
    natives={}
    for kind,start,stop,version in rw_chunks(source_txd,12,len(source_txd)):
        if kind==21:
            data=source_txd[start:stop];fields=native_fields(data)
            check(fields['name'] not in natives,'unique native texture name')
            natives[fields['name']]=data
    families={}; all_delta=set()
    for family,oldh,newh,metric,cw,ch,font_size,expected_added,expected_delta in PROFILES:
        source_abc=(ROOT/f'extracted/jam/global_en/fe_font_{family}.abc').read_bytes()
        output_abc=(CANDIDATE/family/f'fe_font_{family}.abc').read_bytes()
        old,new=abc(source_abc),abc(output_abc)
        previous=abc((PREVIOUS/family/f'fe_font_{family}.abc').read_bytes())
        check(len(old)==225 and [code(r) for r in old[1:]]==list(range(32,256)),'original explicit population')
        check(struct.unpack_from('<III',source_abc,4)==(metric,512,oldh),'source ABC geometry')
        check(struct.unpack_from('<III',output_abc,4)==(metric,512,newh),'candidate ABC geometry')
        codes=[code(r) for r in new[1:]]
        check(codes==sorted(set(codes)),'strictly sorted explicit codepoints')
        required=per_family[family];added=required-set(range(32,256))
        contract=d['per_font_requirements']['FONT_'+family.upper()]
        check(required=={int(c[2:],16) for c in contract['demand']['codepoints']},'entry-derived family demand')
        check(required==set(map(ord,contract['demand']['characters'])),'family demand characters')
        check(set(codes)==set(range(32,256))|added and len(added)==expected_added,'exact candidate repertoire')
        prior_codes={code(r) for r in previous[1:]};delta=set(codes)-prior_codes
        check(prior_codes<=set(codes) and len(delta)==expected_delta,'prior repertoire retained and exact delta')
        check(delta=={int(c[2:],16) for c in contract['missing_from_current']['codepoints']},'delta matches demand006')
        check(all(0xac00<=c<=0xd7a3 for c in delta),'delta is Hangul');all_delta |= delta
        head=bytearray(source_abc[:28]);struct.pack_into('<I',head,12,newh);struct.pack_into('<H',head,22,max(codes));struct.pack_into('<I',head,24,len(new))
        check(output_abc[:28]==head,'ABC header write allowlist')
        original_native=natives['fe_font_'+family]
        output_native=(CANDIDATE/family/f'fe_font_{family}.native_texture.bin').read_bytes()
        original_fields=native_fields(original_native);output_fields=native_fields(output_native)
        check(output_fields['name']==original_fields['name'],'native name retained')
        check(output_fields['format']==(1280,1,0,512,newh,32,1,4,15,512*newh),'BC3 native format')
        check(original_fields['format']==(1280,1,0,512,oldh,32,1,4,15,512*oldh),'source native format')
        pixels=(CANDIDATE/family/'atlas.bc3').read_bytes()
        check(output_fields['payload']==pixels and len(output_native)==len(pixels)+128,'native payload consistency')
        header=bytearray(original_native[:116]);struct.pack_into('<I',header,4,len(pixels)+116);struct.pack_into('<I',header,16,len(pixels)+92);struct.pack_into('<H',header,106,newh);struct.pack_into('<I',header,112,len(pixels))
        check(output_native[:116]==header and output_fields['extension']==original_fields['extension'],'native exact changed-byte allowlist')
        check(pixels[:512*oldh]==original_fields['payload'],'source BC3 blocks retained verbatim')
        decoded=decode_bc3(pixels,512,newh);old_decoded=decode_bc3(original_fields['payload'],512,oldh)
        check(decoded[:len(old_decoded)]==old_decoded,'independently decoded original pixels exact')
        image=Image.frombytes('RGBA',(512,newh),decoded)
        preview=Image.open(CANDIDATE/family/'atlas_preview.png').convert('RGBA')
        check(preview.size==(512,newh) and preview.tobytes()==decoded,'independent BC3 decoder equals entire PNG preview')
        endpoints=[];cropdiff=[];max_support=0
        for index,(a,b) in enumerate(zip(old,new)):
            expected=bytearray(a)
            for off in (4,12):
                a_v,b_v=f32(a,off),f32(b,off)
                struct.pack_into('<f',expected,off,a_v*oldh/newh)
                check(Fraction(a_v)*oldh==Fraction(b_v)*newh,'exact rational H*V')
                check(struct.pack('<f',oldh*a_v)==struct.pack('<f',newh*b_v),'binary32 H*V bytes')
                endpoints.append({'record':index,'offset':off,'source_hex':a[off:off+4].hex(),'candidate_hex':b[off:off+4].hex(),'exact_texel':str(Fraction(a_v)*oldh)})
            check(bytes(expected)==b,'old record only V bytes changed')
            if [round(f32(a,o)*(oldh-1)) for o in (4,12)] != [round(f32(b,o)*(newh-1)) for o in (4,12)]:cropdiff.append(index)
            for k in range(33):
                t=Fraction(k,32)
                check(oldh*((1-t)*Fraction(f32(a,4))+t*Fraction(f32(a,12)))==newh*((1-t)*Fraction(f32(b,4))+t*Fraction(f32(b,12))),'exact affine sampling')
            low=max(0,math.floor(min(f32(a,4),f32(a,12))*oldh-.5))
            high=max(0,math.floor(max(f32(a,4),f32(a,12))*oldh-.5)+1)
            check(0<=low<=high<oldh,'linear two-tap support stays in original rows')
            check(decoded[low*2048:(high+1)*2048]==old_decoded[low*2048:(high+1)*2048],'linear support full pixels')
            max_support=max(max_support,high)
        check(len(cropdiff)==(47 if family=='simple' else 0),'rounded H-1 diagnostics')
        explicit={code(r):r for r in new[1:]};lookup_hits=0
        for cp in range(65536):
            lo,hi=1,len(new)-1;result=new[0]
            while lo<=hi:
                middle=(lo+hi)//2;found=code(new[middle])
                if cp==found:result=new[middle];break
                if cp<found:hi=middle-1
                else:lo=middle+1
            index=bisect.bisect_left(codes,cp)
            oracle=new[index+1] if index<len(codes) and codes[index]==cp else new[0]
            check(result==oracle==explicit.get(cp,new[0]),'exhaustive uint16 binary-search oracles')
            lookup_hits += cp in explicit
        for row,entry in zip(coverage,d['entries']):
            if 'FONT_'+family.upper() in row['fonts']:
                check(set(map(ord,entry['rendered_glyph_repertoire']['characters']))<=set(explicit),'entry explicit coverage, not fallback')
        maps=read_json(CANDIDATE/family/'glyph_map.json')
        check([g['codepoint'] for g in maps]==sorted(added),'glyph mapping exact sorted set')
        font=ImageFont.truetype(str(fontpath),font_size);glyphs=[];alpha_max_error=0
        expected_alpha=Image.new('L',(512,newh-oldh),0)
        for index,(record,glyph) in enumerate(zip(new[225:],maps)):
            cp=code(record);check(cp in cmap and cmap[cp]!='.notdef','source CMAP real glyph')
            check(glyph['codepoint']==cp and glyph['character']==chr(cp),'map codepoint identity')
            x=(index%(512//cw))*cw;y=oldh+(index//(512//cw))*ch;sampleh=metric+2
            check(glyph['allocation']==[x,y,cw,ch] and glyph['sample']==[x,y,cw,sampleh],'deterministic allocation')
            check(y+ch<=newh and sampleh<=ch,'appendix cell capacity')
            expected_record=struct.pack('<4f3hH',x/511,y/(newh-1),(x+cw-1)/511,(y+sampleh-1)/(newh-1),0,cw-2,cw-2,cp)
            check(record==expected_record,'declared added-record profile')
            large=Image.new('L',(cw*3,ch*3),0)
            ImageDraw.Draw(large).text((cw+2,ch+5),chr(cp),font=font,fill=255)
            bounds=large.getbbox();check(bounds is not None,'nonempty oversized source raster')
            box=[bounds[0]-cw,bounds[1]-ch,bounds[2]-cw,bounds[3]-ch]
            check(box==glyph['ink_bbox'] and 0<box[0]<box[2]<cw and 0<box[1]<box[3]<sampleh,'unclipped ink inside sample and cell')
            tile=large.crop((cw,ch,2*cw,2*ch));expected_alpha.paste(tile,(x,y-oldh))
            consumed=image.crop((x,y,x+cw,y+sampleh)).getchannel('A')
            check(consumed.getbbox() is not None and list(consumed.getbbox())==box,'decoded nonempty bbox matches source raster')
            check(image.crop((x,y+sampleh,x+cw,y+ch)).getchannel('A').getbbox() is None,'zero ink below sample')
            glyphs.append({'codepoint':cp,'cmap_name':cmap[cp],'allocation':[x,y,cw,ch],'sample':[x,y,cw,sampleh],'ink_bbox':box})
        # Every decoded appendix alpha value is compared with oversized source raster,
        # not just the occupied cells. Quantization is measured, not assumed lossless.
        appendix=image.crop((0,oldh,512,newh)).getchannel('A').tobytes()
        raw_alpha=expected_alpha.tobytes();differences=Counter(abs(a-b) for a,b in zip(appendix,raw_alpha))
        check(all((a==0)==(b==0) for a,b in zip(appendix,raw_alpha)),'all appendix alpha support exact; no stray or missing ink')
        alpha_max_error=max(differences)
        system_identical=False
        if family=='system':
            for name in ('fe_font_system.abc','fe_font_system.native_texture.bin','atlas.bc3','atlas_preview.png','glyph_map.json'):
                check((CANDIDATE/family/name).read_bytes()==(PREVIOUS/family/name).read_bytes(),'SYSTEM payload byte-for-byte previous001')
            system_identical=True
        families[family]={'records':len(new),'original_records':len(old),'added_glyph_cells':len(added),
                         'added_hangul':sum(0xac00<=c<=0xd7a3 for c in added),
                         'other_added_codepoints':sorted(c for c in added if not 0xac00<=c<=0xd7a3),
                         'delta_vs_001':sorted(delta),'delta_count':len(delta),
                         'demand_count':len(required),'demand_missing':[],
                         'atlas':[512,newh],'abc_bytes':len(output_abc),'native_bytes':len(output_native),
                         'capacity':(512//cw)*((newh-oldh)//ch),'unused_cells':(512//cw)*((newh-oldh)//ch)-len(added),
                         'all_original_pixels_exact':True,'entire_preview_exact':True,
                         'independent_decoded_rgba_sha256':hashlib.sha256(decoded).hexdigest(),
                         'endpoint_checks':endpoints,'affine_exact_checks':len(old)*33,
                         'linear_support_max_row':max_support,'rounded_crop_difference_indices':cropdiff,
                         'lookup_inputs':65536,'explicit_hits':lookup_hits,'fallback_inputs':65536-lookup_hits,
                         'new_glyph_checks':glyphs,'appendix_alpha_error_histogram':dict(sorted(differences.items())),
                         'appendix_alpha_max_error':alpha_max_error,'appendix_ink_support_exact':True,
                         'system_five_payloads_equal_001':system_identical}
        say(f'{family.upper()}: {len(new)} records, {len(added)} new cells, +{len(delta)} versus001; 65,536 lookups and independent BC3 pixel checks pass.')
    check(len(all_delta)==29,'29 unique additional Hangul union')
    check(len(coverage)==170 and all(not r['missing'] for r in coverage),'all170 entry-font coverage')
    after=snapshot(protected);check(before==after,'fixed protected hash/size/mtime before-after identity')
    for path,expected in identities.items():check(sha(Path(path))==expected,'final external dependency identity')
    check(sha(fontpath)==FONT_SHA and sha(iso003)==ISO003_SHA,'final font and ISO003 identities')
    report={'status':'STATIC_PASS_WITH_LIMITS','runtime_verified':False,'design_approved':False,
            'human_approved':False,'distribution_eligible':False,'iso_selection_changed':False,
            'scope':170,'additional_unique_hangul':len(all_delta),'additional_hangul_codepoints':sorted(all_delta),
            'verification_sha256':VERIFICATION_SHA,'demand_sha256':DEMAND_SHA,'font_sha256':FONT_SHA,
            'iso003_sha256':ISO003_SHA,'checker_sha256':sha(Path(__file__)),
            'families':families,'entry_coverage':coverage,'payload_hashes':{p:sha(CANDIDATE/p) for p in v['payload_hashes']},
            'checked_input_dependency_hashes':identities,'protected_fixed_paths_before_after':before,
            'prebuild_baseline_sha256':sha(baseline_path),'prebuild_baseline_matching_paths':len(historical),
            'aggregate_tests_run':False,'aggregate_tests_reason':'Parallel workers may add tests; focused audit only, no aggregate claims.',
            'method':'Independent ABC and RenderWare parsing, handwritten BC3 decoder with known vectors, exact rational and float32 sampler checks, independent lookup oracles. No candidate builder imported or executed. Pillow used for PNG, region handling and FreeType rasterization only.',
            'limits':['Not runtime/GPU verification, human font/wording approval, product integration or release eligibility.',
                      'Old-glyph exact sampler preservation is conditional on static normalized sampler model in font_sampling_review_001.',
                      'Added records retain endpoint-denominator UVs; correct new glyph GPU sampling, guards, visual design, baseline and UI fit remain unverified.',
                      'Fixed170 authored-demand scope does not close the full corpus, unresolved consumers or dynamic values.',
                      'No container loader, upload, residency, memory or lifetime proof; prose cells are not controller-icon capacity.',
                      'Fixed existing protected paths are hashed; concurrent new files outside this scope are intentionally neither frozen nor audited.',
                      'Preservation establishes observed before-after and matching known baseline identities, not historical absence of transient writes.']}
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    say(f'PASS: focused static audit, 170 entries, 482 added glyph cells, 29 unique additional Hangul; {len(before)} protected files unchanged. No aggregate suites run.')


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        say(f'FAIL: {type(error).__name__}: {error}')
        raise
    finally:
        LOG.write_text('\n'.join(MESSAGES)+'\n',encoding='utf-8')
