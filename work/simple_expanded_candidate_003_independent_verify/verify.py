"""Separate-reviewer, file-only frozen SIMPLE003 verification.
No builder functions are used for parsing, demand, decoding, raster or stress checks.
All output paths belong to this newly created independent-review directory.
"""
import bisect, functools, hashlib, io, json, math, re, struct, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAND = ROOT / 'work/simple_expanded_candidate_003'
ASSETS = CAND / 'assets'
BASE = ROOT / 'work/simple_unified_candidate_002/assets'
REPORT = {'status':'RUNNING','findings':[], 'checks':{}, 'runtime_verified':False,
          'human_design_approval':False,'selected_for_game_build':False}

def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()
def js(p): return json.loads(p.read_bytes())
def check(ok, why):
    if not ok: raise AssertionError(why)
def write_new(name,obj):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
def pin(p,h):
    check(filehash(p)==h, 'Identity mismatch: '+str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p))

def protect_snapshot():
    paths=set()
    for folder in (ROOT/'original',ROOT/'build/poc_menu_003',ROOT/'workspace',BASE,ASSETS):
        paths.update(p for p in folder.rglob('*') if p.is_file())
    for n in js(CAND/'code_freeze.json')['files']: paths.add(CAND/n)
    paths.add(CAND/'code_freeze.json')
    for n in js(ASSETS/'manifest.json')['source_hashes_before_and_after']: paths.add(ROOT/n)
    return {str(p.relative_to(ROOT)).replace('\\','/'): {'sha256':filehash(p),'size':p.stat().st_size} for p in sorted(paths)}

def parse_abc(b,expected_h):
    check(len(b)>=28,'ABC truncated')
    magic,height,w,h,unknown,first,last,count=struct.unpack_from('<5I2HI',b)
    check((magic,height,w,h,unknown)==(0x80000004,23,512,expected_h,16),'ABC header')
    check(count>1 and len(b)==28+24*count,'ABC record extents')
    rows=[b[28+i*24:52+i*24] for i in range(count)]
    codes=[struct.unpack_from('<H',x,22)[0] for x in rows]
    check(codes[1:]==sorted(set(codes[1:])),'ABC explicit order/uniqueness')
    check((first,last)==(codes[1],codes[-1]),'ABC min/max')
    for row in rows:
        uv=struct.unpack_from('<4f',row)
        check(all(math.isfinite(v) and 0<=v<=1 for v in uv),'ABC invalid UV')
        check(uv[0]<=uv[2] and uv[1]<=uv[3],'ABC inverted sample')
    return rows,codes

def chunks(b,start,end):
    result=[]
    while start<end:
        check(start+12<=end,'RW truncated header')
        kind,n,version=struct.unpack_from('<III',b,start)
        stop=start+12+n
        check(stop<=end,'RW child overflow')
        result.append((kind,start,stop,version));start=stop
    check(start==end,'RW trailing fragment')
    return result

def native(b,expected_h):
    c=chunks(b,0,len(b));check(len(c)==1 and c[0][0]==21,'RW native root')
    inside=chunks(b,12,len(b));check([x[0] for x in inside]==[1,3],'RW native children')
    check(inside[0][1]==12 and inside[0][2]==len(b)-12 and inside[1][2]-inside[1][1]==12,'RW structure extents')
    check(struct.unpack_from('<I',b,24)[0]==5 and b[32:64].split(b'\0')[0]==b'fe_font_simple','Native platform/name')
    check(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,expected_h,32,1,4,15,512*expected_h),'Native texture format/size')
    check(len(b)==128+512*expected_h,'Native exact size')
    return b[116:-12]

def dictionary(b):
    top=chunks(b,0,len(b));check(len(top)==1 and top[0][0]==22,'TXD root')
    seq=chunks(b,12,len(b));check(seq[0][0]==1 and seq[0][2]-seq[0][1]==16 and seq[-1][0]==3,'TXD layout')
    count=struct.unpack_from('<H',b,24)[0]
    check(count==sum(k==21 for k,_,_,_ in seq),'TXD count')
    found=[b[s:e] for k,s,e,_ in seq if k==21 and b[s+32:s+64].split(b'\0')[0]==b'fe_font_simple']
    check(len(found)==1,'TXD SIMPLE identity')
    return count,found[0]

