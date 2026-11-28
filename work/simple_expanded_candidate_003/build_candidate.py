"""Frozen isolated SIMPLE003 font build. File-only, no integration or UI.
Demand is exactly audit013/catalog012: 335 SIMPLE records and 119 biography units.
Existing records use V/2; new records use the distinct historical endpoint profile.
All sampling assertions use actual W*U/H*V, never pixel-index normalization.
"""
import argparse, io, json, math, struct, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode=True
import PIL, PIL._imaging, PIL._imagingft, fontTools
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
from font_core import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE='work/simple_unified_candidate_002/assets'
AUDIT='work/analysis/ui_font_requirements_013.json'
CATALOG='workspace/text/reports/draft_worklist_012.json'
ORIGINAL='extracted/jam/global_en/fe_font_simple.abc'
TXD='extracted/jam/global_en/global_en.txd'
FONT=ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'

def repertoire(o):
    a=[int(c[2:],16) for c in o['codepoints']]
    need(a==sorted(set(a)) and ''.join(map(chr,a))==o['characters'] and len(a)==o['count'],'Demand representation mismatch')
    need(all(32<=c<=65535 and not 0xd800<=c<=0xdfff for c in a),'Unsupported demanded code')
    return set(a)

def rendered(e):
    text=e['draft_text'];masked=set()
    for control in e['controls']:
        offset=control.get('offset',control.get('offset_utf16_units'));token=control['token']
        need(isinstance(offset,int) and text[offset:offset+len(token)]==token,'Control token mismatch')
        span=set(range(offset,offset+len(token)));need(not span&masked,'Control overlap');masked|=span
    result={ord(c) for i,c in enumerate(text) if i not in masked}
    need(result==repertoire(e['rendered_glyph_repertoire']),'Independent text/control demand mismatch')
    return result

def guard_sources(pins):
    for p,h in pins.items():checked(ROOT/p,h)

def frozen_inputs():
    f=json.loads((HERE/'code_freeze.json').read_bytes())
    need(f['status']=='FROZEN_BEFORE_FINAL_OUTPUTS','Unfrozen build')
    for p,h in f['files'].items():checked(HERE/p,h)
    return f

def check_capacity(old,new):
    need(type(old) is int and type(new) is int and old>=0 and new>=0 and old+new<=1600,'Atlas capacity overflow')

def driver_model(w,h):
    need(type(w) is int and type(h) is int and w>=4 and h>=4 and not w&(w-1) and not h&(h-1),'Require power-of-two dimensions')
    u,v=w.bit_length()-1,h.bit_length()-1;need(u<16 and v<16,'Exponent field overflow')
    word=((((((v<<4)|u)<<4)|1)<<8)|15);word=((((word<<4)|2)<<4)|9)
    return (1<<(u+v),word)

def scale_record(r):
    q=bytearray(r)
    for off in (4,12):struct.pack_into('<f',q,off,struct.unpack_from('<f',r,off)[0]/2)
    q=bytes(q)
    need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Inherited U/metrics/code changed')
    for off in (4,12):
        a=struct.unpack_from('<f',r,off)[0];b=struct.unpack_from('<f',q,off)[0]
        need(Fraction(a)*1024==Fraction(b)*2048 and f32(a*1024)==f32(b*2048),'Inherited exact H*V changed')
    return q

def validate_preserved_records(original,baseline,final):
    need(len(original)==225 and len(baseline)==878,'Inherited population')
    need([cp(r) for r in original[1:]]==list(range(32,256)),'Original codes')
    mapping={cp(r):r for r in final[1:]}
    need(final[0]==scale_record(baseline[0]),'Fallback mutation')
    oldcodes={cp(r) for r in baseline[1:]}
    need([r for r in final[1:] if cp(r) in oldcodes]==[scale_record(r) for r in baseline[1:]],'Inherited record mutation/deletion/order')
    for i,r in enumerate(original):
        q=final[0] if i==0 else mapping[cp(r)]
        need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Original U/metrics/code mutation')
        for off in (4,12):
            a=struct.unpack_from('<f',r,off)[0];b=struct.unpack_from('<f',q,off)[0]
            need(Fraction(a)*256==Fraction(b)*2048 and f32(a*256)==f32(b*2048),'Original exact H*V mutation')

