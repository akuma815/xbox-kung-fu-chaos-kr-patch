"""Independent, file-only verification of frozen SIMPLE candidate002.
All output is confined to this verifier directory. No candidate/source writes.
The parser, BC3 decoder, demand derivation, and invariants are local independent
implementations; only the separate reproduction/test phase imports builder code.
"""
import contextlib, hashlib, importlib, io, json, math, struct, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAND = ROOT/'work/simple_unified_candidate_002'
BASE = ROOT/'work/biography_simple_candidate_001/assets'
ASSETS = CAND/'assets'
MANIFEST_SHA = '5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd'
AUDIT_SHA = '26592c5066e6a3dfc1860c24d1762bdec52852cee2e743e3b761a04a58eb34cf'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data): return hashlib.sha256(data).hexdigest()
def filehash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
def readjson(path): return json.loads(path.read_bytes())
def outjson(name, value):
    target = HERE/name
    require(target.parent == HERE, 'Output escape')
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def code(record): return int.from_bytes(record[22:24], 'little')

def parse_abc(data):
    require(len(data) >= 52, 'ABC short header')
    kind, line, width, height, field, low, high, count = struct.unpack_from('<5I2HI', data)
    require((kind,line,width,height,field,low) == (0x80000004,23,512,1024,16,32), 'ABC fixed header')
    require(2 <= count <= 65536 and len(data) == 28+24*count, 'ABC count/length')
    records = [data[i:i+24] for i in range(28,len(data),24)]
    cps = list(map(code, records[1:]))
    require(cps == sorted(set(cps)), 'ABC sorted uniqueness')
    require(low == min(cps) and high == max(cps), 'ABC min/max')
    for record in records:
        uv = struct.unpack_from('<4f', record)
        require(all(math.isfinite(v) and 0 <= v <= 1 for v in uv), 'ABC finite normalized UV')
        require(uv[0] <= uv[2] and uv[1] <= uv[3], 'ABC inverted UV')
    return records

def lookup(records, cp):
    require(isinstance(cp,int) and 0 <= cp <= 65535, 'Lookup uint16')
    low, high = 1, len(records)-1
    while low <= high:
        middle = (low+high)//2
        if code(records[middle]) < cp: low = middle+1
        elif code(records[middle]) > cp: high = middle-1
        else: return records[middle]
    return None

def chunks(data, start=0, stop=None):
    stop = len(data) if stop is None else stop
    require(0 <= start <= stop <= len(data), 'Chunk range')
    result=[]
    while start < stop:
        require(start+12 <= stop, 'Short chunk')
        kind,size,version = struct.unpack_from('<III',data,start)
        end=start+12+size
        require(end <= stop, 'Chunk extent')
        result.append((kind,start,end,version))
        start=end
    return result

def parse_native(data):
    top=chunks(data)
    require(len(top)==1 and top[0][0]==21, 'Native top chunk')
    children=chunks(data,12)
    require([c[0] for c in children]==[1,3], 'Native children')
    require(children[0][1]==12 and children[1][2]-children[1][1]==12, 'Native extension')
    require(len(data)>=128 and struct.unpack_from('<I',data,24)[0]==5, 'Native platform')
    name=data[32:64].split(b'\0',1)[0].decode('ascii')
    fmt,one,zero,w,h,depth,mips,kind,compression,size=struct.unpack_from('<IHHHHBBBBI',data,96)
    require((fmt,one,zero,w,depth,mips,kind,compression)==(1280,1,0,512,32,1,4,15), 'Native texture format')
    require(h in (256,1024) and size==w*h and len(data)==size+128, 'Native payload extent')
    require(children[0][2]==116+size and children[1][1]==116+size, 'Native child boundaries')
    return name,w,h,data[116:116+size]

def parse_txd(data):
    outer=chunks(data)
    require(len(outer)==1 and outer[0][0]==22, 'TXD dictionary')
    children=chunks(data,12)
    require(children[0][:3]==(1,12,28) and children[-1][0]==3, 'TXD children')
    textures=[data[a:b] for t,a,b,v in children if t==21]
    require(struct.unpack_from('<H',data,24)[0]==len(textures), 'TXD count')
    return textures