@functools.lru_cache(maxsize=32768)
def block_rgba(b):
    a0,a1=b[0:2]
    alpha=[a0,a1]
    if a0>a1: alpha.extend(((7-k)*a0+k*a1)//7 for k in range(1,7))
    else: alpha.extend(((5-k)*a0+k*a1)//5 for k in range(1,5));alpha.extend([0,255])
    c0,c1,cbits=struct.unpack_from('<HHI',b,8)
    def color(v):
        r,g,z=(v>>11)&31,(v>>5)&63,v&31
        return ((r<<3)|(r>>2),(g<<2)|(g>>4),(z<<3)|(z>>2))
    p,q=color(c0),color(c1)
    colors=[p,q,tuple((2*x+y)//3 for x,y in zip(p,q)),tuple((x+2*y)//3 for x,y in zip(p,q))]
    abits=int.from_bytes(b[2:8],'little')
    return bytes(t for j in range(16) for t in (*colors[(cbits>>(j*2))&3],alpha[(abits>>(j*3))&7]))

def decode(b,w,h):
    check(w>0 and h>0 and w%4==0 and h%4==0 and len(b)==w*h,'BC3 exact dimensions/length')
    out=bytearray(w*h*4)
    for y in range(0,h,4):
        for x in range(0,w,4):
            i=(y//4*(w//4)+x//4)*16;pixels=block_rgba(b[i:i+16])
            for row in range(4):
                o=((y+row)*w+x)*4;out[o:o+16]=pixels[row*16:row*16+16]
    return Image.frombytes('RGBA',(w,h),bytes(out))

def support(row,h):
    uv=struct.unpack_from('<4f',row)
    return (max(0,math.floor(uv[0]*512-.5)),max(0,math.floor(uv[1]*h-.5)),
            min(512,math.floor(uv[2]*512-.5)+2),min(h,math.floor(uv[3]*h-.5)+2))

def code(row):return struct.unpack_from('<H',row,22)[0]
def search(rows,c):
    # Independent transcription of the documented unsigned-u16 ABC lookup,
    # with record zero kept outside the searchable interval.
    left,right=1,len(rows)-1
    while left<=right:
        mid=(left+right)//2;k=code(rows[mid])
        if k==c:return mid
        if k<c:left=mid+1
        else:right=mid-1
    return 0

def lookup_check(rows,need):
    table={code(r):i for i,r in enumerate(rows[1:],1)}
    for c in range(65536):check(search(rows,c)==table.get(c,0),'Lookup mismatch U+%04X'%c)
    check(all(search(rows,c)>0 for c in need),'Required character fallback')
    boundary={str(c):search(rows,c) for c in [0,31,32,127,255,256,65535,code(rows[-1])-1,code(rows[-1]),code(rows[-1])+1]}
    return {'tested':65536,'explicit':len(table),'fallback':65536-len(table),'boundary_indices':boundary}

def raster(c,font):
    wide=Image.new('RGBA',(80,112),(255,255,255,0))
    ImageDraw.Draw(wide).text((22,33),chr(c),font=font,fill=(255,255,255,255))
    box=wide.getchannel('A').getbbox();check(box is not None,'Empty source raster')
    box=(box[0]-20,box[1]-28,box[2]-20,box[3]-28)
    check(0<box[0]<box[2]<20 and 0<box[1]<box[3]<25,'Raster clipping')
    return wide.crop((20,28,40,56)),box

def independently_derive_demand(audit,catalog,prior):
    check(len(catalog['records'])==573 and len({r['id'] for r in catalog['records']})==573,'Frozen catalog population')
    byword={r['wording_id']:r for r in catalog['records']}
    drafts={};selected=[];needed=set();controls_total=0
    for e in audit['entries']:
        if 'FONT_SIMPLE' not in e['required_font_families']:continue
        cat=byword[e['wording_id']];p=cat['draft_path']
        if p not in drafts:
            pin(ROOT/p,cat['draft_sha256']);drafts[p]={x['id']:x for x in js(ROOT/p)['entries']}
        authored=drafts[p][cat['id']]['draft_text']
        check(authored==e['draft_text']==cat['draft_text'],'Draft/audit/catalog text disagreement')
        check(sha(authored.encode())==cat['draft_text_utf8_sha256'],'Draft text binding')
        # Parse actual UTF-16 code units and tokenize backslash controls directly.
        units=list(struct.unpack('<%dH'%(len(authored.encode('utf-16le'))//2),authored.encode('utf-16le')))
        declared={t.get('offset_utf16_units',t.get('offset')):t['token'] for t in e['controls']}
        seen={};local=set();i=0
        while i<len(units):
            cp=units[i]
            if cp==92:
                check(i+1<len(units),'Truncated runtime control')
                token=chr(cp)+chr(units[i+1]);check(token in ('\\a','\\b','\\f','\\g','\\h','\\j','\\n','\\s','\\t','\\x'),'Unknown runtime control')
                seen[i]=token;i+=2
            else:
                check(32<=cp<=65535 and not 0xd800<=cp<=0xdfff,'Unsupported rendered unit')
                local.add(cp);i+=1
        check(seen==declared,'Independently parsed control spans differ')
        check(local=={int(x[2:],16) for x in e['rendered_glyph_repertoire']['codepoints']},'Entry repertoire differs')
        needed|=local;selected.append(e['wording_id']);controls_total+=len(seen)
    check(len(selected)==335 and set(selected)==set(audit['per_font_requirements']['FONT_SIMPLE']['wording_ids']),'SIMPLE selected population')
    bio=set();units=0
    for p,h in prior['draft_inputs'].items():
        pin(ROOT/p,h);d=js(ROOT/p)
        for e in d['entries']:
            text=e['draft_prose'];check('\\' not in text and all(32<=ord(c)<=65535 and not 0xd800<=ord(c)<=0xdfff for c in text),'Biography glyph/control boundary')
            bio.update(map(ord,text));units+=1
    union=needed|bio
    check((len(needed),len(bio),len(union),len(prior['draft_inputs']),units)==(628,485,723,9,119),'Derived demand quantities')
    check(union=={int(x[2:],16) for x in audit['combined_SIMPLE']['deduplicated_union']['codepoints']},'Combined recorded demand differs')
    return union,{'primary_records':335,'primary_codepoints':len(needed),'controls_parsed':controls_total,'biography_units':units,'biography_codepoints':len(bio),'union_codepoints':len(union),'hangul':sum(0xac00<=c<=0xd7a3 for c in union),'wording_ids':selected,'codepoints':sorted(union), 'scope_excludes':'pending95 drafts and 12 newly resolved short-UI routes; frozen audit013/catalog012 only'}

def check_preservation(before,after,oldrows,newrows,oldh):
    mapping={code(r):r for r in newrows[1:]};rects=[]
    for i,r in enumerate(oldrows):
        q=newrows[0] if i==0 else mapping[code(r)]
        check(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Inherited code/metrics/U mutation')
        for j in (4,12):
            x=struct.unpack_from('<f',r,j)[0];y=struct.unpack_from('<f',q,j)[0]
            check(Fraction(x)*oldh==Fraction(y)*2048,'Inherited exact H*V differs')
            check(struct.pack('<f',x*oldh)==struct.pack('<f',y*2048),'Inherited binary32 H*V differs')
        a,b=support(r,oldh),support(q,2048);check(a==b,'Inherited support rectangle differs')
        check(before.crop(a).tobytes()==after.crop(b).tobytes(),'Inherited full-RGBA support changed')
        rects.append({'index':i,'codepoint':code(r),'support':a,'rgba_sha256':sha(after.crop(b).tobytes())})
    return rects

def verify_cell(image,row,slot,expected_alpha=None):
    x,y=slot%25*20,256+slot//25*28
    alpha=image.crop((x,y,x+20,y+28)).getchannel('A');box=alpha.getbbox()
    check(box is not None,'Decoded cell empty')
    rect=support(row,2048)
    check(rect[0]<=x+box[0] and rect[1]<=y+box[1] and rect[2]>=x+box[2] and rect[3]>=y+box[3],'Actual WU/HV support clips ink')
    for yy in range(rect[1],rect[3]):
        for xx in range(rect[0],rect[2]):
            if not(x<=xx<x+20 and y<=yy<y+28):check(image.getpixel((xx,yy))[3]==0,'Adjacent cell sampled ink')
    if expected_alpha is not None:
        a,b=alpha.tobytes(),expected_alpha.tobytes()
        check(all(bool(u)==bool(v) for u,v in zip(a,b)),'BC3 changed binary ink mask')
        return {'slot':slot,'codepoint':code(row),'allocation':[x,y,20,28],'support':rect,'ink_bbox':box,'alpha_max_abs_error':max(abs(u-v) for u,v in zip(a,b)),'alpha_changed_pixels':sum(u!=v for u,v in zip(a,b))}
    return {'slot':slot,'support':rect,'ink_bbox':box}

def validate_decoder():
    abits=sum((j%8)<<(3*j) for j in range(16));cbits=sum((j%4)<<(2*j) for j in range(16))
    fixtures=[((255,0),0xf800,0x001f,[255,0,218,182,145,109,72,36],[(255,0,0),(0,0,255),(170,0,85),(85,0,170)]),((0,255),0x001f,0xf800,[0,255,51,102,153,204,0,255],[(0,0,255),(255,0,0),(85,0,170),(170,0,85)])]
    for aa,c0,c1,alpha,rgb in fixtures:
        b=bytes(aa)+abits.to_bytes(6,'little')+struct.pack('<HHI',c0,c1,cbits)
        check(decode(b,4,4).tobytes()==b''.join(bytes((*rgb[j%4],alpha[j%8])) for j in range(16)),'Decoder known vector')
    for b,w,h in [(bytes(15),4,4),(bytes(16),3,4),(b'',0,4)]:
        try:decode(b,w,h)
        except AssertionError:pass
        else:raise AssertionError('Decoder accepted malformed fixture')

def main():
    started=time.time()
    pin(ASSETS/'manifest.json','c84c3e4d90e46348b8ed6bcf606ff78da340a8139fccc7b85e75af855e0ba4f8')
    manifest=js(ASSETS/'manifest.json');prior=js(BASE/'manifest.json')
    pin(BASE/'manifest.json','5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd')
    pin(ROOT/'work/analysis/ui_font_requirements_013.json','e44f440cfa30487365a8a112009b6bab02482a09140242b23686778ad769b058')
    pin(ROOT/'workspace/text/reports/draft_worklist_012.json','b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab')
    before=protect_snapshot();write_new('protected_before.json',before)
    print('Protected snapshot:',len(before),'files',flush=True)
    source_profile=js(ROOT/'workspace/config/source_profile.json')
    origiso=ROOT/'original/ Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'.replace('/ ','/')
    check(before[str(origiso.relative_to(ROOT)).replace('\\','/')]['sha256']==source_profile['source']['sha256'],'Original ISO identity')
    iso_verify=js(ROOT/'build/poc_menu_003/verification.json')
    check(before['build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso']['sha256']==iso_verify['output_sha256'],'Current ISO003 identity')
    for p,h in manifest['source_hashes_before_and_after'].items():pin(ROOT/p,h)
    for p,h in js(CAND/'code_freeze.json')['files'].items():pin(CAND/p,h)
    for n,h in manifest['payload_hashes'].items():pin(ASSETS/n,h)
    check(set(p.name for p in ASSETS.iterdir())==set(manifest['expected_outputs']) and len(manifest['expected_outputs'])==12,'Asset inventory')
    demand,demand_report=independently_derive_demand(js(ROOT/manifest['audit_path']),js(ROOT/manifest['catalog_path']),prior)
    write_new('source_demand.json',demand_report);REPORT['checks']['demand']= {k:v for k,v in demand_report.items() if k not in ('wording_ids','codepoints')}
    oldabc=(BASE/'fe_font_simple.abc').read_bytes();newabc=(ASSETS/'fe_font_simple.abc').read_bytes();originalabc=(ROOT/'extracted/jam/global_en/fe_font_simple.abc').read_bytes()
    oldrows,oldcodes=parse_abc(oldabc,1024);rows,codes=parse_abc(newabc,2048);originalrows,originalcodes=parse_abc(originalabc,256)
    missing=sorted(demand-set(oldcodes[1:]));check(len(missing)==39 and missing==manifest['coverage']['new_codepoints'],'New39 set')
    check(set(codes[1:])==set(oldcodes[1:])|set(missing),'Unexpected addition/deletion')
    check((len(originalrows),len(oldrows),len(rows))==(225,878,917),'Record populations')
    mapping={code(r):r for r in rows[1:]};check([c for c in codes[1:] if c in set(oldcodes[1:])]==oldcodes[1:],'Inherited code order')
    for i in range(28):
        if i not in set(range(12,16))|set(range(22,28)):check(oldabc[i]==newabc[i],'Unplanned ABC header difference')
    REPORT['checks']['lookup']=lookup_check(rows,demand)
    native003=(ASSETS/'fe_font_simple.native_texture.bin').read_bytes();native002=(BASE/'fe_font_simple.native_texture.bin').read_bytes()
    pixels=native(native003,2048);oldpixels=native(native002,1024)
    check(pixels==(ASSETS/'atlas.bc3').read_bytes() and oldpixels==(BASE/'atlas.bc3').read_bytes(),'Native/BC3 disagreement')
    count,standalone=dictionary((ASSETS/'fe_font_simple.txd').read_bytes());check(count==1 and standalone==native003,'One-texture TXD')
    sourcecount,source_native=dictionary((ROOT/'extracted/jam/global_en/global_en.txd').read_bytes());check(sourcecount==73,'Source73 texture dictionary')
    originalpixels=native(source_native,256);check(pixels[:len(originalpixels)]==originalpixels,'Original compressed bytes changed')
    allowed_header=set(range(4,8))|set(range(16,20))|set(range(106,108))|set(range(112,116))
    check(all(native003[i]==native002[i] for i in range(116) if i not in allowed_header) and native003[-12:]==native002[-12:],'Unplanned native header/tail difference')
    validate_decoder()
    image=decode(pixels,512,2048);oldimage=decode(oldpixels,512,1024);origimage=decode(originalpixels,512,256)
    check(image.tobytes()==Image.open(ASSETS/'atlas_decoded.png').convert('RGBA').tobytes(),'Independent decoder/PNG disagreement')
    check(image.tobytes()==Image.frombytes('RGBA',(512,2048),pixels,'bcn',3).tobytes(),'Independent decoder/Pillow disagreement')
    inherited=check_preservation(oldimage,image,oldrows,rows,1024)
    original=check_preservation(origimage,image,originalrows,rows,256)
    write_new('inherited_full_rgba_preservation.json',inherited)
    REPORT['checks']['preservation']={'inherited_records':len(inherited),'original_records':len(original),'exact_WU_HV':True,'full_rgba_support_equal':True,'original_compressed_bytes':len(originalpixels)}
    fontpath=Path(manifest['font']['path_hint']);pin(fontpath,manifest['font']['sha256'])
    font=ImageFont.truetype(io.BytesIO(fontpath.read_bytes()),16)
    with TTFont(fontpath) as tt:cmap=tt.getBestCmap()
    glyphs=js(ASSETS/'glyph_map.json');check(len(glyphs)==692 and glyphs[:653]==js(BASE/'glyph_map.json'),'Inherited glyph-map records')
    plan=js(ASSETS/'bc3_expected_writes.json');template=oldpixels+bytes(524288);expected_offsets=set();newchecks=[];compressed_tiles=[]
    for n,c in enumerate(missing):
        slot=653+n;x,y=slot%25*20,256+slot//25*28
        check(c in cmap and cmap[c]!='.notdef','Source CMAP miss')
        tile,box=raster(c,font);check(tile.tobytes()==raster(c,font)[0].tobytes(),'Raster nondeterminism')
        expected_row=struct.pack('<4f3hH',x/511,y/2047,(x+19)/511,(y+24)/2047,0,18,18,c)
        check(mapping[c]==expected_row,'New record differs from fixed profile')
        check(glyphs[slot]['codepoint']==c and glyphs[slot]['allocation']==[x,y,20,28] and glyphs[slot]['ink_bbox']==list(box),'Glyph metadata mismatch')
        newchecks.append(verify_cell(image,mapping[c],slot,tile.getchannel('A')))
        encoded=bytearray()
        for ry in range(7):
            offset=((y//4+ry)*128+x//4)*16;expected_offsets.add(offset)
            entry=plan[n*7+ry]
            check(entry['offset']==offset and entry['length']==80 and entry['codepoint']==c,'Declared write coordinates')
            check(entry['expected_sha256']==sha(template[offset:offset+80]) and entry['final_sha256']==sha(pixels[offset:offset+80]),'Write source/final binding')
            encoded.extend(pixels[offset:offset+80])
        compressed_tiles.append(bytes(encoded))
    check(len(plan)==273 and len(expected_offsets)==273,'Write plan overlap/population')
    allowed=set(i for offset in expected_offsets for i in range(offset,offset+80))
    changed=[i for i,(a,b) in enumerate(zip(template,pixels)) if a!=b]
    check(all(i in allowed for i in changed),'Unexpected compressed-byte write')
    actual_blocks={i//16 for i in changed};planned_blocks={i//16 for i in allowed}
    REPORT['checks']['writes']={'planned_disjoint_rows':273,'planned_bytes':len(allowed),'changed_bytes':len(changed),'planned_blocks':len(planned_blocks),'changed_blocks':len(actual_blocks),'all_outside_plan_bytes_unchanged':True}
    REPORT['checks']['new_glyphs']={'count':39,'nonempty_unclipped_masks':39,'max_alpha_error':max(e['alpha_max_abs_error'] for e in newchecks),'changed_alpha_pixels':sum(e['alpha_changed_pixels'] for e in newchecks),'actual_highest_allocation_exclusive_y':max(e['allocation'][1]+28 for e in newchecks)}
    write_new('new_glyphs.json',newchecks)
    print('Independent actual assets: demand, lookup, full RGBA, inheritance and39 glyph checks passed.',flush=True)
    # Independent saturation fixture. Actual compressed cells are tiled across
    # all947 remaining grid slots. They are test data, never corpus coverage.
    stressed=bytearray(template);stressrows=[];intervals=[]
    for i,slot in enumerate(range(653,1600)):
        x,y=slot%25*20,256+slot//25*28;tile=compressed_tiles[i%39]
        stressrows.append(struct.pack('<4f3hH',x/511,y/2047,(x+19)/511,(y+24)/2047,0,18,18,0xe000+i))
        for ry in range(7):
            o=((y//4+ry)*128+x//4)*16;check(o>=131072 and o+80<=1048576,'Stress writer out of bounds')
            intervals.append((o,o+80));stressed[o:o+80]=tile[ry*80:ry*80+80]
    intervals.sort();check(all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:])),'Stress writer overlap')
    stressimage=decode(bytes(stressed),512,2048)
    check(stressimage.tobytes()==Image.frombytes('RGBA',(512,2048),bytes(stressed),'bcn',3).tobytes(),'Stress full RGBA decode')
    stressfinal=[rows[0]]+sorted([mapping[c] for c in oldcodes[1:]]+stressrows,key=code)
    check_preservation(oldimage,stressimage,oldrows,stressfinal,1024)
    boundaries=[]
    for i,slot in enumerate(range(653,1600)):
        c=verify_cell(stressimage,stressrows[i],slot)
        if slot in [653,674,675,699,700,1125,1575,1599]:boundaries.append(c)
    stresslook=lookup_check(stressfinal,set(range(0xe000,0xe000+947)))
    marked=bytearray(stressed);marked[-16:]=bytes([255,255])+bytes(6)+struct.pack('<HHI',65535,65535,0)
    markedimage=decode(bytes(marked),512,2048)
    check(markedimage.tobytes()==Image.frombytes('RGBA',(512,2048),bytes(marked),'bcn',3).tobytes(),'Marker independent full RGBA decode')
    check(all(markedimage.getpixel((x,y))==(255,255,255,255) for x in range(508,512) for y in range(2044,2048)),'Last texel marker')
    REPORT['checks']['stress']={'status':'PASS_SYNTHETIC_ONLY','cells':947,'rows':len(intervals),'records':len(stressfinal),'lookup':stresslook,'boundaries':boundaries,'last_texel':[511,2047],'last_texel_RGBA':list(markedimage.getpixel((511,2047))),'fixture_assets_saved':False}
    REPORT['checks']['container_sizes']={'abc':len(newabc),'bc3':len(pixels),'native':len(native003),'standalone_txd':(ASSETS/'fe_font_simple.txd').stat().st_size,'source_dictionary_textures':73,'candidate_dictionary_textures':1}
    after=protect_snapshot();write_new('protected_after.json',after);check(before==after,'Protected assets changed during independent verification')
    REPORT['checks']['protected_files']={'count':len(before),'before_after_equal':True,'original_iso_sha256':source_profile['source']['sha256'],'current_ISO003_sha256':iso_verify['output_sha256']}
    REPORT['status']='PASS_STATIC_ONLY';REPORT['elapsed_seconds']=round(time.time()-started,2)
    REPORT['limits']=['Frozen audit013/catalog012 only:335 SIMPLE primary records and119 biography units. Pending95 drafts and later-resolved12 short UI routes are excluded.','Candidate is one-texture TXD, never a replacement for source73-texture dictionary.','2048-high texture loading, GPU acceptance, usable contiguous memory, dictionary co-residency, runtime sampling, gameplay layout and readability remain unverified.','BC3 alpha is lossy; exact binary ink support and nonempty bounds hold, not exact alpha equivalence.','947-cell saturation and final-texel marker are synthetic fixtures, not current corpus fill.','No human design approval, game integration, distribution eligibility or runtime success is implied.','Builder reproduction and30 contract tests are recorded separately; they do not substitute for these independent checks.']
    write_new('verification_report.json',REPORT)
    print(json.dumps({k:v for k,v in REPORT.items() if k!='checks'},ensure_ascii=False),flush=True)

if __name__=='__main__':
    try:main()
    except Exception as exc:
        REPORT['status']='FAIL';REPORT['findings'].append(str(exc));write_new('verification_failure.json',REPORT);raise
