"""File-only SIMPLE biography font development candidate. Never integrates a game.

The frozen font002 placement is a compatibility input. New demand is derived from
nine pinned prose files, sorted by Unicode and allocated after its 261 fixed cells.
Only previously unused BC3 cells are written. No original/inherited glyph is
recompressed or relocated. Run with python -B; outputs are exclusive-create.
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
PLAN = 'work/analysis/biography_font_layout_plan_005.json'
PLAN_SHA = 'e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592'
BASE = 'work/font_expanded_candidates_002'
BASE_MANIFEST_SHA = 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79'
TXD = 'extracted/jam/global_en/global_en.txd'
TXD_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
ORIGINAL_ABC = 'extracted/jam/global_en/fe_font_simple.abc'
ORIGINAL_ABC_SHA = '118cef59396720c070ea424a4202f019929a234e6b9d6e0c70aaab921a0f7520'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
FONT_DEFAULT = ROOT.parents[1] / 'Font/Galmuri11.ttf'
CURRENT_DRAFTS = {'shao':2, 'candi':2, 'luc':1, 'cap':2, 'lam':1,
                  'nin':1, 'cho':1, 'chi':2, 'xui':1}
WIDTH, HEIGHT, ORIGINAL_HEIGHT = 512, 1024, 256
CELL_W, CELL_H, SAMPLE_H = 20, 28, 25
FONT_SIZE, METRIC_H = 16, 23
COLS, CAPACITY = 25, 675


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
    need(data[32:64].split(b'\0')[0] == b'fe_font_simple', 'Texture identity')
    fmt, one, zero, width, height, depth, levels, kind, compression, length = struct.unpack_from('<IHHHHBBBBI', data, 96)
    need((fmt, one, zero, depth, levels, kind, compression) == (1280,1,0,32,1,4,15), 'Native format')
    need(width == WIDTH and height in (ORIGINAL_HEIGHT, HEIGHT), 'Unsupported native dimensions')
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
              if typ == 21 and txd[a+32:a+64].split(b'\0')[0] == b'fe_font_simple']
    need(len(native) == 1, 'Missing/duplicate SIMPLE texture')
    parse_native(native[0])
    return native[0], txd[12:28], txd[child[-1][1]:child[-1][2]], top[0][3]


def crop_rect(record, height=HEIGHT):
    u0,v0,u1,v1 = struct.unpack_from('<4f', record)
    need(all(math.isfinite(n) and 0 <= n <= 1 for n in (u0,v0,u1,v1)), 'Invalid UV')
    rect = (round(u0*(WIDTH-1)), round(v0*(height-1)),
            round(u1*(WIDTH-1))+1, round(v1*(height-1))+1)
    need(0 <= rect[0] < rect[2] <= WIDTH and 0 <= rect[1] < rect[3] <= height,
         'UV diagnostic crop out of bounds')
    return rect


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


def validate_preserved_records(original, baseline, final):
    need(len(original) == 225 and [cp(r) for r in original[1:]] == list(range(32,256)),
         'Original character codes missing or reassigned')
    need(len(baseline) == 486, 'Inherited record count')
    finalmap = {cp(r):r for r in final[1:]}
    need(final[0] == baseline[0], 'Fallback record changed')
    for r in baseline[1:]:
        need(finalmap.get(cp(r)) == r, 'Inherited record missing/reassigned U+%04X' % cp(r))
    for old,new in zip(original,baseline[:225]):
        expect = bytearray(old)
        for off in (4,12):
            ov = struct.unpack_from('<f',old,off)[0]
            nv = struct.unpack_from('<f',new,off)[0]
            struct.pack_into('<f',expect,off,ov*ORIGINAL_HEIGHT/HEIGHT)
            need(ORIGINAL_HEIGHT*ov == HEIGHT*nv and
                 struct.pack('<f',ORIGINAL_HEIGHT*ov) == struct.pack('<f',HEIGHT*nv),
                 'Exact original H*V sampling changed')
        need(bytes(expect) == new, 'Original UV/metric/code preservation failure')


def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def decoded_sample_tile(atlas, record, scale):
    """Diagnostic H*UV bilinear model, not a game/GPU emulation oracle."""
    u0,v0,u1,v1 = struct.unpack_from('<4f',record)
    bearing,qwidth,advance = struct.unpack_from('<3h',record,16)
    width,height = max(1,round(qwidth*scale)),max(1,round(METRIC_H*scale))
    out = Image.new('L',(width,height)); dst=out.load(); src=atlas.getchannel('A').load()
    for y in range(height):
        sy=HEIGHT*(v0+(v1-v0)*(y+.5)/height)-.5
        iy=math.floor(sy); fy=sy-iy
        for x in range(width):
            sx=WIDTH*(u0+(u1-u0)*(x+.5)/width)-.5
            ix=math.floor(sx); fx=sx-ix
            v=0.0
            for dy,wy in ((0,1-fy),(1,fy)):
                for dx,wx in ((0,1-fx),(1,fx)):
                    v += src[max(0,min(WIDTH-1,ix+dx)),max(0,min(HEIGHT-1,iy+dy))]*wx*wy
            dst[x,y]=max(0,min(255,round(v)))
    return out


def make_previews(atlas, rs, plan, newglyphs):
    result = {}; stats=[]
    for bio in plan['biographies']:
        height = math.ceil(bio['proposal_summary']['total_nominal_vertical_extent'])+110
        im = Image.new('RGB',(620,height),(244,241,231)); draw=ImageDraw.Draw(im)
        draw.text((12,12),'STATIC DIAGNOSTIC / NOT RUNTIME / UNAPPROVED',fill=(150,30,25))
        draw.text((12,28),bio['name']+' / pinned plan005 proposed rows / decoded BC3',fill=(20,20,20))
        draw.text((12,44),'CPU bilinear model; neutral background; no scrolling/loader proof',fill=(60,60,60))
        left,top=80,82
        draw.line((left,top-8,left,height-12),fill=(180,180,180))
        draw.line((left+425,top-8,left+425,height-12),fill=(180,180,180))
        glyph_count=0
        for row in bio['proposed_rows']:
            scale=row['style']['scale']; pen=float(left)
            y=top+row['y_before']+(20*scale-METRIC_H*scale)/2
            draw.text((8,round(top+row['y_before'])),str(row['display_slot']),fill=(120,120,120))
            for char in row['text']:
                r=strict_lookup(rs,ord(char)); bearing,qwidth,advance=struct.unpack_from('<3h',r,16)
                pen=f32(pen+bearing*scale)
                mask=decoded_sample_tile(atlas,r,scale)
                shadow=mask.point(lambda a:round(a*170/255))
                im.paste((34,34,34),(round(pen+1.5),round(y+1.5)),shadow)
                im.paste((0,0,0),(round(pen),round(y)),mask)
                pen=f32(pen+advance*scale); glyph_count+=1
            if row['text']:
                need(abs(pen-left-row['metrics']['final_pen_from_left']) < 1e-5,
                     'Preview pen differs from pinned layout')
        result['previews/biography_'+bio['name']+'_STATIC_NOT_RUNTIME.png']=png(im)
        stats.append({'profile':bio['name'],'rows':len(bio['proposed_rows']),
                      'rendered_codepoints':glyph_count, 'missing':0})
    sheet=Image.new('RGB',(800,60+math.ceil(len(newglyphs)/10)*64),(236,236,236)); d=ImageDraw.Draw(sheet)
    d.text((12,12),'267 NEW GLYPHS / DECODED BC3 / STATIC ONLY / NOT RUNTIME',fill=(130,30,30))
    for i,g in enumerate(newglyphs):
        x=(i%10)*80+10;y=60+(i//10)*64
        ax,ay,w,h=g['allocation']
        tile=atlas.crop((ax,ay,ax+w,ay+h))
        sheet.paste((0,0,0),(x,y),tile.getchannel('A'))
        d.text((x,y+30),'U+%04X'%g['codepoint'],fill=(30,30,30))
    result['previews/new_267_glyphs_STATIC_NOT_RUNTIME.png']=png(sheet)
    return result,stats


def build_data(font_path=FONT_DEFAULT):
    plan=json.loads(checked(ROOT/PLAN,PLAN_SHA))
    need(plan['plan_id']=='biography_font_layout_plan_005' and plan['profile_count']==9,
         'Wrong plan scope')
    need(all(plan[k] is False for k in ('selected_for_build','human_approval','distribution_eligible','runtime_verified')),
         'Plan approval state drift')
    identities={PLAN:PLAN_SHA,TXD:TXD_SHA,ORIGINAL_ABC:ORIGINAL_ABC_SHA}
    identities.update(plan['inputs'])
    for p,h in identities.items(): checked(ROOT/p,h)
    baseline_manifest=json.loads(checked(ROOT/BASE/'verification.json',BASE_MANIFEST_SHA))
    prior={}
    for p,h in baseline_manifest['payload_hashes'].items():
        if p.startswith('simple/'):
            path=BASE+'/'+p;prior[p.split('/',1)[1]]=checked(ROOT/path,h);identities[path]=h
    originalabc=checked(ROOT/ORIGINAL_ABC,ORIGINAL_ABC_SHA)
    old=records(originalabc);baseabc=prior['fe_font_simple.abc'];baseline=records(baseabc)
    need(struct.unpack_from('<3I',originalabc,4)==(23,512,256) and
         struct.unpack_from('<3I',baseabc,4)==(23,512,1024),'ABC geometry drift')
    basemap={cp(r):r for r in baseline[1:]}
    source_txd=checked(ROOT/TXD,TXD_SHA)
    originalnative,count_chunk,dict_extension,version=find_source_native(source_txd)
    _,_,originalpixels=parse_native(originalnative)
    _,_,basepixels=parse_native(prior['fe_font_simple.native_texture.bin'])
    need(basepixels==prior['atlas.bc3'] and basepixels[:WIDTH*ORIGINAL_HEIGHT]==originalpixels,
         'Original BC3 source mismatch')
    basemaps=json.loads(prior['glyph_map.json'])
    need(len(basemaps)==261,'Inherited glyph map length')
    for i,g in enumerate(basemaps):
        x,y=slot_xy(i)
        need(g['allocation']==[x,y,20,28] and g['sample']==[x,y,20,25], 'Inherited fixed placement drift')
        need(crop_rect(basemap[g['codepoint']])==(x,y,x+20,y+25), 'Inherited UV placement mismatch')
    draft_identities={}; demanded=set(); prose_count=0
    need({b['name'] for b in plan['biographies']}==set(CURRENT_DRAFTS),'Nine profile roster')
    for bio in plan['biographies']:
        path=f"workspace/text/translation/bio_{bio['name']}_draft_{CURRENT_DRAFTS[bio['name']]:03}.json"
        need(path==bio['draft_path'], 'Current draft version drift')
        d=json.loads(checked(ROOT/path,identities[path]));draft_identities[path]=identities[path]
        need(all(d[k] is False for k in ('selected_for_build','human_approval','distribution_eligible','runtime_verified')),
             'Unapproved development input policy drift')
        need([(e['wording_id'],e['draft_prose']) for e in d['entries']]==
             [(e['wording_id'],e['draft_prose']) for e in bio['entries']], 'Plan/draft prose mismatch')
        for e in d['entries']:
            text=e['draft_prose'];demanded.update(map(ord,text));prose_count+=1
            rows=[r['text'] for r in bio['proposed_rows'] if r.get('wording_id')==e['wording_id']]
            need(''.join(rows)==text,'Nonreversible planned prose join')
            need(all(0x20<=ord(c)<=0xffff and not 0xd800<=ord(c)<=0xdfff for c in text),
                 'Unsupported prose control/codepoint')
    need(prose_count==119 and demanded==set(map(ord,plan['demand_union']['characters'])) and
         demanded=={int(c[2:],16) for c in plan['demand_union']['codepoints']} and len(demanded)==485,
         'Biography demand mismatch')
    missing=sorted(demanded-set(basemap))
    need(missing==[int(c[2:],16) for c in plan['missing_union']['codepoints']] and len(missing)==267,
         'Missing repertoire drift')
    need(all(0xac00<=c<=0xd7a3 for c in missing),'New glyph must be Hangul')
    need(len(basemaps)+len(missing)<=CAPACITY,'Atlas capacity overflow')
    fontbytes=checked(font_path,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap()
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
        versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
        need('OFL' in license_text or 'Open Font License' in license_text,'Font license metadata')
    font=ImageFont.truetype(io.BytesIO(fontbytes),FONT_SIZE)
    plan_metrics={int(g['codepoint'][2:],16):g for g in plan['glyph_metrics_and_raster_checks']}
    writes=[];newglyphs=[];newrecords=[];rastertiles={}
    for index,c in enumerate(missing):
        slot=len(basemaps)+index;x,y=slot_xy(slot)
        tile,box=raster(font,c,cmap); encoded=encode_bc3(tile)
        need(encoded==encode_bc3(tile),'Nondeterministic encoder')
        need(box==plan_metrics[c]['raster_ink_bbox'] and
             sha(tile.getchannel('A').tobytes())==plan_metrics[c]['alpha_tile_sha256'],
             'Pinned raster evidence mismatch')
        r=struct.pack('<4f3hH',x/511,y/1023,(x+19)/511,(y+24)/1023,0,18,18,c)
        newrecords.append(r);rastertiles[c]=tile
        newglyphs.append(dict(codepoint=c,character=chr(c),allocation=[x,y,20,28],
                              sample=[x,y,20,25],ink_bbox=box,slot=slot,
                              provenance='new_biography_demand',cmap_glyph=cmap[c]))
        writes.extend(planned_cell_writes(basepixels,slot,encoded,c))
    pixels=apply_writes(basepixels,writes)
    image=Image.frombytes('RGBA',(WIDTH,HEIGHT),pixels,'bcn',3)
    oldimage=Image.frombytes('RGBA',(WIDTH,HEIGHT),basepixels,'bcn',3)
    finalrecords=[baseline[0]]+sorted(baseline[1:]+newrecords,key=cp)
    validate_preserved_records(old,baseline,finalrecords)
    header=bytearray(baseabc[:28]);struct.pack_into('<H',header,22,max(cp(r) for r in finalrecords[1:]));struct.pack_into('<I',header,24,len(finalrecords))
    abc=bytes(header)+b''.join(finalrecords);need(records(abc)==finalrecords,'ABC readback')
    need(len(finalrecords)==753,'Final record count')
    for r in baseline:
        box=linear_support(r)
        need(image.crop(box).tobytes()==oldimage.crop(box).tobytes(),
             'Inherited complete linear sampling support changed U+%04X'%cp(r))
    decoded=[]
    for g in newglyphs:
        x,y,w,h=g['allocation'];c=g['codepoint'];tile=image.crop((x,y,x+w,y+h));originaltile=rastertiles[c]
        alpha=tile.getchannel('A');box=alpha.getbbox()
        need(box is not None and list(box)==g['ink_bbox'],'Decoded empty/clipped glyph U+%04X'%c)
        need(alpha.crop((0,SAMPLE_H,w,h)).getbbox() is None,'Ink outside sample height')
        aa=list(alpha.getdata());oa=list(originaltile.getchannel('A').getdata())
        errors=[abs(a-b) for a,b in zip(aa,oa)]
        decoded.append(dict(codepoint=c,raster_bbox=g['ink_bbox'],decoded_bbox=list(box),
                            alpha_nonzero=sum(a>0 for a in aa),alpha_max_abs_error=max(errors),
                            alpha_mean_abs_error=sum(errors)/len(errors),
                            alpha_changed_pixels=sum(a!=b for a,b in zip(aa,oa)),
                            binary_ink_mask_equal=all((a>0)==(b>0) for a,b in zip(aa,oa))))
    for r in finalrecords: crop_rect(r)
    for c in demanded: strict_lookup(finalrecords,c)
    for c,g in plan_metrics.items():
        expected=(g['metrics']['bearing'],g['metrics']['quad_width'],g['metrics']['advance'])
        need(struct.unpack_from('<3h',strict_lookup(finalrecords,c),16)==expected,
             'Actual ABC metrics differ from plan')
    native=prior['fe_font_simple.native_texture.bin'][:116]+pixels+prior['fe_font_simple.native_texture.bin'][-12:]
    parse_native(native)
    cc=bytearray(count_chunk);struct.pack_into('<H',cc,12,1)
    body=bytes(cc)+native+dict_extension
    standalone=struct.pack('<3I',22,len(body),version)+body
    parsed_native,_,_,_=find_source_native(standalone)
    need(parsed_native==native,'Standalone TXD raw readback')
    glyphmap=[dict(g,slot=i,provenance='inherited_font002_fixed_slot') for i,g in enumerate(basemaps)]+newglyphs
    payloads={'fe_font_simple.abc':abc,'fe_font_simple.native_texture.bin':native,
              'fe_font_simple.txd':standalone,'atlas.bc3':pixels,
              'atlas_decoded.png':png(image),'glyph_map.json':js(glyphmap),
              'raster_decode_checks.json':js(decoded)}
    previews,previewstats=make_previews(image,finalrecords,plan,newglyphs);payloads.update(previews)
    write_report=[{k:v for k,v in w.items() if k!='data'} | {'final_sha256':sha(w['data'])} for w in writes]
    payloads['bc3_expected_writes.json']=js(write_report)
    for p,h in identities.items():checked(ROOT/p,h)
    checked(font_path,FONT_SHA)
    deps={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes())
          for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
    report={
        'schema_version':1,'candidate_id':'biography_simple_candidate_001',
        'status':'STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',
        'runtime_verified':False,'human_approval':False,'design_approved':False,
        'selected_for_game_build':False,'distribution_eligible':False,
        'scope':'Nine exact pinned biography prose drafts plus inherited SIMPLE font002 glyph supply only',
        'primary244_coverage_claim':False,'primary318_coverage_claim':False,
        'primary_string_count_delta':0,'approval_count_delta':0,
        'plan_path':PLAN,'plan_sha256':PLAN_SHA,'draft_inputs':draft_identities,
        'source_hashes_before_and_after':identities,
        'font':{'path_hint':str(font_path),'sha256':FONT_SHA,'versions':versions,
                'license':'SIL OFL 1.1','license_url':'https://github.com/quiple/galmuri/blob/main/ofl.md',
                'license_metadata':license_text,'license_metadata_sha256':sha(license_text.encode('utf8'))},
        'dependencies':{'python':sys.version.split()[0],'pillow':PIL.__version__,
                        'freetype':features.version('freetype2'),'fonttools':fontTools.__version__},
        'dependency_hashes':deps,'builder_sha256':sha(Path(__file__).read_bytes()),
        'coverage':{'profiles':9,'prose_units':119,'biography_codepoints':len(demanded),
                    'biography_hangul':sum(0xac00<=c<=0xd7a3 for c in demanded),
                    'missing_before':len(missing),'missing_after':0,'fallback_for_required':False,
                    'new_codepoints':missing,'original_records_including_fallback':225,
                    'inherited_added_glyphs':261,'new_glyphs':267,'mapped_codepoints':752,'total_records':753},
        'profile':{'atlas':[512,1024],'original_rows':256,'metric_height':23,'sample':[20,25],
                   'allocation_cell':[20,28],'font_size':16,'draw_origin':[2,5],
                   'bearing':0,'quad_width':18,'advance':18,'capacity':675,'used_cells':528,'free_cells':147,
                   'placement':'Font002 cells 0..260 fixed; sorted newly missing biography codes append in cells 261..527; ABC searchable records remain Unicode-sorted.'},
        'preservation':{'original_bc3_bytes':len(originalpixels),'original_bc3_sha256':sha(originalpixels),
                        'inherited_records_identical':486,'linear_sampling_support_identical':486,
                        'original_sampling_invariant':'Exact real and binary32 oldH*oldV == newH*newV, both endpoints, all 225 original records; U and metrics/code unchanged.',
                        'old_new_height_ratio':[256,1024],'normalized_original_endpoints_checked':450,
                        'original_and_inherited_blocks_never_reencoded':True,
                        'non_target_blocks_preserved':True},
        'write_plan':{'source':'font002 SIMPLE atlas.bc3','block_aligned_cell_writers':267,
                      'nonoverlapping_block_row_writes':len(writes),'file':'bc3_expected_writes.json',
                      'abc_changes':'Max-code/count header fields, retain every existing record unchanged; insert new records in sorted search order.',
                      'native_changes':'Only registered BC3 cell blocks; native header/extension identical to font002.',
                      'txd_changes':'New standalone dictionary containing one SIMPLE native; preserves source versions/device metadata. Not merged into global_en.txd.'},
        'bc3_loss':{'lossy':True,'new_glyphs_checked':len(decoded),
                    'alpha_max_abs_error':max(d['alpha_max_abs_error'] for d in decoded),
                    'alpha_changed_pixels':sum(d['alpha_changed_pixels'] for d in decoded),
                    'binary_ink_mask_equal_count':sum(d['binary_ink_mask_equal'] for d in decoded),
                    'meaning':'BC3 is lossy. Nonempty/bounds checks do not assert pixel-exact source-raster or GPU appearance. Full metrics are in raster_decode_checks.json.'},
        'previews':previewstats,
        'limits':[
            'No INF, JAM, ISO, canonical translation, existing candidate or existing document was edited.',
            'No UI, emulator, input, focus, window or application-process operations were performed.',
            'Standalone TXD is a local engineering artifact, not a replacement global dictionary or integration instruction.',
            'All nine prose drafts remain unapproved development inputs; no build/release eligibility is granted.',
            'Scope is biographies plus inherited002 only; not all primary244 or primary318, dynamic text, or complete game coverage.',
            'Old exact sampling/pixel preservation does not validate the new historical endpoint-denominator UV profile on a GPU.',
            'Preview is a CPU bilinear diagnostic on a neutral background, with rounded screen positions, not runtime or exact target rasterization.',
            'Atlas height, texture loading, residency, filtering, clipping, baseline, scrolling, and final-row reachability need future authorized runtime evidence.',
            'BC3 compression is lossy. Preserved bounds/nonempty ink do not prove full visual equivalence or readability.',
            'Source-derived assets remain local and are not distribution-ready. No source media or full game image was created.'
        ],
        'payload_hashes':{n:sha(v) for n,v in payloads.items()},
        'payload_sizes':{n:len(v) for n,v in payloads.items()},
        'expected_outputs':sorted([*payloads,'manifest.json'])
    }
    payloads['manifest.json']=js(report)
    return payloads,report


def write_outputs(out, payloads):
    out=out.resolve()
    need(out.is_relative_to(HERE) and out!=HERE,'Output must remain inside new candidate folder')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in payloads), 'Unsafe output name')
    if out.exists(): raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for name,data in payloads.items():
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f: f.write(data)
        need(target.read_bytes()==data,'Final raw readback mismatch: '+name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--font',type=Path,default=FONT_DEFAULT)
    p.add_argument('--output-dir',type=Path,default=HERE/'assets')
    p.add_argument('--check-existing',action='store_true',help='Rebuild in memory and compare every output; no writes.')
    args=p.parse_args()
    if not args.check_existing and args.output_dir.exists():
        raise FileExistsError('Refuse existing output: '+str(args.output_dir))
    payloads,report=build_data(args.font)
    if args.check_existing:
        for n,data in payloads.items():
            need((args.output_dir/n).read_bytes()==data,'Reproducibility mismatch: '+n)
        print('PASS: all',len(payloads),'outputs reproduce byte-for-byte; sources unchanged.')
    else:
        write_outputs(args.output_dir,payloads)
        print(json.dumps(report['coverage']))


if __name__ == '__main__': main()
