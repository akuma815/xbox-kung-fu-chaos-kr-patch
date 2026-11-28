"""Independent static parser/BC3 decoder; imports no candidate builder or core.
Independent algorithm, not independently authored human review. No runtime claim.
"""
import hashlib, io, json, math, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'assets'
AUDIT='work/analysis/ui_font_requirements_011.json'
AUDIT_SHA='26592c5066e6a3dfc1860c24d1762bdec52852cee2e743e3b761a04a58eb34cf'
BASE=ROOT/'work/biography_simple_candidate_001/assets'
FONT=ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'

def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
    if not c:raise AssertionError(m)
def read(p):return p.read_bytes()
def rep(o):
    x=[int(c[2:],16) for c in o['codepoints']]
    need(x==sorted(set(x)) and ''.join(map(chr,x))==o['characters'] and len(x)==o['count'],'Repertoire representations')
    return set(x)
def rs(b):
    need(len(b)>=28,'ABC short header');n=int.from_bytes(b[24:28],'little')
    need(0<n<=65536 and len(b)==28+24*n,'ABC extent')
    return [b[k:k+24] for k in range(28,len(b),24)]
def code(r):return int.from_bytes(r[22:24],'little')
def support(r,h=1024):
    u,v,U,V=struct.unpack_from('<ffff',r)
    need(all(math.isfinite(t) and 0<=t<=1 for t in (u,v,U,V)) and u<=U and v<=V,'UV bounds')
    return max(0,math.floor(u*512-.5)),max(0,math.floor(v*h-.5)),min(512,math.floor(U*512-.5)+2),min(h,math.floor(V*h-.5)+2)
def chunk(b,p,end,typ):
    need(p+12<=end,'Chunk truncated');k,n,v=struct.unpack_from('<III',b,p)
    need(k==typ and p+12+n<=end,'Chunk kind/length')
    return p+12,p+12+n,v

