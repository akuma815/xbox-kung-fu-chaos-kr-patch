"""Read-only independent verifier; never imports candidate builder.
A separate BC3 alpha decoder checks all1,048,576 texels against Pillow.
Outputs stdout only unless an exclusive --report path inside this directory is given.
"""
import argparse,hashlib,io,json,math,struct
from fractions import Fraction
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUDIT='work/analysis/ui_font_requirements_010.json'
AUDIT_SHA='75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900'
BASE=ROOT/'work/font_expanded_candidates_002/ornate'
SOURCE=ROOT/'extracted/jam/global_en'
FONT=ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'

def need(x,m):
    if not x:raise AssertionError(m)
def read(p):return p.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def code(r):return struct.unpack_from('<H',r,22)[0]
def rs(b):
    need(len(b)>=28,'ABC header')
    n=struct.unpack_from('<I',b,24)[0]
    need(len(b)==28+n*24,'ABC exact extent')
    return [b[28+i*24:52+i*24] for i in range(n)]
def chunks(b,a,z):
    result=[]
    while a<z:
        need(a+12<=z,'Truncated chunk header')
        t,n,v=struct.unpack_from('<3I',b,a);end=a+12+n
        need(end<=z,'Chunk exceeds parent')
        result.append((t,a,end,v));a=end
    need(a==z,'Exact chunk endpoint')
    return result