def decode_bc3(data,w,h):
    require(isinstance(w,int) and isinstance(h,int) and w>0 and h>0 and w%4==0 and h%4==0, 'BC3 dimensions')
    require(len(data)==w*h, 'BC3 byte count')
    output=bytearray(w*h*4)
    for i in range(0,len(data),16):
        b=data[i:i+16]
        a0,a1=b[0],b[1]
        alphas=[a0,a1]
        if a0>a1:
            alphas += [((7-k)*a0+k*a1)//7 for k in range(1,7)]
        else:
            alphas += [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255]
        colors=[]
        for packed in struct.unpack_from('<HH',b,8):
            r,g,blue=(packed>>11)&31,(packed>>5)&63,packed&31
            colors.append(((r<<3)|(r>>2),(g<<2)|(g>>4),(blue<<3)|(blue>>2)))
        c0,c1=colors
        colors += [tuple((2*x+y)//3 for x,y in zip(c0,c1)), tuple((x+2*y)//3 for x,y in zip(c0,c1))]
        alpha_indices=int.from_bytes(b[2:8],'little')
        color_indices=int.from_bytes(b[12:16],'little')
        bx=(i//16)%(w//4)*4
        by=(i//16)//(w//4)*4
        for k in range(16):
            x,y=bx+k%4,by+k//4
            out=(y*w+x)*4
            output[out:out+4]=bytes((*colors[(color_indices>>(k*2))&3],alphas[(alpha_indices>>(k*3))&7]))
    return bytes(output)

def support(record,w=512,h=1024):
    u0,v0,u1,v1=struct.unpack_from('<4f',record)
    require(all(math.isfinite(v) for v in (u0,v0,u1,v1)), 'Nonfinite support')
    return (max(0,math.floor(w*u0-.5)),max(0,math.floor(h*v0-.5)),min(w,math.floor(w*u1-.5)+2),min(h,math.floor(h*v1-.5)+2))

def cell(slot):
    require(type(slot) is int and 0<=slot<675, 'Capacity overflow')
    return ((slot%25)*20,256+(slot//25)*28,20,28)

def derive_rendered(entry):
    text=entry['draft_text']
    marked=set()
    for control in entry['controls']:
        offset=control.get('offset',control.get('offset_utf16_units'))
        token=control['token']
        require(text[offset:offset+len(token)]==token, 'Control source mismatch')
        for i in range(offset,offset+len(token)):
            require(i not in marked, 'Control overlap')
            marked.add(i)
    return {ord(c) for i,c in enumerate(text) if i not in marked}

def assert_representation(chars, rep):
    require(sorted(chars)==[int(s[2:],16) for s in rep['codepoints']], 'Repertoire code list')
    require(''.join(map(chr,sorted(chars)))==rep['characters'] and len(chars)==rep['count'], 'Repertoire string/count')

def preserved(old_records,new_records,old_rgba,new_rgba):
    mapping={code(r):r for r in new_records[1:]}
    require(old_records[0]==new_records[0], 'Fallback changed')
    require([r for r in new_records[1:] if code(r) in {code(v) for v in old_records[1:]}]==old_records[1:], 'Inherited order/bytes changed')
    for i,r in enumerate(old_records):
        require(r==(new_records[0] if i==0 else mapping.get(code(r))), 'Inherited record changed')
        box=support(r)
        require(old_rgba.crop(box).tobytes()==new_rgba.crop(box).tobytes(), 'Inherited sampling changed')

class VerifierTests(unittest.TestCase):
    def test_decode_alpha_branches_and_color_order(self):
        ai=sum((i%8)<<(3*i) for i in range(16));ci=sum((i%4)<<(2*i) for i in range(16))
        for ends,alpha,rgb in [((255,0,0xf800,0x001f),[255,0,218,182,145,109,72,36],[(255,0,0),(0,0,255),(170,0,85),(85,0,170)]),((0,255,0x001f,0xf800),[0,255,51,102,153,204,0,255],[(0,0,255),(255,0,0),(85,0,170),(170,0,85)])]:
            block=bytes(ends[:2])+ai.to_bytes(6,'little')+struct.pack('<HHI',*ends[2:],ci)
            self.assertEqual(decode_bc3(block,4,4),b''.join(bytes((*rgb[i%4],alpha[i%8])) for i in range(16)))
    def test_decode_bad_extent(self):
        for blob,w,h in [(b'',4,4),(bytes(17),4,4),(bytes(16),3,4),(b'',0,4)]:
            with self.assertRaises(ValueError):decode_bc3(blob,w,h)
    def test_abc_negative_mutations(self):
        data=(ASSETS/'fe_font_simple.abc').read_bytes()
        self.assertEqual(len(parse_abc(data)),878)
        cases=[data[:-1],data+b'0',data[:27]]
        for off,fmt,val in [(24,'<I',879),(22,'<H',0),(12,'<I',256),(28,'<f',float('nan')),(28,'<f',1.5)]:
            changed=bytearray(data);struct.pack_into(fmt,changed,off,val);cases.append(bytes(changed))
        changed=bytearray(data);changed[76:100]=changed[52:76];cases.append(bytes(changed))
        for bad in cases:
            with self.assertRaises(ValueError):parse_abc(bad)
    def test_native_negative_mutations(self):
        data=(ASSETS/'fe_font_simple.native_texture.bin').read_bytes()
        self.assertEqual(parse_native(data)[1:3],(512,1024))
        cases=[data[:-1],data+b'0']
        for off,fmt,val in [(4,'<I',0xffffffff),(112,'<I',524304),(109,'<B',2),(24,'<I',9)]:
            b=bytearray(data);struct.pack_into(fmt,b,off,val);cases.append(bytes(b))
        for bad in cases:
            with self.assertRaises(ValueError):parse_native(bad)
    def test_capacity_and_actual_endpoint_scaling(self):
        self.assertEqual(cell(674),(480,984,20,28))
        for bad in [-1,675,676,1.5,True]:
            with self.assertRaises(ValueError):cell(bad)
        r=struct.pack('<4f3hH',0,984/1023,19/511,1008/1023,0,18,18,0xac00)
        self.assertEqual(support(r),(0,984,20,1010))
        self.assertNotEqual(support(r),support(r,511,1023))
    def test_lookup_absence_no_fallback(self):
        records=parse_abc((ASSETS/'fe_font_simple.abc').read_bytes())
        for c in [0,31,65535]:self.assertIsNone(lookup(records,c))
        for c in [-1,65536]:
            with self.assertRaises(ValueError):lookup(records,c)
    def test_control_reject_overlap_and_mismatch(self):
        self.assertEqual(derive_rendered({'draft_text':'A\\nB','controls':[{'offset':1,'token':'\\n'}]}),{65,66})
        for controls in [[{'offset':0,'token':'\\n'}],[{'offset':1,'token':'\\n'}]*2]:
            with self.assertRaises(ValueError):derive_rendered({'draft_text':'A\\nB','controls':controls})
    def test_preserved_record_mutation_and_removal_rejected(self):
        old=parse_abc((BASE/'fe_font_simple.abc').read_bytes())
        final=parse_abc((ASSETS/'fe_font_simple.abc').read_bytes())
        # Record checking must fail before it accesses any image.
        altered=list(final);r=bytearray(altered[1]);r[16]^=1;altered[1]=bytes(r)
        for bad in [altered,final[:1]+final[2:],[bytes(24)]+final[1:]]:
            with self.assertRaises(ValueError):preserved(old,bad,None,None)
    def test_inherited_RGBA_sample_mutation_rejected(self):
        record=struct.pack('<4f3hH',.2,.2,.3,.3,0,18,18,32)
        old=[bytes(24),record]
        before=Image.new('RGBA',(512,1024));after=before.copy()
        x,y,_,_=support(record);after.putpixel((x,y),(255,0,0,0))
        # Even invisible RGB mutation is detected, rather than checking alpha only.
        with self.assertRaisesRegex(ValueError,'sampling changed'):preserved(old,old,before,after)
    def test_TXD_count_and_container_mutations_rejected(self):
        data=(ASSETS/'fe_font_simple.txd').read_bytes()
        self.assertEqual(len(parse_txd(data)),1)
        bad=bytearray(data);struct.pack_into('<H',bad,24,73)
        for blob in [bytes(bad),data[:-1],data+b'0']:
            with self.assertRaises(ValueError):parse_txd(blob)

def main():
    require(filehash(ASSETS/'manifest.json')==MANIFEST_SHA,'Frozen manifest mismatch')
    manifest=readjson(ASSETS/'manifest.json')
    audit=readjson(ROOT/manifest['audit_path'])
    require(filehash(ROOT/manifest['audit_path'])==AUDIT_SHA,'Audit identity')
    candidate_before={str(p.relative_to(CAND)):filehash(p) for p in CAND.rglob('*') if p.is_file()}
    for name,h in manifest['payload_hashes'].items():require(filehash(ASSETS/name)==h,'Payload hash '+name)
    for name,h in manifest['code_freeze']['files'].items():require(filehash(CAND/name)==h,'Frozen code '+name)
    print('PASS frozen candidate and payload bindings',flush=True)
    pins=manifest['source_hashes_before_and_after']
    for name,h in pins.items():require(filehash(ROOT/name)==h,'Source pin '+name)
    source_profile=readjson(ROOT/'workspace/config/source_profile.json')
    paths=readjson(ROOT/'workspace/config/paths.local.json')
    iso=ROOT/paths['source_image']
    original_iso_hash=filehash(iso)
    require(original_iso_hash==source_profile['source']['sha256'],'Whole source ISO')
    existing_ver=readjson(ROOT/'build/poc_menu_003/verification.json')
    existing_iso=ROOT/'build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso'
    existing_iso_hash=filehash(existing_iso)
    require(existing_iso_hash==existing_ver['output_sha256'],'Existing ISO003')
    group=ROOT/'extracted/disc/global_en.group'; group_hash=filehash(group)
    member=next(e for e in existing_ver['members'] if e['path']=='global_en.group')
    require(group_hash==member['source_sha256'],'Source global JAM')
    source_group=existing_ver['original_group']
    with iso.open('rb') as f:
        f.seek(source_group['offset']);require(f.read(source_group['size'])==group.read_bytes(),'JAM vs source ISO slice')
    print('PASS 373 source pins; complete original/current ISO hashes; source global JAM',flush=True)

    records=parse_abc((ASSETS/'fe_font_simple.abc').read_bytes())
    inherited=parse_abc((BASE/'fe_font_simple.abc').read_bytes())
    require(len(records)==878 and len(inherited)==753,'Record counts')
    abc=(ASSETS/'fe_font_simple.abc').read_bytes();baseabc=(BASE/'fe_font_simple.abc').read_bytes()
    require(abc[:22]==baseabc[:22],'Header unexpected change')
    expected={code(r):r for r in records[1:]}
    require(len(expected)==877,'Mapped codes')
    for cp in range(65536): require(lookup(records,cp)==expected.get(cp),'Binary lookup '+str(cp))
    original=(ROOT/'extracted/jam/global_en/fe_font_simple.abc').read_bytes()
    oldrecords=[original[i:i+24] for i in range(28,len(original),24)]
    require(len(oldrecords)==225,'Original count')
    for i,r in enumerate(oldrecords):
        new=records[0] if i==0 else expected[code(r)]
        require(r[:4]==new[:4] and r[8:12]==new[8:12] and r[16:]==new[16:],'Original U/metrics/code')
        for offset in [4,12]:require(256*struct.unpack_from('<f',r,offset)[0]==1024*struct.unpack_from('<f',new,offset)[0],'Original H*V')
    texture=(ASSETS/'atlas.bc3').read_bytes();prior=(BASE/'atlas.bc3').read_bytes()
    decoded=decode_bc3(texture,512,1024);prior_decoded=decode_bc3(prior,512,1024)
    require(decoded==Image.open(ASSETS/'atlas_decoded.png').convert('RGBA').tobytes(),'Full RGBA vs PNG')
    require(decoded==Image.frombytes('RGBA',(512,1024),texture,'bcn',3).tobytes(),'Full RGBA vs Pillow')
    im=Image.frombytes('RGBA',(512,1024),decoded);before=Image.frombytes('RGBA',(512,1024),prior_decoded)
    preserved(inherited,records,before,im)
    native=(ASSETS/'fe_font_simple.native_texture.bin').read_bytes()
    priornative=(BASE/'fe_font_simple.native_texture.bin').read_bytes()
    require(parse_native(native)==('fe_font_simple',512,1024,texture),'Native texture match')
    require(native[:116]==priornative[:116] and native[-12:]==priornative[-12:],'Native protected headers')
    textures=parse_txd((ASSETS/'fe_font_simple.txd').read_bytes())
    require(textures==[native],'Standalone TXD one texture')
    source_textures=parse_txd((ROOT/'extracted/jam/global_en/global_en.txd').read_bytes())
    require(len(source_textures)==73,'Source TXD count')
    source_simple=[t for t in source_textures if t[32:64].split(b'\0')[0]==b'fe_font_simple']
    require(len(source_simple)==1,'Source SIMPLE unique')
    require(parse_native(source_simple[0])[3]==texture[:512*256],'Original BC3 prefix')
    print('PASS independent BC3 full RGBA, all65536 lookups, 753 inherited sampling regions, original 225 H*V',flush=True)

    catalog=readjson(ROOT/manifest['catalog_path']);cat={e['wording_id']:e for e in catalog['records']}
    require(len(cat)==426 and audit['unresolved_consumer_draft_count']==13 and audit['excluded_new_ordinary_NC_instruction37'],'Scope')
    selected=[e for e in audit['entries'] if 'FONT_SIMPLE' in e['required_font_families']]
    require(len(selected)==188,'SIMPLE entries')
    simple=set()
    for entry in selected:
        c=cat[entry['wording_id']]
        require(entry['draft_text']==c['draft_text'] and entry['draft_sha256']==c['draft_sha256'],'Catalog binding')
        require(digest(c['draft_text'].encode())==c['draft_text_utf8_sha256'],'Draft wording hash')
        rendered=derive_rendered(entry);assert_representation(rendered,entry['rendered_glyph_repertoire']);simple|=rendered
    assert_representation(simple,audit['per_font_requirements']['FONT_SIMPLE']['demand'])
    bio=set();units=0
    for name,h in manifest['draft_inputs'].items():
        require(filehash(ROOT/name)==h,'Biography pin')
        draft=readjson(ROOT/name)
        for entry in draft['entries']:
            bio.update(map(ord,entry['draft_prose']));units+=1
    demand=simple|bio;newcodes=sorted(demand-{code(r) for r in inherited[1:]})
    require((len(simple),len(bio),len(demand),sum(0xac00<=c<=0xd7a3 for c in demand),len(manifest['draft_inputs']),units)==(553,485,684,651,9,119),'Independent demand totals')
    assert_representation(demand,audit['combined_SIMPLE']['deduplicated_union'])
    require(len(newcodes)==125 and newcodes==manifest['coverage']['new_codepoints'],'New glyph set')
    require(all(lookup(records,c) is not None for c in demand),'Demand missing or fallback')
    for cp in demand-{32}:
        require(im.crop(support(expected[cp])).getchannel('A').getbbox() is not None,'Empty demanded glyph U+%04X'%cp)
    glyphs=readjson(ASSETS/'glyph_map.json');baseglyphs=readjson(BASE/'glyph_map.json')
    require(len(glyphs)==653 and glyphs[:528]==baseglyphs,'Inherited placements')
    require([g['codepoint'] for g in glyphs[528:]]==newcodes,'New placements membership')
    fontpath=Path(manifest['font']['path_hint']);require(filehash(fontpath)==manifest['font']['sha256'],'Font identity')
    font=ImageFont.truetype(str(fontpath),16)
    with TTFont(fontpath) as tf: cmap=tf.getBestCmap()
    allowed=set();glyph_results=[];max_error=0;changed_alpha=0
    for g in glyphs:
        require(g['allocation']==list(cell(g['slot'])),'Grid placement')
    for g in glyphs[528:]:
        cp=g['codepoint'];x,y,w,h=cell(g['slot'])
        require(cp in cmap and cmap[cp]!='.notdef','Missing source glyph')
        tile=Image.new('RGBA',(60,84),(255,255,255,0))
        ImageDraw.Draw(tile).text((22,33),chr(cp),font=font,fill='white')
        full=tile.getchannel('A').getbbox();require(full is not None,'Empty source glyph')
        box=[full[0]-20,full[1]-28,full[2]-20,full[3]-28]
        require(0<box[0]<box[2]<20 and 0<box[1]<box[3]<25,'Raster clipping')
        sourcealpha=tile.crop((20,28,40,56)).getchannel('A')
        target=im.crop((x,y,x+w,y+h)).getchannel('A')
        require(list(target.getbbox())==box==g['ink_bbox'],'Decoded bounds')
        require(bytes(bool(a) for a in sourcealpha.tobytes())==bytes(bool(a) for a in target.tobytes()),'Binary ink mask')
        require(before.crop((x,y,x+w,y+h)).getchannel('A').getbbox() is None,'Occupied source slot')
        require(expected[cp]==struct.pack('<4f3hH',x/511,y/1023,(x+19)/511,(y+24)/1023,0,18,18,cp),'Historical endpoint bytes/metrics')
        rect=support(expected[cp]);foreign=[]
        for yy in range(rect[1],rect[3]):
            for xx in range(rect[0],rect[2]):
                if not (x<=xx<x+w and y<=yy<y+h) and im.getpixel((xx,yy))[3]:foreign.append((xx,yy))
        require(not foreign,'Neighbor ink')
        require(im.crop(rect).getchannel('A').getbbox() is not None,'Empty sample support')
        for row in range(7):
            offset=((y//4+row)*128+x//4)*16
            allowed.update(range(offset,offset+80))
        errors=[abs(a-b) for a,b in zip(sourcealpha.tobytes(),target.tobytes())]
        max_error=max(max_error,max(errors));changed_alpha+=sum(v!=0 for v in errors)
        u0,v0,u1,v1=struct.unpack_from('<4f',expected[cp])
        glyph_results.append({'codepoint':cp,'slot':g['slot'],'allocation':[x,y,w,h],'ink_bbox':box,'actual_WU_HV':[512*u0,1024*v0,512*u1,1024*v1],'linear_support':rect,'foreign_ink':False,'binary_ink_mask_equal':True})
    diffs={i for i,(a,b) in enumerate(zip(prior,texture)) if a!=b}
    require(diffs<=allowed and len(allowed)==70000,'Unplanned BC3 difference')
    write_plan=readjson(ASSETS/'bc3_expected_writes.json')
    independent_rows={}
    for g in glyphs[528:]:
        x,y,_,_=cell(g['slot'])
        for row in range(7):
            offset=((y//4+row)*128+x//4)*16
            independent_rows[offset]={'offset':offset,'length':80,'codepoint':g['codepoint'],'expected_sha256':digest(prior[offset:offset+80]),'final_sha256':digest(texture[offset:offset+80])}
    require(len(write_plan)==len(independent_rows)==875,'BC3 row writer count')
    require({e['offset']:e for e in write_plan}==independent_rows,'BC3 writer identities/bounds/hashes')
    for slot in range(653,675):
        x,y,w,h=cell(slot);require(im.crop((x,y,x+w,y+h)).getchannel('A').getbbox() is None,'Free slot ink')
    outjson('glyph_checks.json',glyph_results)
    print('PASS rederived 684 demanded codepoints/651 Hangul, 125 new ink masks, 653/675 slots, neighbor isolation',flush=True)

    log=io.StringIO()
    testresult=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(VerifierTests))
    require(testresult.wasSuccessful(),'Independent negative tests')
    (HERE/'independent_tests.log').write_text(log.getvalue(),encoding='utf-8')
    # Builder production-code tests and byte reproduction are deliberately separate
    # from this verifier's own parsing/decoding/demand checks above.
    sys.path.insert(0,str(CAND))
    build=importlib.import_module('build_candidate')
    tests=importlib.import_module('test_contracts')
    blog=io.StringIO()
    result=unittest.TextTestRunner(stream=blog,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
    require(result.wasSuccessful(),'Builder contract tests')
    (HERE/'builder_contract_tests.log').write_text(blog.getvalue(),encoding='utf-8')
    reproduced,_=build.build_data()
    require(len(reproduced)==11,'Reproduction output count')
    for name,data in reproduced.items():require((ASSETS/name).read_bytes()==data,'Byte reproduction '+name)
    for name,h in pins.items():require(filehash(ROOT/name)==h,'Source final pin '+name)
    for name,h in candidate_before.items():require(filehash(CAND/name)==h,'Candidate mutated '+name)
    report={
        'status':'PASS_STATIC_ONLY_NOT_RUNTIME_NOT_VISUAL_APPROVAL',
        'candidate_manifest_sha256':MANIFEST_SHA,'audit_sha256':AUDIT_SHA,
        'verification_implementation':'Separately authored parser, BC3 RGBA decoder, demand derivation, sampling and mutation tests; builder imported only for separate production contract tests and byte reproduction.',
        'scope':{'catalog_records':426,'SIMPLE_route_records':188,'biography_profiles':9,'biography_units':119,'simple_codepoints':len(simple),'biography_codepoints':len(bio),'union_codepoints':len(demand),'union_Hangul':651,'new_glyphs':125,'unresolved13_not_claimed':True,'new_ordinary_NC37_not_claimed':True},
        'abc':{'records':878,'mapped_codes':877,'uint16_lookup_cases':65536,'inherited_byte_exact_records':753,'original_exact_WU_HV_records':225,'fallback_used_for_demand':False,'all_683_nonspace_demanded_glyphs_nonempty':True},
        'texture':{'dimensions':[512,1024],'independent_full_RGBA_matches_Pillow_and_PNG':True,'inherited_RGBA_sampling_regions_unchanged':753,'non_target_BC3_bytes_preserved':True,'independent_row_writer_hash_checks':875,'planned_write_bytes':len(allowed),'actual_changed_BC3_bytes':len(diffs),'new_binary_ink_masks_equal':125,'new_foreign_ink_count':0,'alpha_max_abs_error':max_error,'alpha_changed_pixels':changed_alpha,'used_append_cells':653,'capacity':675,'free_append_cells':22},
        'UV_distinction':'New record endpoints deliberately retain historical x/511,y/1023 profile for append-only continuity. Verification uses actual 512*U,1024*V. This is not exact pixel-index normalization and is not GPU filtering/runtime proof.',
        'source_integrity':{'manifest_pins_rechecked':len(pins),'original_iso':{'path':str(iso.relative_to(ROOT)),'sha256':original_iso_hash,'full_rehash':True},'existing_iso003':{'path':str(existing_iso.relative_to(ROOT)),'sha256':existing_iso_hash,'full_rehash':True},'global_JAM':{'path':str(group.relative_to(ROOT)),'sha256':group_hash,'exact_source_ISO_slice':True},'source_global_TXD_texture_count':73,'candidate_TXD_texture_count':1,'candidate_is_not_global_replacement':True,'candidate_files_unchanged_during_review':len(candidate_before)},
        'tests':{'independent_test_methods_passed':testresult.testsRun,'production_builder_contract_tests_passed':result.testsRun,'deterministic_outputs_byte_exact':len(reproduced)},
        'preserved_same_figure_basis':'All 753 inherited ABC records and full RGBA sampling-support regions are byte-exact against biography candidate001; no biography scene was regenerated by this verifier. This is preservation evidence for the same figure basis, not whole-game, runtime, or aesthetic approval.',
        'limits':['No emulator, UI, input, window, app-process inspection or runtime interaction.','No candidate, source, original/current ISO, JAM, translations, README or STATUS modifications.','Full GPU filtering/LOD/loading/residency and font-route reachability remain unverified.','Action icons/dynamic insertion values and unresolved13/new ordinary NC37 remain outside this glyph demand claim.','Single-texture candidate TXD is an isolated development artifact, not a 73-texture global dictionary replacement.','No release approval or distribution eligibility.'],
        'evidence_files':['verify_candidate.py','independent_tests.log','builder_contract_tests.log','glyph_checks.json'],
        'final_binary_sha256':{n:manifest['payload_hashes'][n] for n in ['fe_font_simple.abc','atlas.bc3','fe_font_simple.native_texture.bin','fe_font_simple.txd']},
    }
    outjson('verification_report.json',report)
    print(json.dumps({'status':report['status'],'report_sha256':filehash(HERE/'verification_report.json'),'independent_tests':testresult.testsRun,'production_tests':result.testsRun,'byte_exact_outputs':len(reproduced)}),flush=True)

if __name__=='__main__':main()