def decode_bc3(data,width,height):
    """Pure Python BC3 full RGBA decoder: alpha endpoints plus opaque BC1 colors."""
    need(width>0 and height>0 and width%4==height%4==0 and len(data)==width*height,'BC3 dimensions')
    result=bytearray(width*height*4)
    for by in range(height//4):
        for bx in range(width//4):
            block=data[(by*(width//4)+bx)*16:(by*(width//4)+bx+1)*16]
            a,z=block[0],block[1]
            at=[a,z]+([((7-k)*a+k*z)//7 for k in range(1,7)] if a>z else [((5-k)*a+k*z)//5 for k in range(1,5)]+[0,255])
            ab=int.from_bytes(block[2:8],'little');c0,c1,cb=struct.unpack_from('<HHI',block,8)
            def rgb565(c):
                r=(c>>11)&31;g=(c>>5)&63;b=c&31
                return ((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2))
            c,d=rgb565(c0),rgb565(c1)
            colors=[c,d,tuple((2*x+y)//3 for x,y in zip(c,d)),tuple((x+2*y)//3 for x,y in zip(c,d))]
            for j in range(16):
                offset=((by*4+j//4)*width+bx*4+j%4)*4
                result[offset:offset+4]=bytes((*colors[(cb>>(2*j))&3],at[(ab>>(3*j))&7]))
    return bytes(result)

def main():
    need(sha(read(ROOT/AUDIT))==AUDIT_SHA,'Audit final binding')
    audit=json.loads(read(ROOT/AUDIT));need(audit['unique_draft_count']==426 and audit['excluded_new_ordinary_NC_instruction37'],'Scope fence')
    catalog=json.loads(read(ROOT/audit['catalog_path']))
    need(sha(read(ROOT/audit['catalog_path']))==audit['catalog_sha256']=='abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b','Catalog pin')
    manifest=json.loads(read(OUT/'manifest.json'))
    for key in ('runtime_verified','human_approval','selected_for_game_build','distribution_eligible'):need(manifest[key] is False,'Invalid eligibility claim')
    need(manifest['audit_sha256']==AUDIT_SHA,'Manifest audit identity')
    for n,h in manifest['source_hashes_before_and_after'].items():need(sha(read(ROOT/n))==h,'Source pin: '+n)
    freeze=json.loads(read(HERE/'code_freeze.json'))
    need(freeze==manifest['code_freeze'],'Frozen code binding')
    for p,h in freeze['files'].items():need(sha(read(HERE/p))==h,'Frozen code changed: '+p)
    cat={e['wording_id']:e for e in catalog['records']}
    simple=set();simple_entries=[]
    for e in audit['entries']:
        if 'FONT_SIMPLE' not in e['required_font_families']:continue
        c=cat[e['wording_id']]
        need(e['id']==c['id'] and e['draft_text']==c['draft_text'] and e['draft_sha256']==c['draft_sha256'],'Current wording identity')
        simple|=rep(e['rendered_glyph_repertoire']);simple_entries.append(e)
    need(len(simple_entries)==188 and simple==rep(audit['combined_SIMPLE']['primary188_demand']),'SIMPLE188 exact demand')
    bio=set();units=0
    prior_manifest=json.loads(read(BASE/'manifest.json'))
    for p,h in prior_manifest['draft_inputs'].items():
        need(sha(read(ROOT/p))==h,'Biography draft pin')
        d=json.loads(read(ROOT/p))
        for e in d['entries']:bio.update(map(ord,e['draft_prose']));units+=1
    demand=simple|bio
    need(units==119 and len(bio)==485 and len(demand)==684 and demand==rep(audit['combined_SIMPLE']['deduplicated_union']),'Full declared scope')
    abc=read(OUT/'fe_font_simple.abc');baseabc=read(BASE/'fe_font_simple.abc')
    final,old=rs(abc),rs(baseabc);original=rs(read(ROOT/'extracted/jam/global_en/fe_font_simple.abc'))
    need((len(final),len(old),len(original))==(878,753,225),'ABC record populations')
    codes=[code(r) for r in final[1:]];mapping=dict(zip(codes,final[1:]));oldcodes=[code(r) for r in old[1:]]
    need(codes==sorted(set(codes)),'Sorted unique code table')
    need(abc[:22]==baseabc[:22] and final[0]==old[0],'ABC immutable header/fallback')
    need(struct.unpack_from('<III',abc,4)==(23,512,1024),'ABC geometry')
    need([r for r in final[1:] if code(r) in set(oldcodes)]==old[1:],'Inherited753 byte/order preservation')
    missing=sorted(demand-set(oldcodes));need(len(missing)==125 and set(codes)==set(oldcodes)|set(missing),'Exact additions only')
    need(set(missing)==rep(audit['combined_SIMPLE']['standalone_biography001']['combined_missing']),'Audit exact additions')
    need(demand<=set(codes) and bio<=set(oldcodes),'No fallback for demand, inherited bio coverage')
    for c in range(65536):
        lo,hi=1,len(final)-1;found=final[0]
        while lo<=hi:
            m=(lo+hi)//2;k=code(final[m])
            if c==k:found=final[m];break
            if c<k:hi=m-1
            else:lo=m+1
        need(found==mapping.get(c,final[0]),'All uint16 lookup check')
    for i,r in enumerate(original):
        q=final[0] if i==0 else mapping[code(r)]
        need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Original U/metrics/code preservation')
        for off in (4,12):
            a,b=struct.unpack_from('<f',r,off)[0]*256,struct.unpack_from('<f',q,off)[0]*1024
            need(a==b and struct.pack('<f',a)==struct.pack('<f',b),'Original real/binary32 H*V')
    atlas=read(OUT/'atlas.bc3');basepixels=read(BASE/'atlas.bc3')
    full=decode_bc3(atlas,512,1024);priorfull=decode_bc3(basepixels,512,1024)
    decoded=Image.frombytes('RGBA',(512,1024),full);before=Image.frombytes('RGBA',(512,1024),priorfull)
    pillow=Image.frombytes('RGBA',(512,1024),atlas,'bcn',3)
    need(full==pillow.tobytes(),'Independent full RGBA BC3 decoder versus Pillow')
    need(priorfull==Image.frombytes('RGBA',(512,1024),basepixels,'bcn',3).tobytes(),'Independent baseline RGBA decoder')
    allowed=set()
    for slot in range(528,653):
        x=slot%25*20;y=256+slot//25*28
        allowed.update((yy*128+xx)*16 for yy in range(y//4,(y+28)//4) for xx in range(x//4,(x+20)//4))
    changed={p for p in range(0,len(atlas),16) if atlas[p:p+16]!=basepixels[p:p+16]}
    need(changed<=allowed and len(atlas)==524288 and atlas[:131072]==basepixels[:131072],'BC3 protected writes')
    source=read(ROOT/'extracted/jam/global_en/global_en.txd');_,end,_=chunk(source,0,len(source),22)
    p=12;original_payload=None
    while p<end:
        k,n,v=struct.unpack_from('<III',source,p);stop=p+12+n;need(stop<=end,'Source dictionary child extent')
        if k==21 and source[p+32:p+64].split(b'\0')[0]==b'fe_font_simple':
            need(original_payload is None,'Duplicate source native');original_payload=source[p+116:stop-12]
        p=stop
    need(original_payload==atlas[:131072],'Original BC3 exact source bytes')
    for r in old:need(before.crop(support(r)).tobytes()==decoded.crop(support(r)).tobytes(),'Inherited full RGBA W*U/H*V support')
    fontbytes=read(FONT);need(sha(fontbytes)==FONT_SHA,'Font pin');font=ImageFont.truetype(io.BytesIO(fontbytes),16)
    with TTFont(io.BytesIO(fontbytes)) as tt:cmap=tt.getBestCmap()
    per=[];maxloss=0;changedalpha=0
    for i,c in enumerate(missing):
        slot=528+i;x=slot%25*20;y=256+slot//25*28
        need(c in cmap and cmap[c]!='.notdef','Missing cmap glyph')
        need(before.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'Append slot source ink')
        need(mapping[c]==struct.pack('<4f3hH',x/511,y/1023,(x+19)/511,(y+24)/1023,0,18,18,c),'Historical new UV profile/metrics')
        canvas=Image.new('L',(60,84));ImageDraw.Draw(canvas).text((22,33),chr(c),font=font,fill=255)
        bbox=canvas.getbbox();need(bbox is not None,'Empty raster');local=(bbox[0]-20,bbox[1]-28,bbox[2]-20,bbox[3]-28)
        need(0<local[0]<local[2]<20 and 0<local[1]<local[3]<25,'Raster clipping')
        raw=canvas.crop((20,28,40,56));actual=decoded.crop((x,y,x+20,y+28)).getchannel('A')
        need(actual.getbbox()==local,'Decoded cell bounds')
        a,b=raw.tobytes(),actual.tobytes();need(all(bool(m)==bool(n) for m,n in zip(a,b)),'Binary ink-mask preservation')
        maxloss=max(maxloss,max(abs(m-n) for m,n in zip(a,b)));changedalpha+=sum(m!=n for m,n in zip(a,b))
        box=support(mapping[c]);need(decoded.crop(box).getchannel('A').getbbox() is not None,'New actual support empty')
        for yy in range(box[1],box[3]):
            for xx in range(box[0],box[2]):
                if not(x<=xx<x+20 and y<=yy<y+28):need(decoded.getpixel((xx,yy))[3]==0,'Foreign ink in sampling support')
        per.append(dict(codepoint=c,slot=slot,bbox=list(local),actual_support=list(box)))
    for r in final:support(r)
    glyphs=json.loads(read(OUT/'glyph_map.json'));oldglyphs=json.loads(read(BASE/'glyph_map.json'))
    need(glyphs[:528]==oldglyphs and len(glyphs)==653,'Inherited glyph-map entries unchanged')
    for i,g in enumerate(glyphs):
        x=i%25*20;y=256+i//25*28
        need(g['slot']==i and g['allocation']==[x,y,20,28] and g['sample']==[x,y,20,25],'Full glyph-map allocation')
        need(g['character']==chr(g['codepoint']) and list(decoded.crop((x,y,x+20,y+28)).getchannel('A').getbbox())==g['ink_bbox'],'Glyph-map code and decoded bbox')
    need([g['codepoint'] for g in glyphs[528:]]==missing,'Added map ordering')
    native=read(OUT/'fe_font_simple.native_texture.bin');oldnative=read(BASE/'fe_font_simple.native_texture.bin')
    need(native[:116]==oldnative[:116] and native[-12:]==oldnative[-12:] and native[116:-12]==atlas,'Native header/payload preservation')
    a,b,v=chunk(native,0,len(native),21);need(b==len(native),'Native exact extent');c,d,_=chunk(native,a,b,1);e,f,_=chunk(native,d,b,3)
    need(c==24 and d==116+524288 and e==f==b,'Native struct/extension')
    need(struct.unpack_from('<IHHHHBBBBI',native,96)==(1280,1,0,512,1024,32,1,4,15,524288),'Native format')
    txd=read(OUT/'fe_font_simple.txd');a,b,_=chunk(txd,0,len(txd),22);need(b==len(txd),'Dictionary exact extent')
    c,d,_=chunk(txd,a,b,1);need(d-c==4 and int.from_bytes(txd[c:c+2],'little')==1,'Exactly one texture')
    e,f,_=chunk(txd,d,b,21);need(txd[d:f]==native,'Dictionary native exact');g,h,_=chunk(txd,f,b,3);need(g==h==b,'Dictionary no additional payload')
    writeplan=json.loads(read(OUT/'bc3_expected_writes.json'));need(len(writeplan)==875,'Write plan row count')
    seen=set()
    for w in writeplan:
        start=w['offset'];stop=start+w['length'];need(start>=131072 and stop<=len(atlas),'Write range')
        positions=set(range(start,stop));need(not positions&seen,'Writer overlap');seen|=positions
        need(sha(basepixels[start:stop])==w['expected_sha256'] and sha(atlas[start:stop])==w['final_sha256'],'Writer expected/final bytes')
    need(seen=={j for offset in allowed for j in range(offset,offset+16)},'Write-plan covers exactly allowed cells')
    need(manifest['bc3_loss']['alpha_max_abs_error']==maxloss and manifest['bc3_loss']['alpha_changed_pixels']==changedalpha,'Manifest loss metrics')
    need(Image.open(OUT/'atlas_decoded.png').convert('RGBA').tobytes()==full,'Decoded PNG exact independent RGBA')
    for n,h in manifest['payload_hashes'].items():need(sha(read(OUT/n))==h and len(read(OUT/n))==manifest['payload_sizes'][n],'Output manifest digest')
    need(set(manifest['expected_outputs'])=={p.name for p in OUT.iterdir() if p.is_file()},'Exact asset inventory')
    for n,h in manifest['source_hashes_before_and_after'].items():need(sha(read(ROOT/n))==h,'Post-check source pin')
    return dict(status='PASS_STATIC_ONLY',audit_sha256=AUDIT_SHA,source_hash_checks=len(manifest['source_hashes_before_and_after']),current_primary_catalog_records=426,proven_or_conditional_SIMPLE_records=188,biography_profiles=9,biography_prose_units=119,demand_codepoints=684,new_glyphs=125,records=878,inherited_records_byte_exact=753,original_records_exact_WU_HV=225,uint16_lookup_checks=65536,missing_demand=0,independent_full_RGBA_BC3_exact=True,inherited_full_sampling_support_preserved=753,changed_bc3_blocks=len(changed),allowed_bc3_blocks=len(allowed),append_cells_used=653,append_capacity=675,free_cells=22,alpha_max_abs_error=maxloss,alpha_changed_pixels=changedalpha,binary_ink_masks_equal=125,glyph_checks=per,artifact_sha256={p.name:sha(read(p)) for p in OUT.iterdir() if p.is_file()},limits=['Independent parser and full RGBA decoder do not import builder/core but were authored by the same worker; this is not independent human review.','Static-only local engineering candidate, not all426 font families or whole game, no integration, runtime, layout/readability approval, distribution eligibility, or outside426 authored37 coverage claim.','Historical endpoint generation was retained; correct W*U/H*V sampling-support checks do not prove GPU rendering.'])
if __name__=='__main__':
    result=main();target=HERE/'independent_verification.json'
    if target.exists():need(read(target)==(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),'Independent result drift')
    else:
        with target.open('xb') as f:f.write((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print(json.dumps({k:v for k,v in result.items() if k not in ('glyph_checks','artifact_sha256')},indent=2))
