"""Frozen-code, isolated SIMPLE append candidate. No game integration or UI operations.
The audit supplies route-qualified demand. Biography prose is read independently.
Historical x/511,y/1023 endpoint generation is retained only for compatibility;
all sampling preservation/bounds evidence uses actual WIDTH*U / HEIGHT*V.
"""
import argparse, io, json, math, struct, sys
from pathlib import Path
sys.dont_write_bytecode = True
import PIL, PIL._imaging, PIL._imagingft, fontTools
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
from font_core import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE='work/biography_simple_candidate_001/assets'
FONT_DEFAULT=ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
BASE_MANIFEST_SHA='0add9d81e985f50d401f1b857054cf54b1e49b97034984f833b0791097861f8b'
CATALOG='workspace/text/reports/draft_worklist_010.json'
CATALOG_SHA='abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b'
ORIGINAL='extracted/jam/global_en/fe_font_simple.abc'
ORIGINAL_SHA='118cef59396720c070ea424a4202f019929a234e6b9d6e0c70aaab921a0f7520'
TXD='extracted/jam/global_en/global_en.txd'
TXD_SHA='07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'

def repertoire(obj):
    codes=[int(c[2:],16) for c in obj['codepoints']]
    need(codes==sorted(set(codes)) and ''.join(map(chr,codes))==obj['characters'],'Demand representations disagree')
    need(obj['count']==len(codes),'Demand count mismatch')
    need(all(32<=c<=65535 and not 0xd800<=c<=0xdfff for c in codes),'Unsupported demanded code')
    return set(codes)

def validate_preserved_records(original, baseline, final):
    need(len(original)==225 and [cp(r) for r in original[1:]]==list(range(32,256)),'Original character codes')
    need(len(baseline)==753,'Inherited record population')
    mapping={cp(r):r for r in final[1:]}
    need(final[0]==baseline[0],'Fallback record changed')
    oldcodes={cp(r) for r in baseline[1:]}
    need([r for r in final[1:] if cp(r) in oldcodes]==baseline[1:],'Inherited record bytes/order changed')
    for index,r in enumerate(original):
        q=final[0] if index==0 else mapping[cp(r)]
        need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Original U,metrics,code changed')
        for off in (4,12):
            ov=struct.unpack_from('<f',r,off)[0]; nv=struct.unpack_from('<f',q,off)[0]
            need(256*ov==1024*nv and struct.pack('<f',256*ov)==struct.pack('<f',1024*nv),'Original exact H*V changed')

def guard_sources(pins):
    for path,h in pins.items(): checked(ROOT/path,h)

def check_capacity(base_count,new_count):
    need(isinstance(base_count,int) and isinstance(new_count,int) and base_count>=0 and new_count>=0,'Invalid cell demand')
    need(base_count+new_count<=CAPACITY,'Atlas capacity overflow')

_apply_core_writes=apply_writes