_apply=apply_writes
def apply_writes(source,writes):
    allowed=set()
    for slot in range(653,1600):
        x,y=slot_xy(slot)
        allowed.update(((y//4+k)*128+x//4)*16 for k in range(7))
    need(all(w['offset'] in allowed and w['length']==80 for w in writes),'Protected inherited cell or invalid append writer')
    return _apply(source,writes)

def native_bytes(old,pixels):
    need(len(pixels)==512*2048,'Native payload size')
    h=bytearray(old[:116]);struct.pack_into('<I',h,4,len(pixels)+116);struct.pack_into('<I',h,16,len(pixels)+92)
    struct.pack_into('<H',h,106,2048);struct.pack_into('<I',h,112,len(pixels))
    allowed=set(range(4,8))|set(range(16,20))|set(range(106,108))|set(range(112,116))
    need(all(h[i]==old[i] for i in range(116) if i not in allowed),'Unplanned native header edits')
    result=bytes(h)+pixels+old[-12:];parse_native(result);return result

def load_demand(binding,audit,catalog,prior):
    need(audit['audit_id']=='ui_font_requirements_013' and audit['unique_draft_count']==573,'Wrong frozen audit')
    need(audit['catalog_path']==CATALOG and audit['catalog_sha256']==binding['pinned_inputs'][CATALOG],'Wrong catalog binding')
    need(len(catalog['records'])==catalog['authored_unique_primary_records']==573,'Catalog population drift')
    need(audit['unresolved_consumer_draft_count']==13 and audit['excluded_tentative_combat_round16'],'Scope exclusion drift')
    cat={e['wording_id']:e for e in catalog['records']};simple=set()
    entries=[e for e in audit['entries'] if 'FONT_SIMPLE' in e['required_font_families']]
    per=audit['per_font_requirements']['FONT_SIMPLE']
    need(len(entries)==335==per['primary_record_count'],'SIMPLE population drift')
    need({e['wording_id'] for e in entries}==set(per['wording_ids']),'Route membership drift')
    for e in entries:
        c=cat[e['wording_id']]
        need(e['id']==c['id'] and e['draft_text']==c['draft_text'] and e['draft_sha256']==c['draft_sha256'],'Wording mismatch')
        need(sha(e['draft_text'].encode())==c['draft_text_utf8_sha256'],'Wording digest mismatch')
        simple|=rendered(e)
    need(simple==repertoire(per['demand']) and len(simple)==628,'SIMPLE demand drift')
    bio=set();units=0
    for p,h in prior['draft_inputs'].items():
        d=json.loads(checked(ROOT/p,h))
        need(not any(d[k] for k in ('selected_for_build','human_approval','distribution_eligible','runtime_verified')),'Biography input policy drift')
        for e in d['entries']:
            text=e['draft_prose'];need(all(32<=ord(c)<=65535 and not 0xd800<=ord(c)<=0xdfff for c in text),'Biography unsupported control')
            bio.update(map(ord,text));units+=1
    need(len(prior['draft_inputs'])==9 and units==119 and len(bio)==485,'Biography population drift')
    demand=simple|bio
    need(demand==repertoire(audit['combined_SIMPLE']['deduplicated_union']) and len(demand)==723 and sum(0xac00<=c<=0xd7a3 for c in demand)==690,'Combined scope drift')
    return simple,bio,entries

def build_data():
    freeze=frozen_inputs();binding=json.loads((HERE/'input_binding.json').read_bytes())
    need(driver_model(512,2048)==(1048576,0x0B910F29),'Driver size/descriptor model')
    pins=dict(binding['pinned_inputs']);guard_sources(pins)
    audit=json.loads(checked(ROOT/AUDIT,pins[AUDIT]));catalog=json.loads(checked(ROOT/CATALOG,pins[CATALOG]))
    prior=json.loads(checked(ROOT/BASE/'manifest.json',pins[BASE+'/manifest.json']))
    for source in (audit['source_hashes'],prior['source_hashes_before_and_after'],prior['draft_inputs']):
        for p,h in source.items():need(p not in pins or pins[p]==h,'Conflicting source pin');pins[p]=h
    blobs={}
    for n,h in prior['payload_hashes'].items():pins[BASE+'/'+n]=h;blobs[n]=checked(ROOT/BASE/n,h)
    guard_sources(pins)
    simple,bio,entries=load_demand(binding,audit,catalog,prior);demand=simple|bio
    base=records(blobs['fe_font_simple.abc']);original=records(checked(ROOT/ORIGINAL,pins[ORIGINAL]));oldcodes={cp(r) for r in base[1:]}
    missing=sorted(demand-oldcodes)
    need(missing==binding['new_codepoints'] and len(missing)==39 and all(0xac00<=c<=0xd7a3 for c in missing),'Exact39 additions drift')
    need(set(missing)==repertoire(audit['combined_SIMPLE']['actual_unified_SIMPLE002']['combined_missing']),'Audit missing mismatch')
    need(bio<=oldcodes,'Biography supply regression')
    glyphmap=json.loads(blobs['glyph_map.json']);need(len(glyphmap)==653,'Inherited cells');check_capacity(653,len(missing))
    _,_,basepixels=parse_native(blobs['fe_font_simple.native_texture.bin']);need(basepixels==blobs['atlas.bc3'] and len(basepixels)==524288,'Inherited BC3')
    srcnative,countchunk,extension,version=find_source_native(checked(ROOT/TXD,pins[TXD]))
    need(struct.unpack_from('<H',checked(ROOT/TXD,pins[TXD]),24)[0]==73,'Original dictionary population')
    originalpixels=parse_native(srcnative)[2];need(basepixels[:131072]==originalpixels,'Original BC3 ancestry')
    template=basepixels+bytes(524288);before=Image.frombytes('RGBA',(512,2048),template,'bcn',3)
    fontbytes=checked(FONT,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap();versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
    need('Open Font License' in license_text,'Font rights metadata')
    font=ImageFont.truetype(io.BytesIO(fontbytes),16);writes=[];newglyphs=[];added=[];rasters={}
    for i,c in enumerate(missing):
        slot=653+i;x,y=slot_xy(slot)
        need(before.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'Append cell contains prior ink')
        tile,box=raster(font,c,cmap);again,box2=raster(font,c,cmap);need(tile.tobytes()==again.tobytes() and box==box2,'Raster nondeterminism');rasters[c]=tile
        encoded=encode_bc3(tile);need(encoded==encode_bc3(tile),'BC3 nondeterminism')
        added.append(struct.pack('<4f3hH',x/511,y/2047,(x+19)/511,(y+24)/2047,0,18,18,c))
        newglyphs.append(dict(codepoint=c,character=chr(c),allocation=[x,y,20,28],sample=[x,y,20,25],ink_bbox=box,slot=slot,provenance='frozen_audit013_SIMPLE335_plus_biography119',cmap_glyph=cmap[c]))
        writes.extend(planned_cell_writes(template,slot,encoded,c))
    pixels=apply_writes(template,writes);decoded=Image.frombytes('RGBA',(512,2048),pixels,'bcn',3)
    final=[scale_record(base[0])]+sorted([scale_record(r) for r in base[1:]]+added,key=cp)
    validate_preserved_records(original,base,final)
    mapping={cp(r):r for r in final[1:]};supports=[]
    for i,r in enumerate(base):
        q=final[0] if i==0 else mapping[cp(r)];rect=linear_support(r,1024)
        need(rect==linear_support(q) and before.crop(rect).tobytes()==decoded.crop(rect).tobytes(),'Inherited sampling support mutation')
        supports.append(dict(inherited_record=i,codepoint=cp(r),support=list(rect),old_uv_hex=r[:16].hex(),new_uv_hex=q[:16].hex(),rgba_sha256=sha(decoded.crop(rect).tobytes())))
    losses=[];new_support=[]
    for g in newglyphs:
        c=g['codepoint'];x,y,w,h=g['allocation'];aa=decoded.crop((x,y,x+w,y+h)).getchannel('A');bb=rasters[c].getchannel('A')
        need(aa.getbbox() is not None and list(aa.getbbox())==g['ink_bbox'],'Decoded ink bounds')
        a,b=aa.tobytes(),bb.tobytes();need(all(bool(m)==bool(n) for m,n in zip(a,b)),'Raster binary mask changed')
        rect=linear_support(mapping[c]);ink=aa.getbbox()
        need(rect[0]<=x+ink[0] and rect[1]<=y+ink[1] and rect[2]>=x+ink[2] and rect[3]>=y+ink[3],'Actual sample clips ink')
        for yy in range(rect[1],rect[3]):
            for xx in range(rect[0],rect[2]):
                if not(x<=xx<x+w and y<=yy<y+h):need(decoded.getpixel((xx,yy))[3]==0,'Foreign sampled neighbor ink')
        new_support.append(dict(codepoint=c,slot=g['slot'],actual_texel_endpoints=[v*d for v,d in zip(struct.unpack_from('<4f',mapping[c]),(512,2048,512,2048))],linear_support=list(rect),foreign_ink=False))
        losses.append(dict(codepoint=c,alpha_max_abs_error=max(abs(m-n) for m,n in zip(a,b)),alpha_changed_pixels=sum(m!=n for m,n in zip(a,b)),binary_ink_mask_equal=True,raster_alpha_sha256=sha(b),decoded_alpha_sha256=sha(a)))
    for c in demand:strict_lookup(final,c)
    for c in range(65536):
        try:found=strict_lookup(final,c)
        except ValueError:found=final[0]
        need(found==mapping.get(c,final[0]),'Exhaustive uint16 lookup mismatch')
    header=bytearray(blobs['fe_font_simple.abc'][:28]);struct.pack_into('<I',header,12,2048);struct.pack_into('<H',header,22,max(mapping));struct.pack_into('<I',header,24,len(final))
    abc=bytes(header)+b''.join(final);need(records(abc)==final,'ABC readback')
    native=native_bytes(blobs['fe_font_simple.native_texture.bin'],pixels)
    countchunk=bytearray(countchunk);struct.pack_into('<H',countchunk,12,1)
    body=bytes(countchunk)+native+extension;txd=struct.pack('<3I',22,len(body),version)+body;need(find_source_native(txd)[0]==native,'One-texture TXD readback')
    chart=Image.new('RGB',(1000,90+math.ceil(39/10)*72),(239,239,239));draw=ImageDraw.Draw(chart)
    for y,text in ((12,'39 NEW SIMPLE GLYPHS / DECODED BC3 / STATIC ONLY / NOT RUNTIME'),(32,'Frozen573 catalog:335 SIMPLE primary records + nine biographies /119 units.'),(52,'512x2048;692/1600 cells. Historical new UV profile is not pixel-index normalization.')):draw.text((12,y),text,fill=(80,25,25))
    for i,g in enumerate(newglyphs):
        x=i%10*100+12;y=90+i//10*72;ax,ay,w,h=g['allocation'];mask=decoded.crop((ax,ay,ax+w,ay+h)).getchannel('A').resize((w*2,h*2),Image.Resampling.NEAREST)
        chart.paste((20,20,20),(x,y),mask);draw.text((x+42,y+10),'U+%04X'%g['codepoint'],fill=(30,30,30))
    payloads={'fe_font_simple.abc':abc,'fe_font_simple.native_texture.bin':native,'fe_font_simple.txd':txd,'atlas.bc3':pixels,'atlas_decoded.png':png(decoded),'glyph_map.json':js(glyphmap+newglyphs),'raster_decode_checks.json':js(losses),'actual_sampling_support.json':js(new_support),'inherited_sampling_preservation.json':js(supports),'new_39_glyphs_STATIC_NOT_RUNTIME.png':png(chart),'bc3_expected_writes.json':js([{k:v for k,v in w.items() if k!='data'}|{'final_sha256':sha(w['data'])} for w in writes])}
    guard_sources(pins);checked(FONT,FONT_SHA);frozen_inputs()
    dependencies={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes()) for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
    report=dict(schema_version=1,candidate_id='simple_expanded_candidate_003',status='STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',**binding['approval'],audit_path=AUDIT,audit_sha256=pins[AUDIT],catalog_path=CATALOG,catalog_sha256=pins[CATALOG],
        scope='Frozen573 primary catalog; only335 statically proven/conditional SIMPLE records plus9 exact biography drafts/119 units. No pending combat16, training58, character21, unresolved13, dynamic inputs, other-font or whole-game coverage claim.',exclusions=binding['exclusions'],
        coverage=dict(current_catalog_records=573,proven_or_conditional_SIMPLE_records=335,biography_profiles=9,biography_prose_units=119,simple_codepoints=len(simple),biography_codepoints=len(bio),union_codepoints=723,union_hangul=690,missing_before=39,missing_after=0,new_codepoints=missing,total_records=len(final),mapped_codepoints=len(final)-1,fallback_for_demand=False,uint16_lookup_checks=65536),
        profile=dict(atlas=[512,2048],allocation_cell=[20,28],sample=[20,25],metric_height=23,metrics=[0,18,18],font_size=16,draw_origin=[2,5],capacity=1600,used_append_cells=692,free_append_cells=908,inherited_uv='All878 records retain U/metrics/code; both V fields divided by2 exactly.',new_uv='Historical per-dimension endpoint profile x/511,y/2047,(x+19)/511,(y+24)/2047. Not pixel-index normalization and not runtime validated.',sampling='Support uses WIDTH*U,HEIGHT*V, with linear-filter neighbor extent.'),
        preservation=dict(inherited_records_U_metrics_code_exact=878,inherited_order_preserved=True,inherited_records_V_exactly_halved=878,linear_support_rgba_identical=878,original_records_exact_WU_HV=225,original_bc3_bytes=131072,original_bc3_sha256=sha(originalpixels),inherited_blocks_not_reencoded=True,non_target_blocks_preserved=True,old_compressed_rows_contiguous_before_declared_new_slot_writes=True),
        source_hashes_before_and_after=pins,code_freeze=freeze,draft_inputs=prior['draft_inputs'],font=dict(sha256=FONT_SHA,path_hint=str(FONT),versions=versions,license='SIL OFL1.1',license_url='https://github.com/quiple/galmuri/blob/main/ofl.md',license_metadata=license_text),dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__,file_sha256=dependencies),
        bc3_loss=dict(lossy=True,alpha_max_abs_error=max(x['alpha_max_abs_error'] for x in losses),alpha_changed_pixels=sum(x['alpha_changed_pixels'] for x in losses),binary_ink_masks_equal=39),
        write_plan=dict(source=BASE+'/atlas.bc3',template='524288 unchanged source bytes followed by524288 transparent zero BC3 bytes, then273 disjoint80-byte row writes.',new_slots=[653,691],cell_writers=39,nonoverlapping_row_writes=273,abc_changes='Height, max/count, inherited V/2,39 sorted new24-byte records only.',native_changes='Root/struct lengths, height, payload length, declared BC3 writers and transparent extension only.',txd='Standalone one-texture dictionary; never a replacement for the73-texture global_en.txd.'),
        memory=dict(bc3_payload_bytes=1048576,bc3_delta_vs002=524288,modeled_driver_payload_request_bytes=1048576,modeled_resource_object_request_bytes=20,resource_object_excludes_allocator_metadata=True,one_texture_native_bytes=len(native),one_texture_txd_bytes=len(txd),abc_bytes=len(abc),abc_delta_vs002=len(abc)-len(blobs['fe_font_simple.abc']),dictionary_staging_delta_if_other_assets_unchanged=524288,conditional_coexisting_staging_and_resource_delta=1048576,conditional_lifetime='The two-buffer increment applies only while normal dictionary staging and deserialized compressed resource coexist; not total peak memory.',offline_RGBA_bytes=4194304,offline_RGBA_is_not_compressed_runtime_allocation=True,gpu_fit_proven=False,free_contiguous_memory_known=False,simultaneous_dictionary_lifetimes_known=False,driver_descriptor_model='0x0B910F29',driver_dimension_exponents=[9,11]),
        limits=['No UI, emulator, process, window, focus, input or runtime operations.','No original, old candidate, translation prose, JAM, ISO, canonical or README edits.','Glyph supply and static sampling support only. Layout/readability,2048 texture loading,GPU acceptance,residency and peak memory remain unverified.','Actual added glyph allocations reach y1040 and their ink crosses1024; unused deep-end coverage is synthetic test evidence only.','Source-derived assets are local development evidence, not distribution-ready.','The chart is decoded atlas-cell evidence, not a gameplay preview or a visual-design approval.','Separate parser/decoder is algorithmically independent but authored by this builder worker; a separate reviewer must assess the frozen output.'],
        payload_hashes={n:sha(v) for n,v in payloads.items()},payload_sizes={n:len(v) for n,v in payloads.items()},expected_outputs=sorted([*payloads,'manifest.json']))
    payloads['manifest.json']=js(report);return payloads,report

def write_outputs(out,payloads):
    out=out.resolve();need(out.is_relative_to(HERE) and out!=HERE,'Output must stay inside candidate')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in payloads),'Unsafe output path')
    if out.exists():raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for n,data in payloads.items():
        with (out/n).open('xb') as f:f.write(data)
        need((out/n).read_bytes()==data,'Final write readback mismatch')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check-existing',action='store_true');a=p.parse_args()
    if not a.check_existing and (HERE/'assets').exists():raise FileExistsError('Final assets already exist')
    payloads,report=build_data()
    if a.check_existing:
        need({p.name for p in (HERE/'assets').iterdir()}==set(payloads),'Unexpected asset inventory')
        for n,data in payloads.items():need((HERE/'assets'/n).read_bytes()==data,'Byte-exact reproduction failure: '+n)
        print('PASS: all12 outputs reproduce byte-for-byte from frozen code and unchanged pinned inputs.')
    else:write_outputs(HERE/'assets',payloads);print(json.dumps(report['coverage']))
