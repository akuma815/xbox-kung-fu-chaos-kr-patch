"""Isolated file-only ORNATE 512x2048 development candidate. Never integrates a game.
All outputs stay under this directory. Exact source H*V, not endpoint crop equality,
is the old-sampling contract. Inherited slots are fixed; new codes append sorted.
"""
from __future__ import annotations
import argparse
import bisect
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
import PIL
from PIL import Image, ImageDraw, ImageFont, features
import PIL._imaging
import PIL._imagingft
import fontTools
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIT = 'work/analysis/ui_font_requirements_010.json'
AUDIT_SHA = '75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900'
BASE = 'work/font_expanded_candidates_002'
BASE_MANIFEST_SHA = 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79'
TXD = 'extracted/jam/global_en/global_en.txd'
TXD_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
ORIGINAL_ABC = 'extracted/jam/global_en/fe_font_ornate.abc'
ORIGINAL_ABC_SHA = '93dad7d728b1546a0f93badbc83edbc1933e5a082414072907f86c012053ac1b'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
FONT_DEFAULT = ROOT.parents[1] / 'Font/Galmuri11.ttf'
WIDTH, HEIGHT, ORIGINAL_HEIGHT, BASE_HEIGHT = 512, 2048, 512, 1024
CELL_W, CELL_H, SAMPLE_H = 28, 36, 33
FONT_SIZE, METRIC_H = 24, 31
COLS, CAPACITY, INHERITED = 18, 756, 143


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def js(value):
    return (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8')


def checked(path, digest):
    data = path.read_bytes()
    need(sha(data) == digest, 'Input identity mismatch: '+str(path))
    return data


def f32(n):
    return struct.unpack('<f', struct.pack('<f', n))[0]


def cp(record):
    need(len(record) == 24, 'Record size')
    return struct.unpack_from('<H', record, 22)[0]


def records(abc):
    need(len(abc) >= 28, 'Truncated ABC header')
    count = struct.unpack_from('<I', abc, 24)[0]
    need(1 <= count <= 65536 and len(abc) == 28+count*24, 'ABC count/size')
    result = [abc[28+i*24:52+i*24] for i in range(count)]
    codes = [cp(r) for r in result[1:]]
    need(codes == sorted(set(codes)), 'Unsorted/duplicate ABC code')
    return result


def chunks(data, start, end):
    need(0 <= start <= end <= len(data), 'Unsafe chunk range')
    result = []
    while start < end:
        need(end-start >= 12, 'Truncated chunk header')
        typ, size, version = struct.unpack_from('<3I', data, start)
        stop = start+12+size
        need(stop <= end, 'Chunk payload exceeds container')
        result.append((typ, start, stop, version))
        start = stop
    need(start == end, 'Chunk endpoint')
    return result


def parse_native(data):
    top = chunks(data, 0, len(data))
    need(len(top) == 1 and top[0][0] == 21, 'Expected one native texture')
    child = chunks(data, 12, len(data))
    need([x[0] for x in child] == [1, 3] and child[0][1] == 12,
         'Native struct/extension layout')
    need(len(data) >= 128 and child[0][2] == len(data)-12,
         'Native payload/extension overlap')
    need(struct.unpack_from('<I', data, 24)[0] == 5, 'Not Xbox native')
    need(data[32:64].split(b'\0')[0] == b'fe_font_ornate', 'Texture identity')
    fmt, one, zero, width, height, depth, levels, kind, compression, length = struct.unpack_from('<IHHHHBBBBI', data, 96)
    need((fmt, one, zero, depth, levels, kind, compression) == (1280,1,0,32,1,4,15), 'Native format')
    need(width == WIDTH and height in (ORIGINAL_HEIGHT, BASE_HEIGHT, HEIGHT), 'Unsupported native dimensions')
    need(width % 4 == height % 4 == 0 and length == width*height,
         'Unsafe BC3 dimensions/payload size')
    need(len(data) == 128+length and child[1][2]-child[1][1] == 12,
         'Unsafe native length')
    return width, height, data[116:-12]


def find_source_native(txd):
    top = chunks(txd, 0, len(txd))
    need(len(top) == 1 and top[0][0] == 22, 'TXD dictionary header')
    child = chunks(txd, 12, len(txd))
    need(child[0][0] == 1 and child[0][2]-child[0][1] == 16,
         'TXD count struct')
    n = struct.unpack_from('<H', txd, 24)[0]
    need(n == sum(c[0] == 21 for c in child) and child[-1][0] == 3,
         'TXD texture count')
    native = [txd[a:z] for typ,a,z,_ in child
              if typ == 21 and txd[a+32:a+64].split(b'\0')[0] == b'fe_font_ornate']
    need(len(native) == 1, 'Missing/duplicate ORNATE texture')
    parse_native(native[0])
    return native[0], txd[12:28], txd[child[-1][1]:child[-1][2]], top[0][3]


def linear_support(record, height=HEIGHT):
    u0,v0,u1,v1 = struct.unpack_from('<4f', record)
    return (max(0,math.floor(min(u0,u1)*WIDTH-.5)),
            max(0,math.floor(min(v0,v1)*height-.5)),
            min(WIDTH,math.floor(max(u0,u1)*WIDTH-.5)+2),
            min(height,math.floor(max(v0,v1)*height-.5)+2))


def encode_bc3(image):
    need(image.width % 4 == image.height % 4 == 0, 'BC3 cell alignment')
    stream = io.BytesIO()
    image.save(stream, format='DDS', pixel_format='DXT5')
    data = stream.getvalue()
    need(data[:4] == b'DDS ' and data[84:88] == b'DXT5', 'Encoder format')
    need(len(data) == 128+image.width*image.height, 'Encoder payload size')
    return data[128:]


def slot_xy(slot):
    need(isinstance(slot,int) and 0 <= slot < CAPACITY, 'Cell capacity overflow')
    return (slot % COLS)*CELL_W, ORIGINAL_HEIGHT+(slot//COLS)*CELL_H


def raster(font, codepoint, cmap):
    need(codepoint in cmap and cmap[codepoint] != '.notdef', 'Missing CMAP U+%04X' % codepoint)
    canvas = Image.new('RGBA', (CELL_W*3, CELL_H*3), (255,255,255,0))
    ImageDraw.Draw(canvas).text((CELL_W+2,CELL_H+5), chr(codepoint), font=font, fill='white')
    full = canvas.getchannel('A').getbbox()
    need(full is not None, 'Empty raster U+%04X' % codepoint)
    box = [full[0]-CELL_W, full[1]-CELL_H, full[2]-CELL_W, full[3]-CELL_H]
    need(0 < box[0] < box[2] < CELL_W and 0 < box[1] < box[3] < SAMPLE_H,
         'Clipped raster U+%04X' % codepoint)
    return canvas.crop((CELL_W,CELL_H,2*CELL_W,2*CELL_H)), box


def planned_cell_writes(source, slot, payload, codepoint):
    x,y = slot_xy(slot)
    need(len(source) == WIDTH*HEIGHT and len(payload) == CELL_W*CELL_H,
         'Cell writer payload size')
    need(x % 4 == y % 4 == 0 and x+CELL_W <= WIDTH and y+CELL_H <= HEIGHT,
         'Unsafe cell bounds')
    result = []
    stride, span = (WIDTH//4)*16, (CELL_W//4)*16
    for row in range(CELL_H//4):
        offset = ((y//4)+row)*stride+(x//4)*16
        result.append({'offset':offset, 'length':span, 'codepoint':codepoint,
                       'expected_sha256':sha(source[offset:offset+span]),
                       'data':payload[row*span:(row+1)*span]})
    return result


def apply_writes(source, writes):
    ordered = sorted(writes, key=lambda w:w['offset'])
    end = 0
    for w in ordered:
        o,n = w['offset'],w['length']
        need(isinstance(o,int) and isinstance(n,int) and n > 0 and o >= end,
             'Overlapping or invalid payload writers')
        need(o >= WIDTH*ORIGINAL_HEIGHT and o+n <= len(source), 'Protected/out-of-range payload write')
        need(len(w['data']) == n and sha(source[o:o+n]) == w['expected_sha256'],
             'Expected source bytes mismatch')
        end = o+n
    out = bytearray(source)
    for w in ordered:
        out[w['offset']:w['offset']+w['length']] = w['data']
    return bytes(out)


def strict_lookup(rs, codepoint):
    lo,hi = 1,len(rs)-1
    while lo <= hi:
        mid = (lo+hi)//2
        c = cp(rs[mid])
        if c == codepoint:
            return rs[mid]
        if c < codepoint:
            lo = mid+1
        else:
            hi = mid-1
    raise ValueError('Missing required glyph U+%04X; fallback forbidden' % codepoint)


def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def validate_uv(record):
    values=struct.unpack_from('<4f',record)
    need(all(math.isfinite(v) and 0<=v<=1 for v in values),'Invalid UV')
    need(values[0]<values[2] and values[1]<values[3],'Inverted UV')
    return values


def scaled_record(record, old_height):
    validate_uv(record)
    out=bytearray(record)
    for offset in (4,12):
        v=struct.unpack_from('<f',record,offset)[0]
        struct.pack_into('<f',out,offset,v*old_height/HEIGHT)
        nv=struct.unpack_from('<f',out,offset)[0]
        need(v*old_height==nv*HEIGHT and f32(v*old_height)==f32(nv*HEIGHT),
             'Exact H*V preservation failure')
    return bytes(out)


def validate_preserved_records(original, baseline, final):
    need(len(original)==225 and [cp(r) for r in original[1:]]==list(range(32,256)),
         'Original character population')
    need(len(baseline)==368,'Inherited record count')
    need(final[0]==scaled_record(original[0],ORIGINAL_HEIGHT),'Fallback sampling')
    fmap={cp(r):r for r in final[1:]}
    for r in baseline[1:]:
        need(fmap.get(cp(r))==scaled_record(r,BASE_HEIGHT),'Inherited sampling/metrics/code mutation')
    for old,base in zip(original,baseline[:225]):
        direct=scaled_record(old,ORIGINAL_HEIGHT)
        need(direct==scaled_record(base,BASE_HEIGHT),'Immutable-source and inherited sampling mismatch')
        got=final[0] if old is original[0] else fmap.get(cp(old))
        need(got==direct,'Original source sampling/metrics/code mutation')


def new_record(slot, codepoint):
    x,y=slot_xy(slot)
    # Historical endpoint-denominator construction only. Never use this denominator
    # to claim preserved sampling or to crop decoded old glyphs.
    return struct.pack('<4f3hH',x/511,y/2047,(x+27)/511,(y+32)/2047,0,26,26,codepoint)


def demand_from_audit(audit):
    need((audit['unique_draft_count'],audit['known_consumer_draft_count'],
          audit['unresolved_consumer_draft_count'])==(372,359,13),'Audit population drift')
    need(audit['human_approval_count']==0 and audit['runtime_verified'] is False,'Audit claim drift')
    entries=[e for e in audit['entries'] if 'FONT_ORNATE' in e['required_font_families']]
    need(len(entries)==219,'ORNATE record demand drift')
    demand=set()
    for e in entries:
        rep=e['rendered_glyph_repertoire']
        chars=set(map(ord,rep['characters']))
        need(chars=={int(c[2:],16) for c in rep['codepoints']},'Entry demand mismatch')
        demand.update(chars)
    summary=audit['per_font_requirements']['FONT_ORNATE']
    need(demand==set(map(ord,summary['demand']['characters'])) and len(demand)==300,
         'Derived audit demand mismatch')
    need({e['wording_id'] for e in entries}==set(summary['wording_ids']),'Audit wording population')
    need(all(32<=c<=65535 and not 0xd800<=c<=0xdfff for c in demand),'Unsupported required code')
    return entries,demand


def sampling_check(atlas, record, allocation, ink_bbox):
    uv=validate_uv(record); x,y,w,h=allocation
    support=linear_support(record)
    need(support[0]<=x+ink_bbox[0] and support[1]<=y+ink_bbox[1] and
         support[2]>=x+ink_bbox[2] and support[3]>=y+ink_bbox[3], 'Sampling support clips ink')
    # The support may include a transparent gutter of the neighboring allocation.
    # Check all actual alpha outside this cell, rather than assuming blank neighbors.
    mask=atlas.crop(support).getchannel('A')
    d=ImageDraw.Draw(mask)
    d.rectangle((max(0,x-support[0]),max(0,y-support[1]),
                 min(mask.width-1,x+w-1-support[0]),min(mask.height-1,y+h-1-support[1])),fill=0)
    need(mask.getbbox() is None,'Sampling support includes neighboring ink')
    return {'texel_endpoints':[uv[0]*WIDTH,uv[1]*HEIGHT,uv[2]*WIDTH,uv[3]*HEIGHT],
            'linear_support_exclusive':list(support),'neighbor_ink_pixels':0}


def build_data(font_path=FONT_DEFAULT):
    audit=json.loads(checked(ROOT/AUDIT,AUDIT_SHA))
    entries,demand=demand_from_audit(audit)
    identities={AUDIT:AUDIT_SHA,TXD:TXD_SHA,ORIGINAL_ABC:ORIGINAL_ABC_SHA,
                BASE+'/verification.json':BASE_MANIFEST_SHA}
    identities.update(audit['source_hashes'])
    for p,h in identities.items(): checked(ROOT/p,h)
    base_manifest=json.loads(checked(ROOT/BASE/'verification.json',BASE_MANIFEST_SHA))
    prior={}
    for p,h in base_manifest['payload_hashes'].items():
        if p.startswith('ornate/'):
            path=BASE+'/'+p; prior[p.split('/',1)[1]]=checked(ROOT/path,h); identities[path]=h
    originalabc=checked(ROOT/ORIGINAL_ABC,ORIGINAL_ABC_SHA)
    old=records(originalabc);baseabc=prior['fe_font_ornate.abc'];baseline=records(baseabc)
    need(struct.unpack_from('<3I',originalabc,4)==(31,512,512) and
         struct.unpack_from('<3I',baseabc,4)==(31,512,1024),'ABC input geometry')
    basemap={cp(r):r for r in baseline[1:]}
    missing=sorted(demand-set(basemap))
    need(len(missing)==144 and all(0xac00<=c<=0xd7a3 for c in missing),'New repertoire drift')
    need(missing==[int(c[2:],16) for c in audit['per_font_requirements']['FONT_ORNATE']['missing_from_current']['codepoints']],
         'Audit missing set mismatch')
    source_txd=checked(ROOT/TXD,TXD_SHA)
    originalnative,count_chunk,dict_extension,version=find_source_native(source_txd)
    _,_,originalpixels=parse_native(originalnative)
    _,_,basepixels=parse_native(prior['fe_font_ornate.native_texture.bin'])
    need(basepixels==prior['atlas.bc3'] and basepixels[:WIDTH*ORIGINAL_HEIGHT]==originalpixels,
         'Original BC3 source mismatch')
    basemaps=json.loads(prior['glyph_map.json'])
    need(len(basemaps)==INHERITED,'Inherited glyph-map count')
    for i,g in enumerate(basemaps):
        x,y=slot_xy(i)
        need(g['allocation']==[x,y,28,36] and g['sample']==[x,y,28,33], 'Inherited fixed placement')
        expected=struct.pack('<4f3hH',x/511,y/1023,(x+27)/511,(y+32)/1023,0,26,26,g['codepoint'])
        need(basemap[g['codepoint']]==expected,'Inherited UV/metrics profile')
    need(INHERITED+len(missing)<=CAPACITY,'Atlas capacity overflow')
    # BC3 block alpha endpoints and indices are zero; all new extension texels are transparent.
    template=basepixels+bytes(WIDTH*(HEIGHT-BASE_HEIGHT))
    oldimage=Image.frombytes('RGBA',(WIDTH,BASE_HEIGHT),basepixels,'bcn',3)
    templateimage=Image.frombytes('RGBA',(WIDTH,HEIGHT),template,'bcn',3)
    need(templateimage.crop((0,BASE_HEIGHT,WIDTH,HEIGHT)).getchannel('A').getbbox() is None,'Extension not empty')
    fontbytes=checked(font_path,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap()
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
        versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
        need('OFL' in license_text or 'Open Font License' in license_text,'Font license metadata')
    font=ImageFont.truetype(io.BytesIO(fontbytes),FONT_SIZE)
    writes=[];newglyphs=[];newrecords=[];rastertiles={}
    for index,c in enumerate(missing):
        slot=INHERITED+index;x,y=slot_xy(slot)
        need(templateimage.crop((x,y,x+CELL_W,y+CELL_H)).getchannel('A').getbbox() is None,'New target cell not empty')
        tile,box=raster(font,c,cmap);encoded=encode_bc3(tile)
        need(encoded==encode_bc3(tile),'Nonreproducible BC3 encoder')
        newrecords.append(new_record(slot,c));rastertiles[c]=tile
        newglyphs.append(dict(codepoint=c,character=chr(c),allocation=[x,y,CELL_W,CELL_H],
            sample=[x,y,CELL_W,SAMPLE_H],ink_bbox=box,slot=slot,
            provenance='new_audit010_demand',cmap_glyph=cmap[c]))
        writes.extend(planned_cell_writes(template,slot,encoded,c))
    pixels=apply_writes(template,writes)
    image=Image.frombytes('RGBA',(WIDTH,HEIGHT),pixels,'bcn',3)
    need(pixels[:WIDTH*ORIGINAL_HEIGHT]==originalpixels,'Original compressed bytes changed')
    scaledbase=[scaled_record(r,BASE_HEIGHT) for r in baseline]
    # Original records are always derived directly from the immutable source.
    scaledbase[:225]=[scaled_record(r,ORIGINAL_HEIGHT) for r in old]
    finalrecords=[scaledbase[0]]+sorted(scaledbase[1:]+newrecords,key=cp)
    validate_preserved_records(old,baseline,finalrecords)
    header=bytearray(baseabc[:28]);struct.pack_into('<I',header,12,HEIGHT)
    struct.pack_into('<H',header,22,max(cp(r) for r in finalrecords[1:]));struct.pack_into('<I',header,24,len(finalrecords))
    abc=bytes(header)+b''.join(finalrecords);need(records(abc)==finalrecords,'ABC readback')
    need(len(finalrecords)==512,'Final record count')
    fmap={cp(r):r for r in finalrecords[1:]}
    for i,r in enumerate(baseline):
        nr=finalrecords[0] if i==0 else fmap[cp(r)]
        oldsupport=linear_support(r,BASE_HEIGHT);newsupport=linear_support(nr,HEIGHT)
        need(oldsupport==newsupport,'Inherited linear support coordinates changed')
        need(image.crop(newsupport).tobytes()==oldimage.crop(oldsupport).tobytes(), 'Inherited linear support pixels changed')
    decoded=[]
    for g in newglyphs:
        x,y,w,h=g['allocation'];c=g['codepoint'];tile=image.crop((x,y,x+w,y+h));originaltile=rastertiles[c]
        alpha=tile.getchannel('A');box=alpha.getbbox()
        need(box is not None and list(box)==g['ink_bbox'],'Decoded empty/clipped glyph')
        aa=alpha.tobytes();oa=originaltile.getchannel('A').tobytes()
        equal=all(bool(a)==bool(b) for a,b in zip(aa,oa));need(equal,'BC3 binary ink mask changed')
        need(alpha.crop((0,SAMPLE_H,w,h)).getbbox() is None,'Decoded ink outside sample')
        errors=[abs(a-b) for a,b in zip(aa,oa)]
        decoded.append(dict(codepoint=c,raster_bbox=g['ink_bbox'],decoded_bbox=list(box),
            alpha_nonzero=sum(a>0 for a in aa),alpha_max_abs_error=max(errors),
            alpha_changed_pixels=sum(a!=b for a,b in zip(aa,oa)),binary_ink_mask_equal=equal,
            **sampling_check(image,fmap[c],g['allocation'],g['ink_bbox'])))
    for r in finalrecords: validate_uv(r)
    for c in demand:strict_lookup(finalrecords,c)
    exactmap={cp(r):r for r in finalrecords[1:]}
    for c in range(65536):
        if c in exactmap:need(strict_lookup(finalrecords,c)==exactmap[c],'Lookup mismatch')
        else:
            try:strict_lookup(finalrecords,c)
            except ValueError:pass
            else:raise ValueError('Undeclared lookup did not fail')
    # Immutable native header + declared edits only: native length, struct length,
    # height, payload length. Width and all format/extension fields remain exact.
    nh=bytearray(originalnative[:116])
    struct.pack_into('<I',nh,4,len(pixels)+116);struct.pack_into('<I',nh,16,len(pixels)+92)
    struct.pack_into('<H',nh,106,HEIGHT);struct.pack_into('<I',nh,112,len(pixels))
    native=bytes(nh)+pixels+originalnative[-12:];parse_native(native)
    cc=bytearray(count_chunk);struct.pack_into('<H',cc,12,1)
    body=bytes(cc)+native+dict_extension
    standalone=struct.pack('<3I',22,len(body),version)+body
    need(find_source_native(standalone)[0]==native,'Standalone dictionary readback')
    glyphmap=[dict(g,slot=i,provenance='inherited_font002_fixed_slot') for i,g in enumerate(basemaps)]+newglyphs
    sheet=Image.new('RGB',(800,64+math.ceil(len(newglyphs)/10)*72),(235,235,235));d=ImageDraw.Draw(sheet)
    d.text((10,10),'144 NEW GLYPHS / DECODED BC3 / STATIC ONLY',fill=(130,30,30))
    d.text((10,30),'No runtime, font design, layout or compatibility approval.',fill=(40,40,40))
    for i,g in enumerate(newglyphs):
        ax,ay,w,h=g['allocation'];x=i%10*80+10;y=64+i//10*72
        sheet.paste((0,0,0),(x,y),image.crop((ax,ay,ax+w,ay+h)).getchannel('A'))
        d.text((x,y+40),'U+%04X'%g['codepoint'],fill=(40,40,40))
    payloads={'fe_font_ornate.abc':abc,'fe_font_ornate.native_texture.bin':native,
        'fe_font_ornate.txd':standalone,'atlas.bc3':pixels,'atlas_decoded.png':png(image),
        'glyph_map.json':js(glyphmap),'raster_decode_checks.json':js(decoded),
        'new_144_glyphs_STATIC_NOT_RUNTIME.png':png(sheet),
        'bc3_expected_writes.json':js([{k:v for k,v in w.items() if k!='data'}|{'final_sha256':sha(w['data'])} for w in writes])}
    for p,h in identities.items():checked(ROOT/p,h)
    checked(font_path,FONT_SHA)
    deps={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes()) for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
    report=dict(schema_version=1,candidate_id='ornate_expanded_candidate_003',
        status='STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',runtime_verified=False,
        human_approval=False,design_approved=False,selected_for_game_build=False,distribution_eligible=False,
        audit_path=AUDIT,audit_sha256=AUDIT_SHA,source_hashes_before_and_after=identities,
        demand_scope=dict(primary_drafts=372,known_family_records=359,unknown_family_records=13,
            ornate_conditional_static_records=219,ornate_required_codepoints=300,whole_game_coverage=False),
        coverage=dict(missing_before=144,missing_after=0,fallback_for_required=False,
            lookup_checks=65536,original_records_including_fallback=225,inherited_added_glyphs=143,
            new_glyphs=144,mapped_codepoints=511,total_records=512,new_codepoints=missing),
        profile=dict(atlas=[512,2048],original_atlas=[512,512],inherited_atlas=[512,1024],
            metric_height=31,sample=[28,33],allocation_cell=[28,36],font_size=24,draw_origin=[2,5],
            bearing=0,quad_width=26,advance=26,capacity=756,used_cells=287,free_cells=469,
            last_allocation=glyphmap[-1]['allocation'],dense_glyph_bottom_exclusive=1088,
            actual_new_cells_below_1024=sum(g['allocation'][1]>=1024 for g in newglyphs),
            placement='Inherited cells0..142 fixed. Sorted missing audit010 codes append in143..286. ABC searchable records sorted.',
            new_uv_profile='Historical endpoint-denominator x/511,y/2047,(x+27)/511,(y+32)/2047; new GPU sampling remains unverified.'),
        preservation=dict(original_bc3_bytes=262144,original_bc3_sha256=sha(originalpixels),
            original_records_exact_H_times_V=225,inherited_records_exact_H_times_V=368,
            original_uv_components_checked=900,inherited_sampling_support_pixels_identical=368,
            invariant='Exact rational and binary32 W*U/H*V; original V/4 directly from512 source; inherited V/2 from1024; U,metrics,codes unchanged.',
            glyph_slot_order_preserved=True,original_and_inherited_blocks_never_reencoded=True,
            untouched_template_blocks_preserved=True),
        byte_costs=dict(bc3=1048576,native=1048704,abc=len(abc),standalone_txd=len(standalone),
            bc3_delta_vs002=524288,conditional_txd_staging_plus_texture_increment=1048576,
            total_peak_memory_verified=False),
        font=dict(path_hint=str(font_path),sha256=FONT_SHA,versions=versions,license='SIL OFL1.1',
            license_url='https://github.com/quiple/galmuri/blob/main/ofl.md',license_metadata=license_text),
        dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__),
        dependency_hashes=deps,builder_sha256=sha(Path(__file__).read_bytes()),
        write_plan=dict(template='Pinned candidate002 BC3 plus transparent zero-block extension; immutable source prefix rechecked.',
            new_cell_writers=144,nonoverlapping_block_row_writes=len(writes),
            native_changes='Only height, payload size, native and struct chunk lengths versus immutable source header.',
            abc_changes='Height,max-code,count and exact V scaling; new sorted records. All metrics/U/codes retained.',
            standalone_txd='ONE TEXTURE ONLY. MUST NOT replace full global_en.txd. Not integrated.'),
        bc3_loss=dict(lossy=True,new_masks_equal=144,alpha_max_abs_error=max(d['alpha_max_abs_error'] for d in decoded),
            alpha_changed_pixels=sum(d['alpha_changed_pixels'] for d in decoded)),
        limits=['No UI/emulator/process-state/window/focus/input operations.',
            'No source, canonical prose, prior artifact, INF, JAM or ISO writes; new candidate directory only.',
            'Standalone TXD contains only ORNATE and MUST NOT replace full global_en.txd.',
            'No2048 source texture precedent in audited1737 source textures. Native dimension support, GPU acceptance, peak residency and layout UNVERIFIED.',
            '287 dense cells reach row1087 allocation only. They do not exercise the lower half comprehensively or atlas bottom.',
            'No artificial boundary probe is present. Future probe is a separately versioned candidate after runtime permission.',
            'Static support bounds and exact old sampling do not establish runtime filtering, clipping, spacing, readability or an approved font style.',
            '13 unknown family records, dynamic insertions, future text and full-game repertoire are not covered.',
            'All wording remains unapproved; no source prose generated or changed. Source-derived assets remain local.'],
        payload_hashes={n:sha(v) for n,v in payloads.items()},payload_sizes={n:len(v) for n,v in payloads.items()},
        expected_outputs=sorted([*payloads,'manifest.json']))
    payloads['manifest.json']=js(report)
    return payloads,report


def write_outputs(out,payloads):
    out=out.resolve()
    need(out.is_relative_to(HERE) and out!=HERE,'Output must remain inside new candidate folder')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in payloads),'Unsafe output name')
    if out.exists():raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for name,data in payloads.items():
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(data)
        need(target.read_bytes()==data,'Final raw readback mismatch: '+name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--font',type=Path,default=FONT_DEFAULT)
    p.add_argument('--output-dir',type=Path,default=HERE/'assets')
    p.add_argument('--check-existing',action='store_true')
    args=p.parse_args()
    if not args.check_existing and args.output_dir.exists():raise FileExistsError('Refuse existing output')
    payloads,report=build_data(args.font)
    if args.check_existing:
        need({p.relative_to(args.output_dir).as_posix() for p in args.output_dir.rglob('*') if p.is_file()}==set(payloads),'Unexpected/missing output')
        for n,data in payloads.items():need((args.output_dir/n).read_bytes()==data,'Reproducibility mismatch: '+n)
        print('PASS: all',len(payloads),'outputs reproduce byte-for-byte; input hashes unchanged.')
    else:
        write_outputs(args.output_dir,payloads)
        print(json.dumps(report['coverage']))


if __name__=='__main__':main()
