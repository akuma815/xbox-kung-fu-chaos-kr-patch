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
CAT = 'workspace/text/reports/draft_worklist_015.json'
AUDIT = 'work/analysis/ui_font_requirements_016.json'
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


def demand():
    audit=readj(ROOT/AUDIT); catalog=readj(ROOT/CAT)
    require(audit['catalog_sha256']==hashfile(ROOT/CAT),'Audit catalog identity')
    cat={r['id']:r for r in catalog['records']}; require(len(cat)==len(audit['entries'])==1017,'1017 primary population')
    result={f:set() for f in ('simple','ornate','system')}; counts={f:0 for f in result}; unresolved=[]; drafts={}
    for e in audit['entries']:
        c=cat[e['id']]; require(c['wording_id']==e['wording_id'] and c['draft_text']==e['draft_text'],'Exact catalog wording')
        require(sha(c['draft_text'].encode())==c['draft_text_utf8_sha256'],'Text digest')
        path=c['draft_path']; pin(ROOT/path,c['draft_sha256'])
        if path not in drafts: drafts[path]={r['id']:r for r in readj(ROOT/path)['entries']}
        require(drafts[path][c['id']]['draft_text']==c['draft_text'],'Actual authored draft')
        if not e['required_font_families']: unresolved.append(e['id']); continue
        units,controls=render_units(c['draft_text']); require(units==repertoire(e['rendered_glyph_repertoire']),'Parsed primary units')
        for f in result:
            if 'FONT_'+f.upper() in e['required_font_families']: result[f]|=units; counts[f]+=1
    for f in result:
        s=audit['per_font_requirements']['FONT_'+f.upper()]
        require(result[f]==repertoire(s['demand']) and counts[f]==s['primary_record_count'],'Primary summary')
    bios=set(); ids=set()
    for e in audit['biography_units']:
        pin(ROOT/e['draft_path'],e['draft_sha256']); doc=readj(ROOT/e['draft_path'])
        rows=[r for r in doc['entries'] if r['wording_id']==e['wording_id']]
        require(len(rows)==1 and rows[0]['draft_prose']==e['draft_prose'],'Exact biography')
        require(set(map(ord,e['draft_prose']))==repertoire(e['rendered_glyph_repertoire']),'Biography demand')
        bios.update(map(ord,e['draft_prose'])); ids.add(e['wording_id'])
    require(len(ids)==119 and len(bios)==485,'Biography denominator'); result['simple']|=bios
    credits=readj(ROOT/'work/credits_package_001/draft.json')['entries']; require(len(credits)==80,'Separate credits80')
    cr={r['id']:r for r in credits}; crseen=set(); creditsets={}
    review=readj(ROOT/'work/credits_review_001/review.json'); context=readj(ROOT/'work/credits_context_001/context.json')
    pin(ROOT/'work/credits_context_001/context.json',review['context_sha256'])
    sourcepath=ROOT/'extracted/jam/front_end_en/credits.inf'; pin(sourcepath,review['source_sha256']); source=sourcepath.read_bytes()
    semantic={r['line']:r for r in review['semantic_reviews']}; require(len(semantic)==80 and not review['confirmed_defects'],'Separately reviewed80')
    source_rows={r['line']:r for r in context['languages']['en']['rows']}
    for r in credits:
        sr=source_rows[r['line']]; rr=semantic[r['line']]; raw=bytes.fromhex(r['source_raw_hex']); off=r['source_offset']
        require(source[off:off+len(raw)]==raw and sr['raw_hex']==r['source_raw_hex'] and sr['offset']==off,'Credits raw source bytes')
        require(rr['draft_text']==r['draft_text'] and rr['source_text']==r['source_text'] and not rr['human_approved'],'Reviewed credits wording')
        require(rr['review_state']=='independently_reviewed_development_proposal','Independent review state')
    import re
    for f in ('simple','ornate'):
        vals=set(); rows=audit['credits']['per_font_requirements']['FONT_'+f.upper()]['row_bindings']
        require(len(rows)==(79 if f=='simple' else 1),'Credits family denominator')
        for e in rows:
            r=cr[e['id']]; require(e['draft_text']==r['draft_text'] and e['line']==r['line'],'Exact credits binding')
            require(source_rows[r['line']]['style']['font']==(2 if f=='simple' else 0),'Credits source font family')
            m=re.match(r'^\{t[0-9]+\}',r['draft_text']); require(m is not None,'Credits style')
            body=r['draft_text'][m.end():]; require(body==e['rendered_body'] and not any(c in body for c in '{}\r\n'),'Credits body')
            vals.update(map(ord,body)); crseen.add(e['id'])
        result[f]|=vals; creditsets[f]=sorted(vals)
    require(crseen==set(cr),'Every credits row exactly reviewed')
    emit('demand.json',dict(primary_count=1017,primary_family_counts=counts,unresolved=unresolved,biography_units=119,separate_credits=80,credits_codepoints=creditsets,codepoints={f:sorted(v) for f,v in result.items()}))
    return result

