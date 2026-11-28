"""Reviewer-authored, file-only candidate004 verification. No builder imports.
The game lookup profile, binary format, BC3 decode, demand parser, preservation
and expected differences are checked independently. Pillow is the declared
external rasterizer/encoder only, and its decoded image is cross-checked here.
"""
import bisect, functools, hashlib, io, json, math, struct, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE
CAT = 'workspace/text/reports/draft_worklist_013.json'
AUDIT = 'work/analysis/ui_font_requirements_014.json'
CAT_SHA = '8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9'
AUDIT_SHA = 'eb70028065f54ef1f5fd80d886528c573e4bec6bf2104021ffe09585fe5ba445'
FONT = ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
PROFILES = {'simple': (20,28,25,16,23,256,692,917,20,409,744),
            'ornate': (28,36,33,24,31,512,287,512,41,252,341)}

def require(ok, message):
    if not ok: raise ValueError(message)
def sha(b): return hashlib.sha256(b).hexdigest()
def hashfile(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024), b''): h.update(b)
    return h.hexdigest()
def readj(p): return json.loads(p.read_bytes())
def emit(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False); f.write('\n')
def pin(p, expected):
    require(hashfile(p)==expected, 'Hash identity: '+str(p))
def record_cp(r): return int.from_bytes(r[22:24], 'little')

def parse_abc(b):
    require(len(b)>=28, 'Truncated ABC header')
    flags,metric,w,h,reserved,lo,hi,count = struct.unpack_from('<5I2HI',b)
    require(flags==0x80000004 and reserved==16 and 1<count<=65536, 'ABC fixed profile')
    require(w==512 and h>0 and len(b)==28+count*24, 'ABC extent')
    records = [b[i:i+24] for i in range(28,len(b),24)]
    codes = [record_cp(r) for r in records[1:]]
    require(codes==sorted(set(codes)) and (lo,hi)==(codes[0],codes[-1]), 'ABC ordered unique min/max')
    for r in records:
        uv=struct.unpack_from('<4f',r)
        require(all(math.isfinite(x) and 0<=x<=1 for x in uv), 'Finite ABC UV')
        require(uv[0]<uv[2] and uv[1]<uv[3], 'Nonempty ABC UV')
    return (metric,w,h),records,codes

def chunks(b,start=0,end=None):
    end=len(b) if end is None else end
    require(0<=start<=end<=len(b),'Chunk parent extent')
    out=[]
    while start<end:
        require(start+12<=end,'Truncated chunk header')
        kind,size,version=struct.unpack_from('<3I',b,start); stop=start+12+size
        require(stop<=end,'Chunk exceeds parent')
        out.append((kind,start,stop,version)); start=stop
    return out
def parse_native(b,name):
    root=chunks(b); require(len(root)==1 and root[0][0]==21,'Native chunk')
    child=chunks(b,12); require([x[0] for x in child]==[1,3], 'Native children')
    require(child[0][1]==12 and child[1][2]-child[1][1]==12,'Native extension')
    require(struct.unpack_from('<I',b,24)[0]==5,'Xbox platform5')
    require(b[32:64].split(b'\0')[0]==name.encode(), 'Native name')
    fmt,one,zero,w,h,depth,mips,kind,compression,size=struct.unpack_from('<IHHHHBBBBI',b,96)
    require((fmt,one,zero,depth,mips,kind,compression)==(1280,1,0,32,1,4,15), 'BC3 native profile')
    require(w>0 and h>0 and w%4==h%4==0 and size==w*h and len(b)==128+size and child[0][2]==116+size, 'Native BC3 size')
    return w,h,b[116:116+size]
def parse_txd(b):
    root=chunks(b); require(len(root)==1 and root[0][0]==22, 'TXD dictionary root')
    child=chunks(b,12)
    require(child[0][0]==1 and child[0][2]-child[0][1]==16 and child[-1][0]==3, 'TXD envelope')
    require(all(c[0]==21 for c in child[1:-1]), 'Unexpected TXD child')
    natives=[b[a:z] for _,a,z,_ in child[1:-1]]
    require(int.from_bytes(b[24:26],'little')==len(natives),'TXD count')
    return child,natives

