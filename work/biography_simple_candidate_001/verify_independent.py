"""Independent static-only verifier. Does not import candidate builder."""
import hashlib, io, json, math, struct, bisect
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ASSETS=HERE/'assets'
PLAN=ROOT/'work/analysis/biography_font_layout_plan_005.json'
PLAN_SHA='e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592'
def sha(b): return hashlib.sha256(b).hexdigest()
def need(c,m):
    if not c: raise AssertionError(m)
def read(p): return p.read_bytes()
def records(b):
    need(len(b)>=28,'ABC header')
    n=struct.unpack_from('<I',b,24)[0]
    need(len(b)==28+n*24,'ABC exact extent')
    return [b[28+i*24:52+i*24] for i in range(n)]
def code(r): return struct.unpack_from('<H',r,22)[0]
def rect(r):
    u,v,U,V=struct.unpack_from('<4f',r)
    need(all(math.isfinite(t) and 0<=t<=1 for t in (u,v,U,V)), 'Finite normalized coordinates')
    return round(u*511),round(v*1023),round(U*511)+1,round(V*1023)+1

def chunk(b,p,end,kind,version):
    need(p+12<=end,'Truncated chunk header')
    k,n,v=struct.unpack_from('<III',b,p)
    need(k==kind and v==version and p+12+n<=end,'Chunk kind/version/bounds')
    return p+12,p+12+n