PROFILE={'simple':(20,28,25,16,23,256,2048,712,937),'ornate':(28,36,33,24,31,512,2048,328,553),'system':(20,28,28,16,26,256,512,78,303)}
def family(f,needed,override=None):
    cw,ch,sh,fs,metric,sourceh,H,oldcells,oldcount=PROFILE[f]
    base=ROOT/(f'work/{f}_expanded_candidate_004/assets' if f!='system' else 'work/font_expanded_candidates_002/system')
    folder=ROOT/(f'work/{f}_expanded_candidate_005/assets' if f!='system' else 'work/system_expanded_candidate_003/assets')
    old={p.name:p.read_bytes() for p in base.iterdir() if p.is_file()}; new={p.name:p.read_bytes() for p in folder.iterdir() if p.is_file()}
    if override: new.update(override)
    name='fe_font_'+f; an=name+'.abc'; nn=name+'.native_texture.bin'
    geo,rows,codes=parse_abc(new[an]); og,ors,ocs=parse_abc(old[an]); require(geo==og==(metric,512,H) and len(ors)==oldcount,'Fixed geometry/records')
    missing=sorted(needed-set(ocs)); require(set(codes)==set(ocs)|set(missing),'Exact additions')
    rm=dict(zip(codes,rows[1:])); require(rows[0]==ors[0] and all(rm[record_cp(r)]==r for r in ors[1:]),'Every prior record byte')
    require(needed<=set(codes),'No demanded fallback')
    for c in range(65536):
        lo,hi=1,len(rows)-1; got=0
        while lo<=hi:
            mid=(lo+hi)//2; val=record_cp(rows[mid])
            if val==c: got=mid; break
            if val<c: lo=mid+1
            else: hi=mid-1
        i=bisect.bisect_left(codes,c); require(got==(i+1 if i<len(codes) and codes[i]==c else 0),'All uint16 lookups')
    w,h,payload=parse_native(new[nn],name); ow,oh,prior=parse_native(old[nn],name)
    require((w,h)==(ow,oh)==(512,H) and payload==new['atlas.bc3'] and prior==old['atlas.bc3'],'Native payload')
    require(new[nn][:116]==old[nn][:116] and new[nn][-12:]==old[nn][-12:],'Native headers exact')
    _,sn=parse_txd((ROOT/'extracted/jam/global_en/global_en.txd').read_bytes()); src=[n for n in sn if n[32:64].split(b'\0')[0]==name.encode()]
    require(len(src)==1,'Source native'); sw,ssh,sp=parse_native(src[0],name); require((sw,ssh)==(512,sourceh) and payload[:len(sp)]==sp,'Source dimensions/prefix')
    before=decode_bc3(prior,w,h); after=decode_bc3(payload,w,h)
    require(after.tobytes()==Image.open(io.BytesIO(new['atlas_decoded.png'])).convert('RGBA').tobytes(),'FullRGBA PNG independent decode')
    require(after.tobytes()==new['atlas.rgba' if f=='system' else 'atlas_decoded.rgba'],'FullRGBA raw independent decode')
    supports=[]; preserved=[]
    for r in ors:
        box,pos=sample_support(r,w,h); supports.append(box)
        require(before.crop(box).tobytes()==after.crop(box).tobytes(),'Old sample support fullRGBA including transparentRGB')
        preserved.append(dict(codepoint=record_cp(r),record_hex=r.hex(),support=box,actual_positions=list(map(str,pos)),rgba_sha256=sha(after.crop(box).tobytes())))
    om=json.loads(old['glyph_map.json']); nm=json.loads(new['glyph_map.json']); require(len(om)==oldcells and nm[:oldcells]==om and len(nm)==oldcells+len(missing),'Old map preservation')
    def box(slot):
        y,x=divmod(slot,512//cw); return x*cw,sourceh+y*ch,(x+1)*cw,sourceh+(y+1)*ch
    capacity=(512//cw)*((H-sourceh)//ch); used={g.get('slot',i) for i,g in enumerate(om)}
    def free(rs,occupied):
        sb=[sample_support(r,w,h)[0] for r in rs]; safe=[]; guard=[]
        for s in range(capacity):
            if s not in occupied: (guard if any(intersects(box(s),b) for b in sb) else safe).append(s)
        return safe,guard
    safe,guards=free(ors,used); slots=safe[:len(missing)]
    require([g['slot'] for g in nm[oldcells:]]==slots,'First guarded safe cells')
    require(guards==({'simple':[692,713],'ornate':[287],'system':list(range(78,103))}[f]),'Baseline guards')
    for i,g in enumerate(nm):
        s=g.get('slot',i); x,y,X,Y=box(s)
        require(g['allocation']==[x,y,cw,ch] and g['sample']==[x,y,cw,sh] and chr(g['codepoint'])==g['character'],'All glyph geometry')
        require(list(after.crop((x,y,X,Y)).getchannel('A').getbbox())==g['ink_bbox'],'All glyph ink')
    pin(FONT,FONT_SHA); font=ImageFont.truetype(str(FONT),fs)
    with TTFont(str(FONT)) as tt: cmap=tt.getBestCmap()
    rebuilt=bytearray(prior); owned=bytearray(len(prior)); writes=[]; glyphs=[]; nr=[]
    for c,s,g in zip(missing,slots,nm[oldcells:]):
        require(g['codepoint']==c and cmap.get(c) not in (None,'.notdef'),'New source cmap')
        x,y,X,Y=box(s); require(before.crop((x,y,X,Y)).getchannel('A').getbbox() is None,'Empty new cell')
        canvas=Image.new('RGBA',(cw*5,ch*5),(255,255,255,0)); ImageDraw.Draw(canvas).text((2*cw+2,2*ch+5),chr(c),font=font,fill='white')
        ink=canvas.getchannel('A').getbbox(); require(ink is not None,'Nonempty raster'); ink=(ink[0]-2*cw,ink[1]-2*ch,ink[2]-2*cw,ink[3]-2*ch)
        require(0<ink[0]<ink[2]<cw and 0<ink[1]<ink[3]<sh,'Unclipped raster')
        tile=canvas.crop((2*cw,2*ch,3*cw,3*ch)); aa=tile.getchannel('A').tobytes(); ab=after.crop((x,y,X,Y)).getchannel('A').tobytes()
        require(all(bool(a)==bool(b) for a,b in zip(aa,ab)),'Binary ink agreement')
        dw,dh=(512,H) if f=='system' else (511,H-1)
        r=struct.pack('<4f3hH',x/dw,y/dh,(X-1)/dw,(y+sh-1)/dh,0,cw-2,cw-2,c); require(rm[c]==r,'New explicit UV contract'); nr.append(r)
        supp,pos=sample_support(r,w,h); require(supp[0]<=x+ink[0] and supp[1]<=y+ink[1] and supp[2]>=x+ink[2] and supp[3]>=y+ink[3],'Support contains ink')
        for yy in range(supp[1],supp[3]):
            for xx in range(supp[0],supp[2]):
                if not(x<=xx<X and y<=yy<Y): require(after.getpixel((xx,yy))[3]==0,'No foreign ink')
        stream=io.BytesIO(); tile.save(stream,format='DDS',pixel_format='DXT5'); enc=stream.getvalue(); require(enc[84:88]==b'DXT5' and len(enc)==128+cw*ch,'Encoder profile'); enc=enc[128:]; n=cw//4*16
        for j in range(ch//4):
            o=((y//4+j)*128+x//4)*16; b=enc[j*n:(j+1)*n]; require(not any(owned[o:o+n]),'No overlap'); owned[o:o+n]=b'\1'*n; rebuilt[o:o+n]=b
            writes.append(dict(offset=o,length=n,slot=s,codepoint=c,expected_sha256=sha(prior[o:o+n]),final_sha256=sha(b)))
        glyphs.append(dict(codepoint=c,slot=s,source_alpha=sha(aa),decoded_alpha=sha(ab),max_alpha_error=max(abs(a-b) for a,b in zip(aa,ab)),changed_alpha_pixels=sum(a!=b for a,b in zip(aa,ab)),actual_support=supp))
    require(bytes(rebuilt)==payload,'Full BC3 independent reproduction')
    require(writes==json.loads(new['bc3_expected_writes.json']),'Exact write plan')
    hdr=bytearray(old[an][:28]); struct.pack_into('<H',hdr,22,max(codes)); struct.pack_into('<I',hdr,24,len(rows))
    require(bytes(hdr)+ors[0]+b''.join(sorted(ors[1:]+nr,key=record_cp))==new[an],'Full ABC reproduction')
    require(old[nn][:116]+bytes(rebuilt)+old[nn][-12:]==new[nn],'Full native reproduction')
    if f!='system':
        tn=name+'.txd'; children,ns=parse_txd(new[tn]); oc,on=parse_txd(old[tn]); a,z=children[1][1:3]
        require(ns==[new[nn]] and on==[old[nn]] and children==oc and old[tn][:a]+new[nn]+old[tn][z:]==new[tn],'Full standalone TXD reproduction')
    future,fg=free(rows,used|set(slots)); manifest=json.loads(new['manifest.json'])
    require(set(new)==set(manifest['expected_outputs']),'Inventory')
    for n,hsh in manifest['payload_hashes'].items(): require(sha(new[n])==hsh,'Manifest payload identity')
    require(len(future)==manifest['profile']['safe_future_count' if f=='system' else 'safely_appendable_free_cells'],'Recalculated future capacity')
    if override is None:
        emit(f+'_preserved.json',preserved); emit(f+'_new_rasters.json',glyphs); emit(f+'_writes.json',writes)
    return dict(status='PASS_STATIC_ONLY',directory=str(folder.relative_to(ROOT)),candidate_manifest_sha256=sha(new['manifest.json']),payload_hashes={n:sha(b) for n,b in new.items()},old_records=oldcount,total_records=len(rows),all_uint16_lookup=65536,new_codepoints=missing,required_codes=len(needed),prior_guards=guards,new_slots=slots,future_safe_slots=future,future_guard_slots=fg,future_safe_count=len(future),max_alpha_error=max(g['max_alpha_error'] for g in glyphs),old_sample_RGBA_preserved=oldcount,source_dimensions=[sw,ssh],current_dimensions=[w,h],independent_binary_reproduction=True,runtime=False,full_screen_fit=False,integration=False)

def main():
    global OUT
    approved=readj(HERE/'accepted_pins.json'); protected=set()
    for path,h in approved.items(): pin(ROOT/path,h); protected.add(ROOT/path)
    for f in PROFILE:
        d=ROOT/('work/system_expanded_candidate_003' if f=='system' else f'work/{f}_expanded_candidate_005')
        freeze=readj(d/'code_freeze.json'); require(freeze['status']=='FROZEN_BEFORE_FINAL_OUTPUTS','Code freeze status')
        for p,h in freeze['files'].items(): pin(d/p,h); protected.add(d/p)
        for p,h in readj(d/'input_binding.json')['pins'].items(): pin(ROOT/p,h); protected.add(ROOT/p)
        protected.update(p for p in d.rglob('*') if p.is_file())
    protected.add(FONT); protected.update(p for p in HERE.glob('*.py'))
    before={str(p):dict(bytes=p.stat().st_size,sha256=hashfile(p)) for p in sorted(protected)}
    i=1
    while (HERE/f'run{i:03}').exists(): i+=1
    OUT=HERE/f'run{i:03}'; OUT.mkdir(); emit('protected_before.json',before)
    needs=demand(); results={f:family(f,needs[f]) for f in PROFILE}; tests=[]
    for f in PROFILE:
        d=ROOT/results[f]['directory']; name='fe_font_'+f; abc=(d/(name+'.abc')).read_bytes()
        def rejected(label,ov,want):
            try: family(f,needs[f],ov)
            except ValueError as e:
                require(want in str(e),'Wrong rejection '+str(e)); tests.append(dict(family=f,test=label,rejected=str(e)))
            else: raise ValueError('Mutation accepted: '+label)
        b=bytearray(abc); b[28+16]^=1; rejected('inherited sentinel metrics',{name+'.abc':bytes(b)},'Every prior record byte')
        b=abc[:-1]; rejected('truncated ABC',{name+'.abc':b},'ABC extent')
        b=bytearray((d/(name+'.native_texture.bin')).read_bytes()); b[104]^=4
        rejected('native dimensions',{name+'.native_texture.bin':bytes(b)},'Native BC3 size')
        # Mutate transparent RGB in a guarded lower-atlas cell and regenerate views.
        H=PROFILE[f][6]; cw,ch,_,_,_,sy=PROFILE[f][:6]; s=results[f]['prior_guards'][-1]; y,x=divmod(s,512//cw); x*=cw; y=sy+y*ch
        old=(d/'atlas.bc3').read_bytes(); b=bytearray(old); offset=((y//4)*128+x//4)*16; b[offset+8]^=1; raw=bytes(b)
        ni=decode_bc3(raw,512,H); png=io.BytesIO(); ni.save(png,format='PNG'); nat=(d/(name+'.native_texture.bin')).read_bytes()
        ov={'atlas.bc3':raw,name+'.native_texture.bin':nat[:116]+raw+nat[-12:],'atlas_decoded.png':png.getvalue(),('atlas.rgba' if f=='system' else 'atlas_decoded.rgba'):ni.tobytes()}
        rejected('guard transparent RGB mutation',ov,'Old sample support fullRGBA')
    after={str(p):dict(bytes=p.stat().st_size,sha256=hashfile(p)) for p in sorted(protected)}; require(before==after,'Protected files changed')
    emit('protected_after.json',after); emit('mutation_tests.json',tests)
    emit('acceptance.json',dict(status='PASS_STATIC_FONT_ASSETS_ONLY',reviewer_sha256=hashfile(Path(__file__)),reviewed_prior_helper_sha256=hashfile(HERE/'reviewed004.py'),frozen_inputs=approved,protected_files=len(protected),families=results,mutation_tests=tests,limits=['Glyph supply and static asset acceptance only; no gameplay or full-screen fit established.','No dictionary, JAM or ISO integration. No UI, emulator, input, windows, process or security actions.','Full old records, mixed UV conventions and fullRGBA sampling preserved; actual sampling uses W*U/H*V.','New SYSTEM endpoints use512; SIMPLE/ORNATE keep511/2047 historical storage.','Current demand remains draft/unapproved. Conditional and unresolved consumer routes retain audit016 limits.']))
    print(json.dumps(dict(report=str(OUT/'acceptance.json'),sha256=hashfile(OUT/'acceptance.json'),families={f:dict(new=len(r['new_codepoints']),future=r['future_safe_count']) for f,r in results.items()})))
if __name__=='__main__': main()