def alpha_decode(raw,width,height):
    need(width%4==height%4==0 and len(raw)==width*height,'Independent BC3 extent')
    out=bytearray(width*height)
    for by in range(height//4):
        for bx in range(width//4):
            p=(by*(width//4)+bx)*16;a,z=raw[p:p+2]
            table=[a,z]
            if a>z:table.extend(((7-i)*a+i*z)//7 for i in range(1,7))
            else:table.extend([((5-i)*a+i*z)//5 for i in range(1,5)]+[0,255])
            bits=int.from_bytes(raw[p+2:p+8],'little')
            for j in range(16):out[(by*4+j//4)*width+bx*4+j%4]=table[(bits>>(j*3))&7]
    return bytes(out)

def support(r,height):
    u,v,U,V=struct.unpack_from('<4f',r)
    need(all(math.isfinite(a) and 0<=a<=1 for a in (u,v,U,V)) and u<U and v<V,'UV range/order')
    return max(0,math.floor(u*512-.5)),max(0,math.floor(v*height-.5)),min(512,math.floor(U*512-.5)+2),min(height,math.floor(V*height-.5)+2)

def main(assets):
    raw_audit=read(ROOT/AUDIT);need(sha(raw_audit)==AUDIT_SHA,'Pinned final audit010')
    audit=json.loads(raw_audit);manifest=json.loads(read(assets/'manifest.json'))
    need(manifest['audit_sha256']==AUDIT_SHA,'Manifest demand binding')
    pins=manifest['source_hashes_before_and_after']
    for p,h in pins.items():need(sha(read(ROOT/p))==h,'Input changed: '+p)
    need(sha(read(FONT))==FONT_SHA,'Galmuri input')
    need(sha(read(HERE/'build_candidate.py'))==manifest['builder_sha256'],'Builder identity')
    for p,h in manifest['dependency_hashes'].items():need(sha(read(Path(p)))==h,'Build dependency changed')
    for name,digest in manifest['payload_hashes'].items():
        b=read(assets/name)
        need(sha(b)==digest and len(b)==manifest['payload_sizes'][name],'Output size/hash: '+name)
    need(set(manifest['expected_outputs'])=={p.relative_to(assets).as_posix() for p in assets.rglob('*') if p.is_file()},'Exact output inventory')
    abc=read(assets/'fe_font_ornate.abc');records=rs(abc)
    originalabc=read(SOURCE/'fe_font_ornate.abc');original=rs(originalabc)
    baseabc=read(BASE/'fe_font_ornate.abc');base=rs(baseabc)
    need((len(original),len(base),len(records))==(225,368,512),'ABC populations')
    need(struct.unpack_from('<3I',abc,4)==(31,512,2048),'Final geometry')
    expected_header=bytearray(baseabc[:28]);struct.pack_into('<I',expected_header,12,2048)
    struct.pack_into('<H',expected_header,22,max(map(code,records[1:])));struct.pack_into('<I',expected_header,24,512)
    need(abc[:28]==bytes(expected_header),'Only planned ABC header fields changed')
    codes=list(map(code,records[1:]));need(codes==sorted(set(codes)),'Sorted unique codes')
    bycode=dict(zip(codes,records[1:]));basebycode={code(r):r for r in base[1:]}
    entries=[e for e in audit['entries'] if 'FONT_ORNATE' in e['required_font_families']]
    demand={ord(c) for e in entries for c in e['rendered_glyph_repertoire']['characters']}
    need(len(entries)==219 and len(demand)==300,'Independent audit demand')
    needed=sorted(demand-set(basebycode));need(len(needed)==144,'Exact newly missing set')
    need(set(bycode)==set(basebycode)|set(needed) and demand<=set(bycode),'Exact coverage; no extra codes')
    old_endpoints=0
    for collection,height in ((original,512),(base,1024)):
        for i,r in enumerate(collection):
            nr=records[0] if i==0 else bycode[code(r)]
            need(r[:4]==nr[:4] and r[8:12]==nr[8:12] and r[16:]==nr[16:],'Preserved U,metrics,code')
            for offset in (4,12):
                v=struct.unpack_from('<f',r,offset)[0];nv=struct.unpack_from('<f',nr,offset)[0]
                need(Fraction(v)*height==Fraction(nv)*2048,'Exact rational H*V')
                need(struct.pack('<f',v*height)==struct.pack('<f',nv*2048),'Binary32 H*V')
                need(struct.pack('<f',v*height/2048)==nr[offset:offset+4],'Direct immutable/base V scaling')
                old_endpoints+=1
    for c in range(65536):
        lo,hi=1,len(records)-1;found=None
        while lo<=hi:
            mid=(lo+hi)//2;k=code(records[mid])
            if k==c:found=records[mid];break
            if k<c:lo=mid+1
            else:hi=mid-1
        need(found==bycode.get(c),'Exact uint16 lookup without fallback')
    atlas=read(assets/'atlas.bc3');baseatlas=read(BASE/'atlas.bc3')
    need(len(atlas)==1048576 and len(baseatlas)==524288,'BC3 geometry')
    source_txd=read(SOURCE/'global_en.txd');tree=chunks(source_txd,0,len(source_txd))
    need(len(tree)==1 and tree[0][0]==22,'Source TXD')
    child=chunks(source_txd,12,len(source_txd))
    matches=[source_txd[a:z] for t,a,z,v in child if t==21 and source_txd[a+32:a+64].split(b'\0')[0]==b'fe_font_ornate']
    need(len(matches)==1,'Source ORNATE identity');source_native=matches[0]
    need(atlas[:262144]==source_native[116:-12]==baseatlas[:262144],'Original source block prefix')
    template=baseatlas+bytes(524288);allowed=set();write_rows={}
    for i,c in enumerate(needed):
        slot=143+i;x=slot%18*28;y=512+slot//18*36
        for row in range(9):
            offset=((y//4+row)*128+x//4)*16
            write_rows[offset]=(112,c)
            allowed.update(range(offset,offset+112,16))
    changed={p for p in range(0,len(atlas),16) if atlas[p:p+16]!=template[p:p+16]}
    need(changed<=allowed,'Unexplained BC3 changed block')
    writes=json.loads(read(assets/'bc3_expected_writes.json'));need(len(writes)==1296,'Write-row count')
    seen=set()
    for w in writes:
        offset=w['offset'];length=w['length'];need(offset not in seen,'Duplicate writer');seen.add(offset)
        need(write_rows.get(offset)==(length,w['codepoint']),'Undeclared writer')
        need(sha(template[offset:offset+length])==w['expected_sha256'],'Expected-write baseline hash')
        need(sha(atlas[offset:offset+length])==w['final_sha256'],'Expected-write final hash')
    need(seen==set(write_rows),'Missing writer')
    image=Image.frombytes('RGBA',(512,2048),atlas,'bcn',3)
    baseimage=Image.frombytes('RGBA',(512,1024),baseatlas,'bcn',3)
    sourceimage=Image.frombytes('RGBA',(512,512),source_native[116:-12],'bcn',3)
    need(image.crop((0,0,512,512)).tobytes()==sourceimage.tobytes(),'Every original decoded RGBA pixel')
    need(alpha_decode(atlas,512,2048)==image.getchannel('A').tobytes(),'Independent BC3 alpha alltexels')
    for i,r in enumerate(base):
        new=records[0] if i==0 else bycode[code(r)];a=support(r,1024);b=support(new,2048)
        need(a==b and baseimage.crop(a).tobytes()==image.crop(b).tobytes(),'Inherited full filter support RGBA')
    glyphmap=json.loads(read(assets/'glyph_map.json'));oldmap=json.loads(read(BASE/'glyph_map.json'))
    need(len(glyphmap)==287,'Glyph-map population')
    need([g['codepoint'] for g in glyphmap]==[g['codepoint'] for g in oldmap]+needed,'Inherited slot order, appended missing sort')
    for slot,g in enumerate(glyphmap):
        x=slot%18*28;y=512+slot//18*36
        need(g['slot']==slot and g['allocation']==[x,y,28,36] and g['sample']==[x,y,28,33],'Fixed slot geometry')
        need(g['character']==chr(g['codepoint']),'Map codepoint/character')
        if slot<143:
            need({k:v for k,v in g.items() if k not in ('slot','provenance')}==oldmap[slot],'Inherited map unchanged')
            need(image.crop((x,y,x+28,y+36)).tobytes()==baseimage.crop((x,y,x+28,y+36)).tobytes(),'Inherited full cell pixels')
    fontbytes=read(FONT);font=ImageFont.truetype(io.BytesIO(fontbytes),24)
    with TTFont(io.BytesIO(fontbytes)) as tt:cmap=tt.getBestCmap()
    decoded_report=json.loads(read(assets/'raster_decode_checks.json'));need(len(decoded_report)==144,'Decoded report population')
    lossmax=lossn=0;details=[]
    for i,c in enumerate(needed):
        slot=143+i;x=slot%18*28;y=512+slot//18*36
        need(c in cmap and cmap[c]!='.notdef','Missing font cmap')
        canvas=Image.new('L',(84,108));ImageDraw.Draw(canvas).text((30,41),chr(c),font=font,fill=255)
        bbox=canvas.getbbox();need(bbox is not None,'Empty raster')
        box=(bbox[0]-28,bbox[1]-36,bbox[2]-28,bbox[3]-36)
        need(0<box[0]<box[2]<28 and 0<box[1]<box[3]<33,'Clipped raster')
        alpha=canvas.crop((28,36,56,72)).tobytes();actual=image.crop((x,y,x+28,y+36)).getchannel('A')
        aa=actual.tobytes();need(all(bool(a)==bool(b) for a,b in zip(alpha,aa)),'Decoded binary mask')
        need(actual.getbbox()==box and glyphmap[slot]['ink_bbox']==list(box),'Actual ink bounds')
        e=[abs(a-b) for a,b in zip(alpha,aa)];lossmax=max(lossmax,max(e));lossn+=sum(v!=0 for v in e)
        expected=struct.pack('<4f3hH',x/511,y/2047,(x+27)/511,(y+32)/2047,0,26,26,c)
        need(bycode[c]==expected,'New endpoint-denominator UV/metrics')
        q=support(expected,2048)
        need(q[0]<=x+box[0] and q[1]<=y+box[1] and q[2]>=x+box[2] and q[3]>=y+box[3],'All new ink sampled')
        alpha_full=image.getchannel('A')
        for yy in range(q[1],q[3]):
            for xx in range(q[0],q[2]):
                if not(x<=xx<x+28 and y<=yy<y+36):need(alpha_full.getpixel((xx,yy))==0,'Neighbor ink sampled')
        rep=decoded_report[i];need(rep['codepoint']==c and rep['binary_ink_mask_equal'] and rep['decoded_bbox']==list(box),'Decode report consistency')
        need(rep['alpha_max_abs_error']==max(e) and rep['alpha_changed_pixels']==sum(v!=0 for v in e),'Decoded error report')
        details.append(dict(codepoint=c,slot=slot,bbox=list(box),linear_support_exclusive=list(q)))
    need(manifest['bc3_loss']['alpha_max_abs_error']==lossmax and manifest['bc3_loss']['alpha_changed_pixels']==lossn,'Measured compression loss')
    native=read(assets/'fe_font_ornate.native_texture.bin');ct=chunks(native,0,len(native));need(len(ct)==1 and ct[0][0]==21,'Native top')
    nc=chunks(native,12,len(native));need([c[0] for c in nc]==[1,3] and nc[-1][2]-nc[-1][1]==12,'Native child extents')
    expected=bytearray(source_native[:116]);struct.pack_into('<I',expected,4,1048576+116);struct.pack_into('<I',expected,16,1048576+92)
    struct.pack_into('<H',expected,106,2048);struct.pack_into('<I',expected,112,1048576)
    need(native[:116]==bytes(expected) and native[-12:]==source_native[-12:] and native[116:-12]==atlas,'Only declared native fields/payload changed')
    need(struct.unpack_from('<IHHHHBBBBI',native,96)==(1280,1,0,512,2048,32,1,4,15,1048576),'Native exact dimension/format')
    standalone=read(assets/'fe_font_ornate.txd');top=chunks(standalone,0,len(standalone));need(len(top)==1 and top[0][0]==22,'Standalone TXD')
    sc=chunks(standalone,12,len(standalone));need([c[0] for c in sc]==[1,21,3],'One texture only')
    need(struct.unpack_from('<H',standalone,24)[0]==1 and standalone[sc[1][1]:sc[1][2]]==native,'Dictionary payload/readback')
    source_count=bytearray(source_txd[12:28]);struct.pack_into('<H',source_count,12,1)
    need(standalone[12:28]==bytes(source_count) and standalone[-12:]==source_txd[child[-1][1]:child[-1][2]],'Dictionary source metadata')
    need(Image.open(assets/'atlas_decoded.png').convert('RGBA').tobytes()==image.tobytes(),'Actual BC3 preview exact')
    for k in ('runtime_verified','human_approval','design_approved','selected_for_game_build','distribution_eligible'):need(manifest[k] is False,'Claim boundary')
    for p,h in pins.items():need(sha(read(ROOT/p))==h,'Input changed after verification: '+p)
    return dict(status='PASS_STATIC_ONLY',audit_sha256=AUDIT_SHA,input_hash_checks_before_and_after=len(pins),
        ornate_records=219,demand_codepoints=300,new_glyphs=144,missing=0,uint16_lookup_checks=65536,
        original_rgba_pixels_identical=262144,original_records_exact_H_times_V=225,
        inherited_records_exact_H_times_V=368,exact_vertical_endpoints_checked=old_endpoints,
        inherited_filter_support_RGBA_identical=368,inherited_cell_RGBA_identical=143,
        independent_BC3_alpha_texels_checked=1048576,new_binary_ink_masks_equal=144,
        alpha_max_abs_error=lossmax,alpha_changed_pixels=lossn,changed_blocks=len(changed),allowed_new_blocks=len(allowed),
        exact_native_header_edits=True,standalone_dictionary_one_texture_only=True,
        dense_allocation_bottom_exclusive=1088,deep_lower_half_and_bottom_runtime_verified=False,
        full_game_coverage=False,runtime_verified=False,visual_approval=False,
        artifact_hashes={n:sha(read(assets/n)) for n in manifest['expected_outputs']},glyph_checks=details)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,default=HERE/'assets');p.add_argument('--report',type=Path);args=p.parse_args()
    result=main(args.assets)
    if args.report:
        target=args.report.resolve();need(target.is_relative_to(HERE) and target!=HERE,'Report target outside candidate')
        with target.open('x',encoding='utf8') as f:f.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('glyph_checks','artifact_hashes')},indent=2))