@functools.lru_cache(maxsize=16384)
def decode_block(block):
    require(len(block)==16,'BC3 block extent')
    e0,e1=block[:2]
    if e0>e1: levels=[e0,e1]+[int(((7-k)*e0+k*e1)//7) for k in range(1,7)]
    else: levels=[e0,e1]+[int(((5-k)*e0+k*e1)//5) for k in range(1,5)]+[0,255]
    c0,c1,cbits=struct.unpack_from('<HHI',block,8)
    rgb=[]
    for c in (c0,c1):
        red,green,blue=c>>11,(c>>5)&63,c&31
        rgb.append((red*8+red//4,green*4+green//16,blue*8+blue//4))
    rgb.extend(tuple((2*a+b)//3 for a,b in zip(rgb[0],rgb[1])) for _ in [0])
    rgb.append(tuple((a+2*b)//3 for a,b in zip(rgb[0],rgb[1])))
    abits=int.from_bytes(block[2:8],'little'); out=[]
    for i in range(16): out.extend((*rgb[(cbits>>(2*i))%4],levels[(abits>>(3*i))%8]))
    return bytes(out)
def decode_bc3(b,w,h):
    require(w>0 and h>0 and w%4==h%4==0 and len(b)==w*h,'BC3 dimensions/payload')
    out=bytearray(w*h*4)
    for block_index in range(len(b)//16):
        data=decode_block(b[16*block_index:16*block_index+16]); y,x=divmod(block_index,w//4)
        for line in range(4):
            start=((4*y+line)*w+4*x)*4; out[start:start+16]=data[16*line:16*line+16]
    return Image.frombytes('RGBA',(w,h),bytes(out))

def sample_support(r,w=512,h=2048):
    positions=[Fraction(v)*d for v,d in zip(struct.unpack_from('<4f',r),(w,h,w,h))]
    left,top,right,bottom=[math.floor(v-Fraction(1,2)) for v in positions]
    return (max(0,left),max(0,top),min(w,right+2),min(h,bottom+2)),positions
def intersects(a,b): return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])
def cell_box(slot,cw,ch,oldh):
    cols=512//cw; rows=(2048-oldh)//ch
    require(type(slot) is int and 0<=slot<cols*rows,'Cell capacity')
    y,x=divmod(slot,cols); return x*cw,oldh+y*ch,(x+1)*cw,oldh+(y+1)*ch

def render_units(text):
    raw=text.encode('utf-16le'); units=list(struct.unpack('<%dH'%(len(raw)//2),raw))
    values=set(); controls=[]; i=0
    while i<len(units):
        c=units[i]
        if c==60:
            token=''.join(chr(x) for x in units[i:i+5])
            require(i==0 and token in ('<0.7>','<0.8>','<0.9>'), 'Unknown scale token')
            controls.append((i,token)); i+=5; continue
        if c==92:
            require(i+1<len(units) and chr(units[i+1]) in 'nhfarsjtgbx','Unknown backslash command')
            controls.append((i,chr(c)+chr(units[i+1]))); i+=2; continue
        require(c>=32 and c not in (62,123,125) and not 0xd800<=c<=0xdfff,'Unsupported rendered unit')
        values.add(c); i+=1
    return values,controls
def repertoire(obj):
    codes=[int(v[2:],16) for v in obj['codepoints']]
    require(codes==sorted(set(codes)) and ''.join(map(chr,codes))==obj['characters'] and len(codes)==obj['count'],'Repertoire encoding')
    return set(codes)

def derive_demand():
    pin(ROOT/CAT,CAT_SHA); pin(ROOT/AUDIT,AUDIT_SHA)
    catalog=readj(ROOT/CAT); audit=readj(ROOT/AUDIT)
    records=catalog['records']; require(len(records)==668 and len(audit['entries'])==668,'668 population')
    byid={r['id']:r for r in records}; require(len(byid)==668,'Unique668 IDs')
    primary={'simple':set(),'ornate':set()}; selected={'simple':[],'ornate':[]}; drafts={}; controls_count=0
    unresolved=[]
    for e in audit['entries']:
        c=byid[e['id']]; require(c['wording_id']==e['wording_id'] and c['draft_text']==e['draft_text'],'Current wording')
        require(sha(c['draft_text'].encode())==c['draft_text_utf8_sha256'],'Wording UTF8 identity')
        path=c['draft_path']; pin(ROOT/path,c['draft_sha256'])
        if path not in drafts: drafts[path]={r['id']:r for r in readj(ROOT/path)['entries']}
        require(drafts[path][c['id']]['draft_text']==c['draft_text'],'Actual draft wording')
        if not e['required_font_families']: unresolved.append(e['id']); continue
        units,controls=render_units(c['draft_text']); controls_count+=len(controls)
        require(units==repertoire(e['rendered_glyph_repertoire']),'Rendered demand '+c['id'])
        require([x[1] for x in controls]==[x if isinstance(x,str) else x['token'] for x in e['controls']],'Exact control sequence')
        for actual,declared in zip(controls,e['controls']):
            if isinstance(declared,str): continue
            expected=declared.get('offset_utf16_units',declared.get('offset'))
            if expected is not None: require(actual[0]==expected,'Control UTF16 offset')
        for family in ('simple','ornate'):
            if 'FONT_'+family.upper() in e['required_font_families']:
                primary[family]|=units; selected[family].append(e['wording_id'])
    require(unresolved==['global_en:IDS_BUTTON_PLAY'],'Only PLAY unresolved; no assigned font')
    bios=set(); biofiles={}; seen=[]
    for unit in audit['biography_units']:
        path=unit['draft_path']; pin(ROOT/path,unit['draft_sha256'])
        draft=readj(ROOT/path); matches=[e for e in draft['entries'] if e['wording_id']==unit['wording_id']]
        require(len(matches)==1 and matches[0]['draft_prose']==unit['draft_prose'],'Biography exact identity')
        require(set(map(ord,unit['draft_prose']))==repertoire(unit['rendered_glyph_repertoire']),'Biography repertoire')
        require(unit['required_font_families']==['FONT_SIMPLE'],'Biography font')
        bios.update(map(ord,unit['draft_prose'])); biofiles[path]=unit['draft_sha256']; seen.append(unit['wording_id'])
    require(len(biofiles)==9 and len(seen)==len(set(seen))==119 and len(bios)==485,'119 biography units')
    require(set(map(ord,'-0123456789'))<=primary['simple'],'Runtime decimal demand included')
    demand={'simple':primary['simple']|bios,'ornate':primary['ornate']}
    for f in primary:
        require(len(selected[f])==PROFILES[f][-2] and len(demand[f])==PROFILES[f][-1],'Exact family denominator')
        require(primary[f]==repertoire(audit['per_font_requirements']['FONT_'+f.upper()]['demand']),'Summary demand')
    require(demand['simple']==repertoire(audit['combined_SIMPLE']['deduplicated_union']),'SIMPLE union')
    emit('independent_demand.json',dict(catalog_sha256=CAT_SHA,audit_sha256=AUDIT_SHA,known_primary=667,unresolved=unresolved,biography_units=119,controls=controls_count,families={f:dict(records=len(selected[f]),codepoints=sorted(demand[f]),wording_ids=selected[f]) for f in primary}))
    return demand

def verify_family(f,demand):
    cw,ch,sh,fs,metric,oldh,prior_cells,prior_records,added,primary_n,demand_n=PROFILES[f]
    base=ROOT/f'work/{f}_expanded_candidate_003/assets'; new=ROOT/f'work/{f}_expanded_candidate_004/assets'
    blobs={p.name:p.read_bytes() for p in new.iterdir() if p.is_file()}; old={p.name:p.read_bytes() for p in base.iterdir() if p.is_file()}
    name='fe_font_'+f; abcname=name+'.abc'; natname=name+'.native_texture.bin'; txdname=name+'.txd'
    geo,rows,codes=parse_abc(blobs[abcname]); oldgeo,oldrows,oldcodes=parse_abc(old[abcname])
    require(geo==oldgeo==(metric,512,2048) and len(oldrows)==prior_records,'Metric/dimension profile')
    missing=sorted(demand-set(oldcodes)); require(len(missing)==added and set(codes)==set(oldcodes)|set(missing),'Exact only demanded additions')
    rowmap=dict(zip(codes,rows[1:])); require(rows[0]==oldrows[0] and all(rowmap[record_cp(r)]==r for r in oldrows[1:]),'Every inherited record unchanged')
    require(blobs[abcname][:22]==old[abcname][:22] and len(rows)==prior_records+added,'ABC header/record count')
    # Model the target sorted-table search including its sentinel/default outcome.
    for code in range(65536):
        low,high=1,len(rows)-1; actual=0
        while low<=high:
            mid=(low+high)//2; found=record_cp(rows[mid])
            if found==code: actual=mid; break
            if found<code: low=mid+1
            else: high=mid-1
        pos=bisect.bisect_left(codes,code); expected=pos+1 if pos<len(codes) and codes[pos]==code else 0
        require(actual==expected,'Entire uint16 lookup')
        if code in demand: require(actual!=0,'Required code reached fallback')
    w,h,payload=parse_native(blobs[natname],name); ow,oh,opayload=parse_native(old[natname],name)
    require((w,h,ow,oh)==(512,2048,512,2048) and payload==blobs['atlas.bc3'] and opayload==old['atlas.bc3'],'Native/raw payload')
    require(blobs[natname][:116]==old[natname][:116] and blobs[natname][-12:]==old[natname][-12:],'Native header+extension byte preservation')
    children,natives=parse_txd(blobs[txdname]); ochild,onatives=parse_txd(old[txdname]); a,z=children[1][1:3]
    require(natives==[blobs[natname]] and onatives==[old[natname]] and children==ochild,'Standalone one-texture topology')
    require(blobs[txdname][:a]==old[txdname][:a] and blobs[txdname][z:]==old[txdname][z:],'Entire TXD envelope unchanged')
    _,source_natives=parse_txd((ROOT/'extracted/jam/global_en/global_en.txd').read_bytes())
    source=[b for b in source_natives if b[32:64].split(b'\0')[0]==name.encode()]; require(len(source)==1,'Unique original native')
    sw,sh0,sourcepayload=parse_native(source[0],name)
    require((sw,sh0)==(512,oldh) and payload[:len(sourcepayload)]==sourcepayload,'Original source BC3 bytes exact')
    image=decode_bc3(payload,512,2048); before=decode_bc3(opayload,512,2048)
    require(image.tobytes()==Image.open(io.BytesIO(blobs['atlas_decoded.png'])).convert('RGBA').tobytes(),'Entire decoded PNG exact full RGBA')
    require(image.crop((0,0,512,oldh)).tobytes()==decode_bc3(sourcepayload,512,oldh).tobytes(),'Original source full RGBA exact')
    supports=[]; preserved=[]
    for index,r in enumerate(oldrows):
        support,positions=sample_support(r); supports.append(support)
        b=before.crop(support).tobytes(); require(b==image.crop(support).tobytes(),'Inherited actual linear support full RGBA')
        preserved.append(dict(prior_index=index,codepoint=record_cp(r),record_hex=r.hex(),linear_support=support,texel_positions=[str(v) for v in positions],rgba_sha256=sha(b)))
    oldmap=json.loads(old['glyph_map.json']); newmap=json.loads(blobs['glyph_map.json'])
    require(len(oldmap)==prior_cells and len(newmap)==prior_cells+added and newmap[:prior_cells]==oldmap,'All prior glyph-map objects exact')
    require(len({g['slot'] for g in newmap})==len(newmap),'Unique physical slots')
    inherited_slots={g['slot'] for g in oldmap}; capacity=(512//cw)*((2048-oldh)//ch)
    available=[]; exclusions=[]
    for slot in range(capacity):
        box=cell_box(slot,cw,ch,oldh)
        hit=[i for i,s in enumerate(supports) if intersects(box,s)]
        if slot in inherited_slots: continue
        if hit: exclusions.append(dict(slot=slot,intersects_inherited_indices=hit,box=box))
        else: available.append(slot)
    placements=available[:added]
    require(placements==[g['slot'] for g in newmap[prior_cells:]],'Deterministic first physically safe cells')
    require([e['slot'] for e in exclusions]==[prior_cells],'Exactly one guard cell, independently derived')
    allboxes=[]
    for g in newmap:
        x,y,X,Y=cell_box(g['slot'],cw,ch,oldh); require(g['allocation']==[x,y,cw,ch] and g['sample']==[x,y,cw,sh],'Actual slot geometry')
        require(not any(intersects((x,y,X,Y),other) for other in allboxes),'No allocation overlap'); allboxes.append((x,y,X,Y))
        require(g['character']==chr(g['codepoint']) and g['codepoint'] in rowmap,'Slot code identity')
        tile=image.crop((x,y,X,Y)); require(tile.getchannel('A').getbbox() is not None,'Every cell nonempty')
        require(list(tile.getchannel('A').getbbox())==g['ink_bbox'],'Every cell ink bbox')
    pin(FONT,FONT_SHA); font=ImageFont.truetype(str(FONT),fs)
    with TTFont(str(FONT)) as tt: cmap=tt.getBestCmap()
    owned=bytearray(len(payload)); rebuilt=bytearray(opayload); writes=[]; glyphs=[]; expected_new=[]
    for code,slot,g in zip(missing,placements,newmap[prior_cells:]):
        require(g['codepoint']==code and cmap.get(code) not in (None,'.notdef'),'Exact new glyph with source cmap')
        x,y,X,Y=cell_box(slot,cw,ch,oldh)
        require(before.crop((x,y,X,Y)).getchannel('A').getbbox() is None,'New cell has no old ink')
        large=Image.new('RGBA',(cw*5,ch*5),(255,255,255,0))
        ImageDraw.Draw(large).text((2*cw+2,2*ch+5),chr(code),font=font,fill=(255,255,255,255))
        ink=large.getchannel('A').getbbox(); require(ink is not None,'Source nonempty glyph')
        bbox=(ink[0]-2*cw,ink[1]-2*ch,ink[2]-2*cw,ink[3]-2*ch)
        require(0<bbox[0]<bbox[2]<cw and 0<bbox[1]<bbox[3]<sh,'Expanded-canvas unclipped glyph')
        tile=large.crop((2*cw,2*ch,3*cw,3*ch)); actual=image.crop((x,y,X,Y))
        srcalpha=tile.getchannel('A').tobytes(); dstalpha=actual.getchannel('A').tobytes()
        require(all(bool(a)==bool(b) for a,b in zip(srcalpha,dstalpha)),'Every raster ink pixel preserved')
        expected=struct.pack('<4f3hH',x/511,y/2047,(X-1)/511,(y+sh-1)/2047,0,cw-2,cw-2,code)
        require(rowmap[code]==expected,'Explicit historical stored endpoint profile')
        expected_new.append(expected)
        support,positions=sample_support(expected)
        require(support[0]<=x+bbox[0] and support[1]<=y+bbox[1] and support[2]>=x+bbox[2] and support[3]>=y+bbox[3],'Actual support covers complete ink')
        for sy in range(support[1],support[3]):
            for sx in range(support[0],support[2]):
                if not(x<=sx<X and y<=sy<Y): require(image.getpixel((sx,sy))[3]==0,'No neighboring ink in actual support')
        dds=io.BytesIO(); tile.save(dds,format='DDS',pixel_format='DXT5'); encoded=dds.getvalue()
        require(encoded[:4]==b'DDS ' and encoded[84:88]==b'DXT5' and len(encoded)==128+cw*ch,'Declared encoder output')
        compressed=encoded[128:]; rowbytes=cw//4*16
        for blockrow in range(ch//4):
            offset=((y//4+blockrow)*128+x//4)*16; end=offset+rowbytes; newbytes=compressed[blockrow*rowbytes:(blockrow+1)*rowbytes]
            require(not any(owned[offset:end]),'Independent write ownership overlap')
            owned[offset:end]=b'\1'*rowbytes; rebuilt[offset:end]=newbytes
            writes.append(dict(offset=offset,length=rowbytes,slot=slot,codepoint=code,expected_sha256=sha(opayload[offset:end]),final_sha256=sha(newbytes)))
        glyphs.append(dict(codepoint=code,slot=slot,ink_bbox=bbox,source_alpha_sha256=sha(srcalpha),decoded_alpha_sha256=sha(dstalpha),binary_ink_equal=True,alpha_max_error=max(abs(a-b) for a,b in zip(srcalpha,dstalpha)),alpha_changed=sum(a!=b for a,b in zip(srcalpha,dstalpha)),rgba_sha256=sha(actual.tobytes()),linear_support=support,actual_texel_endpoints=[str(v) for v in positions]))
    require(bytes(rebuilt)==payload,'Independent entire BC3 reproduction')
    require(all(a==b or owned[i] for i,(a,b) in enumerate(zip(opayload,payload))),'No unexplained BC3 byte changes')
    require(writes==json.loads(blobs['bc3_expected_writes.json']),'Published write plan exactly independently derived')
    expected_header=bytearray(old[abcname][:28]); struct.pack_into('<H',expected_header,22,max(codes)); struct.pack_into('<I',expected_header,24,len(rows))
    expected_abc=bytes(expected_header)+oldrows[0]+b''.join(sorted(oldrows[1:]+expected_new,key=record_cp))
    require(expected_abc==blobs[abcname],'Independent entire ABC reconstruction')
    require(old[natname][:116]+bytes(rebuilt)+old[natname][-12:]==blobs[natname],'Independent entire native reconstruction')
    require(old[txdname][:a]+blobs[natname]+old[txdname][z:]==blobs[txdname],'Independent entire TXD reconstruction')
    manifest=json.loads(blobs['manifest.json'])
    require(set(blobs)==set(manifest['expected_outputs']),'Exact published inventory')
    for n,h0 in manifest['payload_hashes'].items(): require(sha(blobs[n])==h0 and len(blobs[n])==manifest['payload_sizes'][n],'Published hash/size '+n)
    emit(f'{f}_old_RGBA_support.json',preserved); emit(f'{f}_new_glyphs.json',glyphs); emit(f'{f}_independent_writes.json',writes)
    emit(f'{f}_allocation_space.json',dict(total_geometric_cells=capacity,occupied_cells=len(newmap),guard_exclusions=exclusions,unoccupied_cells=capacity-len(newmap),unused_safe_cells=len(available)-added,new_slots=placements,first_remaining_safe_slot=available[added],last_geometric_cell=list(cell_box(capacity-1,cw,ch,oldh))))
    return dict(status='PASS_STATIC_ARTIFACT_ONLY',asset_directory=new.relative_to(ROOT).as_posix(),payloads={n:dict(bytes=len(b),sha256=sha(b)) for n,b in blobs.items()},prior_records=prior_records,total_records=len(rows),mapped_codes=len(codes),lookup_codes_tested=65536,required_codes=len(demand),new_codes=missing,all_demand_mapped_without_fallback=True,full_RGBA_decoded_pixels_per_atlas=512*2048,inherited_supports_identical=prior_records,geometric_cells=capacity,occupied_cells=len(newmap),guard_cells=[e['slot'] for e in exclusions],unused_safe_cells=len(available)-added,new_slots=placements,bc3_allowed_bytes=sum(owned),bc3_actual_changed_bytes=sum(a!=b for a,b in zip(opayload,payload)),alpha_max_error=max(g['alpha_max_error'] for g in glyphs),alpha_changed_pixels=sum(g['alpha_changed'] for g in glyphs),ABC_growth=24*added,native_BC3_growth_vs003=0,runtime='NOT_VERIFIED',GPU2048='NOT_VERIFIED',memory_residency='NOT_VERIFIED',full_dictionary_integration=False)

def snapshot(paths): return {str(p):dict(bytes=p.stat().st_size,sha256=hashfile(p)) for p in sorted(paths)}
def main():
    global OUT
    i=1
    while (HERE/f'run{i:03}').exists(): i+=1
    OUT=HERE/f'run{i:03}'; OUT.mkdir(exist_ok=False)
    frozen={'simple':('3fb4357fd9cc38489aeebcd3af150082de1f5f02429e92a83af90a0ab46540e6','7d19335147f1ed72a7058bd7da2856c5b8223c19280291ef9d41e84a4587c832'), 'ornate':('012cc795a9b7157a05a44118ce268c47bec90c6afc0459b4b5a4aa56fb9f1251','c800f265924fd8858c529e9bff4548caecb4d34c89d46ee4f228c44448ed1870')}
    protected=set()
    for f in PROFILES:
        directory=ROOT/f'work/{f}_expanded_candidate_004'; binding=readj(directory/'input_binding.json')
        pin(directory/'assets/manifest.json',frozen[f][0]); pin(directory/'code_freeze.json',frozen[f][1])
        for path,h in readj(directory/'code_freeze.json')['files'].items(): pin(directory/path,h)
        for path,h in binding['pins'].items():
            require(path not in ('README.md','docs/STATUS.md'),'No live administrative pins')
            pin(ROOT/path,h); protected.add(ROOT/path)
        for version in ('003','004'):
            protected.update(p for p in (ROOT/f'work/{f}_expanded_candidate_{version}').rglob('*') if p.is_file())
    protected.add(FONT)
    before=snapshot(protected); emit('protected_before.json',before)
    demand=derive_demand()
    results={f:verify_family(f,demand[f]) for f in PROFILES}
    after=snapshot(protected); require(before==after,'All protected inputs and candidate files unchanged')
    emit('protected_after.json',after)
    with TTFont(str(FONT)) as tt:
        metadata={str(i):sorted({n.toUnicode() for n in tt['name'].names if n.nameID==i and n.platformID in (0,3)}) for i in (0,5,13,14)}
    require(any('Open Font License' in s for s in metadata['13']),'Source license metadata')
    emit('artifact_verification.json',dict(status='PASS_STATIC_ARTIFACT_ONLY',reviewer_sha256=hashfile(Path(__file__)),catalog_sha256=CAT_SHA,audit_sha256=AUDIT_SHA,protected_files=len(protected),font=dict(sha256=hashfile(FONT),metadata=metadata),families=results,limits=['Standalone assets only. No full73-texture dictionary integration verified here.','Inherited records and glyph slots retain historical UV profiles. Actual sample proof uses W*U/H*V, never dimension-minus-one.','No UI, emulator, focus, keyboard, process-control, GPU or runtime operations.','2048 texture acceptance, live lookup, loading, residency, peak memory, layout, readability and human design approval NOT_VERIFIED.','668 primary records;667 known/conditional consumer joins; PLAY remains unknown.119 biography units are additional, outside primary denominator.']))
    print(json.dumps({f:{k:v for k,v in results[f].items() if k not in ('payloads','new_codes')} for f in results},indent=2))
if __name__=='__main__': main()