def alpha_decode(b):
    out=bytearray(512*1024)
    for by in range(256):
        for bx in range(128):
            p=(by*128+bx)*16
            a,z=b[p:p+2]
            table=[a,z]
            if a>z: table += [((7-i)*a+i*z)//7 for i in range(1,7)]
            else: table += [((5-i)*a+i*z)//5 for i in range(1,5)]+[0,255]
            bits=int.from_bytes(b[p+2:p+8],'little')
            for j in range(16): out[(by*4+j//4)*512+bx*4+j%4]=table[(bits>>(3*j))&7]
    return bytes(out)

def main():
    need(sha(read(PLAN))==PLAN_SHA,'Pinned plan')
    plan=json.loads(read(PLAN))
    pins={str(ROOT/p):h for p,h in plan['inputs'].items()}
    pins[str(PLAN)]=PLAN_SHA
    pins[str(ROOT/'extracted/jam/global_en/global_en.txd')]='07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
    fontpath=Path(plan['font_input']['path'])
    pins[str(fontpath)]='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
    olddir=ROOT/'work/font_expanded_candidates_002/simple'
    for p,h in pins.items(): need(sha(read(Path(p)))==h,'Input hash: '+p)
    drafts=[]; demand=set()
    for name,ver in [('shao','002'),('candi','002'),('cap','002'),('chi','002'),('luc','001'),('lam','001'),('nin','001'),('cho','001'),('xui','001')]:
        path=ROOT/f'workspace/text/translation/bio_{name}_draft_{ver}.json'
        d=json.loads(read(path)); drafts.append(path.relative_to(ROOT).as_posix())
        demand.update(ord(c) for e in d['entries'] for c in e['draft_prose'] if c not in '\r\n')
    need(len(demand)==485 and sum(0xac00<=c<=0xd7a3 for c in demand)==462,'Nine draft repertoire')
    need(demand==set(map(ord,plan['demand_union']['characters'])),'Plan/drafts union')
    abc=read(ASSETS/'fe_font_simple.abc'); rs=records(abc)
    oldabc=read(olddir/'fe_font_simple.abc'); old=records(oldabc)
    orig=records(read(ROOT/'extracted/jam/global_en/fe_font_simple.abc'))
    need(len(rs)==753 and len(old)==486 and len(orig)==225,'Record populations')
    need(struct.unpack_from('<3I',abc,4)==(23,512,1024),'ABC geometry')
    need(abc[:22]==oldabc[:22],'ABC header preserved except max/count')
    codes=[code(r) for r in rs[1:]]; mapped=dict(zip(codes,rs[1:]))
    need(codes==sorted(set(codes)),'Sorted unique nonfallback records')
    oldmap={code(r):r for r in old[1:]}
    need(rs[0]==old[0],'Fallback exact bytes')
    need(all(mapped[c]==r for c,r in oldmap.items()),'Every inherited record unchanged')
    added=sorted(demand-set(oldmap))
    need(len(added)==267 and set(mapped)==set(oldmap)|set(added),'Exact new additions')
    need(demand<=set(mapped),'No missing demand or fallback')
    need(struct.unpack_from('<H',abc,22)[0]==max(mapped),'ABC upper code bound')
    inherited_hangul=sorted(set(oldmap)-set(range(32,256)))
    need(len(inherited_hangul)==261,'Inherited Hangul count')
    for slot,c in enumerate(inherited_hangul):
        x=slot%25*20; y=256+slot//25*28
        need(rect(mapped[c])==(x,y,x+20,y+25),'Inherited slot occupancy')
    for c in range(65536):
        lo,hi=1,len(rs)-1; found=rs[0]
        while lo<=hi:
            mid=(lo+hi)//2; k=code(rs[mid])
            if k==c: found=rs[mid]; break
            if k<c: lo=mid+1
            else: hi=mid-1
        need(found==mapped.get(c,rs[0]),'uint16 lookup')
    atlas=read(ASSETS/'atlas.bc3'); oldatlas=read(olddir/'atlas.bc3')
    need(len(atlas)==len(oldatlas)==524288,'BC3 extent')
    need(atlas[:512*256]==oldatlas[:512*256],'Original top block rows')
    source_txd=read(ROOT/'extracted/jam/global_en/global_en.txd')
    need(atlas[:512*256]==source_txd[1567260+116:1567260+116+512*256],'Original source texture BC3')
    allowed=set()
    for slot in range(261,528):
        x=(slot%25)*20; y=256+(slot//25)*28
        allowed.update((yy*128+xx)*16 for yy in range(y//4,(y+28)//4) for xx in range(x//4,(x+20)//4))
    changed={p for p in range(0,len(atlas),16) if atlas[p:p+16]!=oldatlas[p:p+16]}
    need(changed<=allowed,'Writes outside new cell BC3 blocks')
    image=Image.frombytes('RGBA',(512,1024),atlas,'bcn',3)
    oldimage=Image.frombytes('RGBA',(512,1024),oldatlas,'bcn',3)
    decoded=alpha_decode(atlas)
    need(decoded==image.getchannel('A').tobytes(),'Independent BC3 alpha decoder versus Pillow')
    for r in old:
        u,v,U,V=struct.unpack_from('<4f',r)
        # Every linear-filter support texel in the UV rectangle remains identical.
        x0=max(0,math.floor(min(u,U)*512-.5)); x1=min(512,math.floor(max(u,U)*512-.5)+2)
        y0=max(0,math.floor(min(v,V)*1024-.5)); y1=min(1024,math.floor(max(v,V)*1024-.5)+2)
        need(image.crop((x0,y0,x1,y1)).tobytes()==oldimage.crop((x0,y0,x1,y1)).tobytes(),'Inherited full linear sampling support')
    for r in orig:
        q=rs[0] if r==orig[0] else mapped[code(r)]
        need(q[:4]==r[:4] and q[8:12]==r[8:12] and q[16:]==r[16:],'Original U metrics code')
        for off in (4,12): need(struct.unpack_from('<f',q,off)[0]*1024==struct.unpack_from('<f',r,off)[0]*256,'Exact original H times V')
    fontbytes=read(fontpath); font=ImageFont.truetype(io.BytesIO(fontbytes),16)
    with TTFont(io.BytesIO(fontbytes)) as tt: cmap=tt.getBestCmap()
    per=[]; loss_max=0; loss_pixels=0
    for i,c in enumerate(added):
        need(c in cmap and cmap[c]!='.notdef','CMAP missing')
        slot=261+i; x=slot%25*20; y=256+slot//25*28
        r=mapped[c]
        need(oldimage.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'New cell previously unused')
        expected=struct.pack('<4f3hH',x/511,y/1023,(x+19)/511,(y+24)/1023,0,18,18,c)
        need(r==expected,'New slot UV and metrics')
        canvas=Image.new('L',(60,84)); ImageDraw.Draw(canvas).text((22,33),chr(c),font=font,fill=255)
        bbox=canvas.getbbox(); need(bbox is not None,'Empty raster')
        box=tuple((v-(20 if j%2==0 else 28)) for j,v in enumerate(bbox))
        need(0<box[0]<box[2]<20 and 0<box[1]<box[3]<25,'Raster fits sample with guard')
        actual=image.crop((x,y,x+20,y+25)).getchannel('A').getbbox()
        need(actual==box,'Raster/decoded ink bbox')
        source_alpha=canvas.crop((20,28,40,56)).tobytes()
        actual_alpha=image.crop((x,y,x+20,y+28)).getchannel('A').tobytes()
        need(all(bool(a)==bool(b) for a,b in zip(source_alpha,actual_alpha)),'Full binary ink mask preserved')
        errors=[abs(a-b) for a,b in zip(source_alpha,actual_alpha)]
        loss_max=max(loss_max,max(errors)); loss_pixels+=sum(e!=0 for e in errors)
        need(image.crop((x,y,x+20,y+28)).getchannel('A').getbbox()==box,'Allocation ink bounds')
        per.append({'codepoint':c,'slot':slot,'bbox':list(box),'metrics':[0,18,18]})
    for r in rs:
        x,y,X,Y=rect(r); need(0<=x<X<=512 and 0<=y<Y<=1024,'All UV sample bounds')
    native=read(ASSETS/'fe_font_simple.native_texture.bin')
    previous_native=read(olddir/'fe_font_simple.native_texture.bin')
    version=struct.unpack_from('<I',previous_native,8)[0]
    a,b=chunk(native,0,len(native),21,version); need(b==len(native),'Native outer exact extent')
    c,d=chunk(native,a,b,1,version)
    need(c==24 and d==116+len(atlas),'Native struct extent')
    e,f=chunk(native,d,b,3,version); need(e==f==b,'Native empty extension')
    need(native[:116]==previous_native[:116] and native[-12:]==previous_native[-12:],'Native headers untouched')
    need(native[116:d]==atlas,'Native BC3 matches standalone')
    need(struct.unpack_from('<IHHHHBBBBI',native,96)==(1280,1,0,512,1024,32,1,4,15,524288),'Native texture geometry and format')
    txd=read(ASSETS/'fe_font_simple.txd')
    a,b=chunk(txd,0,len(txd),22,version); need(b==len(txd),'TXD full extent')
    c,d=chunk(txd,a,b,1,version); need(d-c==4 and struct.unpack_from('<H',txd,c)[0]==1,'TXD one texture')
    e,f=chunk(txd,d,b,21,version); need(txd[d:f]==native,'TXD embedded exact native')
    g,h=chunk(txd,f,b,3,version); need(g==h==b,'TXD empty extension and no extra data')
    glyphmap=json.loads(read(ASSETS/'glyph_map.json'))
    need(len(glyphmap)==528 and [g['codepoint'] for g in glyphmap]==inherited_hangul+added,'Glyph map population/order')
    for slot,g in enumerate(glyphmap):
        x=slot%25*20; y=256+slot//25*28
        need(g['slot']==slot and g['allocation']==[x,y,20,28] and g['sample']==[x,y,20,25],'Glyph map geometry')
        need(g['character']==chr(g['codepoint']),'Glyph map character')
        need(g['ink_bbox']==list(image.crop((x,y,x+20,y+25)).getchannel('A').getbbox()),'Glyph map actual ink bbox')
        need(g['provenance']==('inherited_font002_fixed_slot' if slot<261 else 'new_biography_demand'),'Glyph provenance')
    manifest=json.loads(read(ASSETS/'manifest.json'))
    for key in ('runtime_verified','human_approval','design_approved','selected_for_game_build','distribution_eligible','primary244_coverage_claim','primary318_coverage_claim'):
        need(manifest[key] is False,'Manifest claim boundary')
    need(manifest['plan_sha256']==PLAN_SHA and set(manifest['draft_inputs'])==set(drafts),'Manifest exact scope')
    for path,h in manifest['draft_inputs'].items(): need(h==pins[str(ROOT/path)],'Manifest draft pin')
    for path,h in manifest['source_hashes_before_and_after'].items(): need(sha(read(ROOT/path))==h,'Manifest source hash')
    for path,h in manifest['payload_hashes'].items():
        blob=read(ASSETS/path)
        need(sha(blob)==h and len(blob)==manifest['payload_sizes'][path],'Manifest payload hash/size')
    need(set(manifest['expected_outputs'])=={p.relative_to(ASSETS).as_posix() for p in ASSETS.rglob('*') if p.is_file()},'Manifest output inventory')
    need(manifest['bc3_loss']['alpha_max_abs_error']==loss_max and manifest['bc3_loss']['alpha_changed_pixels']==loss_pixels,'Manifest independently measured compression loss')
    need(Image.open(ASSETS/'atlas_decoded.png').convert('RGBA').tobytes()==image.tobytes(),'Decoded atlas PNG exact')
    for p,h in pins.items(): need(sha(read(Path(p)))==h,'Post-verification input hash: '+p)
    return {'status':'PASS_STATIC_ONLY','plan_sha256':PLAN_SHA,'input_hash_checks':len(pins),'drafts':drafts,'demand_codepoints':485,'demand_hangul':462,'records':753,'inherited_records_byte_exact':486,'original_records_exact_H_times_V':225,'new_glyph_checks':267,'binary_ink_masks_equal':267,'alpha_max_abs_error':loss_max,'alpha_changed_pixels':loss_pixels,'glyphmap_entries_checked':528,'manifest_consistent':True,'uint16_lookup_checks':65536,'changed_bc3_blocks':len(changed),'allowed_new_cell_blocks':len(allowed),'independent_alpha_decoder_exact':True,'inherited_linear_support_preserved':True,'glyph_checks':per,'artifact_hashes':{p.name:sha(read(p)) for p in ASSETS.iterdir() if p.is_file()},'limits':['Static file verification only. No runtime, visual approval, integration, release, or primary 244/318 coverage claim.']}
if __name__=='__main__':
    try: result=main()
    except Exception as exc:
        result={'status':'FAIL','error':str(exc)}
        print(json.dumps(result))
        raise
    (HERE/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('glyph_checks','artifact_hashes','drafts')},indent=2))