def apply_writes(source,writes):
    allowed=set()
    for slot in range(528,CAPACITY):
        x,y=slot_xy(slot)
        allowed.update(((y//4+row)*128+x//4)*16 for row in range(7))
    need(all(w['offset'] in allowed and w['length']==80 for w in writes),'Protected inherited cell or invalid append writer')
    return _apply_core_writes(source,writes)

def frozen_inputs():
    freeze=json.loads((HERE/'code_freeze.json').read_bytes())
    need(freeze['status']=='FROZEN_BEFORE_FINAL_OUTPUTS','Unfrozen build')
    for name,h in freeze['files'].items(): checked(HERE/name,h)
    return freeze

def load_demand(binding, audit, catalog, prior_manifest):
    need(audit['audit_id']=='ui_font_requirements_011' and audit['unique_draft_count']==426,'Wrong audit population')
    need(audit['catalog_path']==CATALOG and audit['catalog_sha256']==CATALOG_SHA,'Wrong catalog binding')
    need(len(catalog['records'])==426 and catalog['authored_unique_primary_records']==426,'Wrong catalog population')
    cat={e['wording_id']:e for e in catalog['records']}
    per=audit['per_font_requirements']['FONT_SIMPLE']
    entries=[e for e in audit['entries'] if 'FONT_SIMPLE' in e['required_font_families']]
    need(len(entries)==188==per['primary_record_count'],'SIMPLE route count drift')
    need({e['wording_id'] for e in entries}==set(per['wording_ids']),'SIMPLE route membership drift')
    demand=set()
    for e in entries:
        c=cat[e['wording_id']]
        need(e['id']==c['id'] and e['draft_text']==c['draft_text'] and e['draft_sha256']==c['draft_sha256'],'Audit/catalog wording mismatch')
        need(sha(e['draft_text'].encode('utf-8'))==c['draft_text_utf8_sha256'],'Draft text digest mismatch')
        demand |= repertoire(e['rendered_glyph_repertoire'])
    need(demand==repertoire(per['demand']),'Per-entry SIMPLE demand mismatch')
    bio=set(); units=0
    for path,h in prior_manifest['draft_inputs'].items():
        d=json.loads(checked(ROOT/path,h))
        need(not any(d[k] for k in ('selected_for_build','human_approval','distribution_eligible','runtime_verified')),'Biography input policy drift')
        for e in d['entries']:
            text=e['draft_prose']; units+=1
            need(all(32<=ord(c)<=65535 and not 0xd800<=ord(c)<=0xdfff for c in text),'Biography unsupported control/code')
            bio.update(map(ord,text))
    need(len(prior_manifest['draft_inputs'])==9 and units==119 and len(bio)==485,'Biography scope drift')
    need(demand|bio==repertoire(audit['combined_SIMPLE']['deduplicated_union']),'Combined audit union mismatch')
    return demand,bio,entries

def build_data(font_path=FONT_DEFAULT):
    freeze=frozen_inputs()
    binding=json.loads((HERE/'input_binding.json').read_bytes())
    pins={binding['audit_path']:binding['audit_sha256'], CATALOG:CATALOG_SHA,
          BASE+'/manifest.json':BASE_MANIFEST_SHA, ORIGINAL:ORIGINAL_SHA, TXD:TXD_SHA}
    audit=json.loads(checked(ROOT/binding['audit_path'],binding['audit_sha256']))
    catalog=json.loads(checked(ROOT/CATALOG,CATALOG_SHA))
    previous=json.loads(checked(ROOT/BASE/'manifest.json',BASE_MANIFEST_SHA))
    pins.update(audit['source_hashes']);pins.update(previous['source_hashes_before_and_after'])
    prior={}
    for name in ('fe_font_simple.abc','atlas.bc3','fe_font_simple.native_texture.bin','glyph_map.json'):
        path=BASE+'/'+name; h=previous['payload_hashes'][name]
        pins[path]=h; prior[name]=checked(ROOT/path,h)
    guard_sources(pins)
    simple,bio,entries=load_demand(binding,audit,catalog,previous)
    old=records(checked(ROOT/ORIGINAL,ORIGINAL_SHA));base=records(prior['fe_font_simple.abc'])
    basemap={cp(r):r for r in base[1:]}; demand=simple|bio
    need(bio<=set(basemap),'Baseline no longer covers biography prose')
    missing=sorted(demand-set(basemap))
    reported=audit['combined_SIMPLE']['standalone_biography001']
    need(missing==sorted(repertoire(reported['combined_missing'])) and len(missing)==125,'Exact audit011 missing set drift')
    need(missing==binding['new_codepoints'],'Final bound glyph set drift')
    need(all(0xac00<=c<=0xd7a3 for c in missing),'Unexpected non-Hangul append demand')
    basemaps=json.loads(prior['glyph_map.json']); need(len(basemaps)==528,'Inherited glyph slots')
    check_capacity(len(basemaps),len(missing))
    originalnative,countchunk,extension,version=find_source_native(checked(ROOT/TXD,TXD_SHA))
    _,_,originalpixels=parse_native(originalnative)
    _,_,source=parse_native(prior['fe_font_simple.native_texture.bin'])
    need(source==prior['atlas.bc3'] and source[:512*256]==originalpixels,'Source texture ancestry')
    before=Image.frombytes('RGBA',(512,1024),source,'bcn',3)
    fontbytes=checked(font_path,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap()
        versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
    need('Open Font License' in license_text,'Font license metadata')
    font=ImageFont.truetype(io.BytesIO(fontbytes),16)
    writes=[]; glyphs=[]; added=[]; rastertiles={}
    for i,c in enumerate(missing):
        slot=528+i; x,y=slot_xy(slot)
        need(before.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'Append cell already contains ink')
        tile,box=raster(font,c,cmap); rastertiles[c]=tile
        encoded=encode_bc3(tile);need(encoded==encode_bc3(tile),'Nondeterministic BC3 encoding')
        # Historical inherited profile only, not pixel-index or GPU normalization proof.
        added.append(struct.pack('<4f3hH',x/511,y/1023,(x+19)/511,(y+24)/1023,0,18,18,c))
        glyphs.append(dict(codepoint=c,character=chr(c),allocation=[x,y,20,28],sample=[x,y,20,25],ink_bbox=box,slot=slot,provenance='audit011_current426_SIMPLE_route_demand',cmap_glyph=cmap[c]))
        writes.extend(planned_cell_writes(source,slot,encoded,c))
    pixels=apply_writes(source,writes)
    decoded=Image.frombytes('RGBA',(512,1024),pixels,'bcn',3)
    final=[base[0]]+sorted(base[1:]+added,key=cp)
    validate_preserved_records(old,base,final)
    for r in base:
        rect=linear_support(r)
        need(before.crop(rect).tobytes()==decoded.crop(rect).tobytes(),'Inherited W*U/H*V sampling support changed')
    loss=[];support=[]
    for g in glyphs:
        c=g['codepoint'];x,y,w,h=g['allocation'];r=strict_lookup(final,c)
        tile=decoded.crop((x,y,x+w,y+h)).getchannel('A'); oldalpha=rastertiles[c].getchannel('A')
        need(tile.getbbox() is not None and list(tile.getbbox())==g['ink_bbox'],'Decoded raster bounds/empty')
        aa=tile.tobytes();bb=oldalpha.tobytes()
        need(all(bool(a)==bool(b) for a,b in zip(aa,bb)),'Raster binary ink mask changed')
        rect=linear_support(r)
        need(decoded.crop(rect).getchannel('A').getbbox() is not None,'New actual sampling support has no ink')
        for yy in range(rect[1],rect[3]):
            for xx in range(rect[0],rect[2]):
                if not(x<=xx<x+w and y<=yy<y+h):need(decoded.getpixel((xx,yy))[3]==0,'Neighbor ink in new sampling support')
        u,v,U,V=struct.unpack_from('<4f',r)
        support.append(dict(codepoint=c,actual_texel_endpoints=[512*u,1024*v,512*U,1024*V],linear_support=list(rect),foreign_ink=False))
        errors=[abs(a-b) for a,b in zip(aa,bb)]
        loss.append(dict(codepoint=c,alpha_max_abs_error=max(errors),alpha_changed_pixels=sum(a!=b for a,b in zip(aa,bb)),binary_ink_mask_equal=True,raster_alpha_sha256=sha(bb),decoded_alpha_sha256=sha(aa)))
    for c in demand: strict_lookup(final,c)
    header=bytearray(prior['fe_font_simple.abc'][:28]);struct.pack_into('<H',header,22,max(cp(r) for r in final[1:]));struct.pack_into('<I',header,24,len(final))
    abc=bytes(header)+b''.join(final);need(records(abc)==final,'ABC serialization')
    native=prior['fe_font_simple.native_texture.bin'][:116]+pixels+prior['fe_font_simple.native_texture.bin'][-12:]
    parse_native(native)
    countchunk=bytearray(countchunk);struct.pack_into('<H',countchunk,12,1)
    body=bytes(countchunk)+native+extension;txd=struct.pack('<3I',22,len(body),version)+body
    need(find_source_native(txd)[0]==native,'One-texture TXD readback')
    chart=Image.new('RGB',(1000,90+math.ceil(len(glyphs)/10)*72),(239,239,239));draw=ImageDraw.Draw(chart)
    draw.text((12,12),'125 NEW SIMPLE GLYPHS / DECODED BC3 / STATIC ONLY / NOT RUNTIME',fill=(140,20,20))
    draw.text((12,32),'Current 426 proven SIMPLE routes + inherited nine biographies. No integration or visual approval.',fill=(30,30,30))
    draw.text((12,52),'Historical UV generation retained; actual sampling evidence uses W*U and H*V.',fill=(30,30,30))
    for i,g in enumerate(glyphs):
        x=i%10*100+12;y=90+i//10*72;ax,ay,w,h=g['allocation']
        mask=decoded.crop((ax,ay,ax+w,ay+h)).getchannel('A').resize((w*2,h*2),Image.Resampling.NEAREST)
        chart.paste((20,20,20),(x,y),mask);draw.text((x+42,y+10),'U+%04X'%g['codepoint'],fill=(30,30,30))
    payloads={'fe_font_simple.abc':abc,'fe_font_simple.native_texture.bin':native,'fe_font_simple.txd':txd,'atlas.bc3':pixels,
              'atlas_decoded.png':png(decoded),'glyph_map.json':js(basemaps+glyphs),'raster_decode_checks.json':js(loss),
              'actual_sampling_support.json':js(support),'new_125_glyphs_STATIC_NOT_RUNTIME.png':png(chart),
              'bc3_expected_writes.json':js([{k:v for k,v in w.items() if k!='data'}|{'final_sha256':sha(w['data'])} for w in writes])}
    guard_sources(pins);checked(font_path,FONT_SHA);frozen_inputs()
    dependencies={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes()) for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
    report=dict(schema_version=1,candidate_id='simple_unified_candidate_002',status='STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',runtime_verified=False,human_approval=False,selected_for_game_build=False,distribution_eligible=False,
        scope='Audit011 current426 catalog: 188 statically proven/conditional SIMPLE records plus all nine exact pinned biography drafts; not all426 font families, outside426 authored37, unresolved13, dynamic inputs, or whole game.',
        audit_path=binding['audit_path'],audit_sha256=binding['audit_sha256'],catalog_path=CATALOG,catalog_sha256=CATALOG_SHA,
        coverage=dict(current_catalog_records=426,proven_or_conditional_SIMPLE_records=188,biography_profiles=9,biography_prose_units=119,simple_codepoints=len(simple),biography_codepoints=len(bio),union_codepoints=len(demand),missing_before=len(missing),missing_after=0,new_codepoints=missing,total_records=len(final),mapped_codepoints=len(final)-1,fallback_for_demand=False),
        profile=dict(atlas=[512,1024],allocation_cell=[20,28],sample=[20,25],metric_height=23,metrics=[0,18,18],font_size=16,draw_origin=[2,5],capacity=675,used_append_cells=653,free_append_cells=22,uv_generation='Historical inherited x/511,y/1023 endpoints retained for compatibility only; not exact pixel-index normalization or runtime validation.',sampling='All support checks use actual WIDTH*U and HEIGHT*V; no WIDTH-1/HEIGHT-1 sampling proof.'),
        preservation=dict(inherited_records_byte_exact=753,inherited_order_preserved=True,linear_support_rgba_identical=753,original_records_exact_WU_HV=225,original_bc3_bytes=len(originalpixels),original_bc3_sha256=sha(originalpixels),inherited_blocks_not_reencoded=True,non_target_blocks_preserved=True),
        source_hashes_before_and_after=pins,code_freeze=freeze,draft_inputs=previous['draft_inputs'],font=dict(sha256=FONT_SHA,path_hint=str(font_path),versions=versions,license='SIL OFL 1.1',license_url='https://github.com/quiple/galmuri/blob/main/ofl.md',license_metadata=license_text),
        dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__,file_sha256=dependencies),
        bc3_loss=dict(lossy=True,alpha_max_abs_error=max(x['alpha_max_abs_error'] for x in loss),alpha_changed_pixels=sum(x['alpha_changed_pixels'] for x in loss),binary_ink_masks_equal=125),
        write_plan=dict(source=BASE+'/atlas.bc3',new_slots=[528,652],cell_writers=125,nonoverlapping_row_writes=len(writes),abc_changes='Only max/count header fields and125 sorted added records; all753 inherited records unchanged.',native_changes='Only planned BC3 blocks; source header/extension unchanged.',txd='Standalone one-texture dictionary; NOT a replacement for global_en.txd.'),
        limits=['No UI, emulator, process, window, input, or runtime operations.', 'No source, existing candidate, translation, JAM, ISO, canonical, README, or STATUS modifications.', 'This is glyph supply only, not layout/readability approval, texture loading/residency, GPU filtering, or reachable rendering proof.', 'Source-derived assets remain local and are not distribution-ready.', 'New chart is a decoded atlas-cell diagnostic, not an actual-sampling or biography scene preview. No biography preview is regenerated; its existing full-style preview remains separate.', 'Inherited historical endpoint generation is not runtime-validated. Independent decoder tests are static and authored by the same worker, not independent human review.'],
        payload_hashes={n:sha(v) for n,v in payloads.items()},payload_sizes={n:len(v) for n,v in payloads.items()},expected_outputs=sorted([*payloads,'manifest.json']))
    payloads['manifest.json']=js(report)
    return payloads,report

def write_outputs(out,payloads):
    out=out.resolve();need(out.is_relative_to(HERE) and out!=HERE,'Output must remain inside candidate')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in payloads),'Unsafe output name')
    if out.exists():raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for name,data in payloads.items():
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(data)
        need(target.read_bytes()==data,'Final readback mismatch')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check-existing',action='store_true');args=p.parse_args()
    if not args.check_existing and (HERE/'assets').exists():raise FileExistsError('Final assets already exist')
    payloads,report=build_data()
    if args.check_existing:
        for n,data in payloads.items():need((HERE/'assets'/n).read_bytes()==data,'Determinism failure: '+n)
        print('PASS: all %d outputs reproduce byte-for-byte; pinned sources and frozen code unchanged.'%len(payloads))
    else:
        write_outputs(HERE/'assets',payloads); print(json.dumps(report['coverage']))
if __name__=='__main__':main()
