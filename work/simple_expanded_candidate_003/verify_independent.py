"""Separate algorithmic static parser/BC3 decoder; imports no candidate builder or core.
Independent algorithm, not independently authored human review. No runtime claim.
"""
import hashlib, io, json, math, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'assets'
AUDIT='work/analysis/ui_font_requirements_013.json'
AUDIT_SHA='e44f440cfa30487365a8a112009b6bab02482a09140242b23686778ad769b058'
BASE=ROOT/'work/simple_unified_candidate_002/assets'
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
def support(r,h=2048):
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

def parse_abc(data,height):
    need(len(data)>=52,'Short ABC')
    kind,line,w,h,field,low,high,n=struct.unpack_from('<5I2HI',data)
    need((kind,line,w,h,field,low)==(0x80000004,23,512,height,16,32),'ABC fixed header')
    records=rs(data);codes=[code(r) for r in records[1:]]
    need(codes==sorted(set(codes)) and min(codes)==low and max(codes)==high,'ABC unique sorted bounds')
    for r in records:support(r,height)
    return records

def native_payload(b,height):
    a,z,_=chunk(b,0,len(b),21);need(z==len(b),'Native exact extent')
    c,d,_=chunk(b,a,z,1);e,f,_=chunk(b,d,z,3)
    need(c==24 and d==116+512*height and e==f==z==128+512*height,'Native children extents')
    need(struct.unpack_from('<I',b,24)[0]==5 and b[32:64].split(b'\0')[0]==b'fe_font_simple','Native identity/platform')
    need(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,height,32,1,4,15,512*height),'Native format/mips/payload length')
    return b[116:-12]

def main():
    from fractions import Fraction
    auditbytes=read(ROOT/AUDIT);need(sha(auditbytes)==AUDIT_SHA,'Audit pin')
    audit=json.loads(auditbytes);need(audit['unique_draft_count']==573 and audit['unresolved_consumer_draft_count']==13 and audit['excluded_tentative_combat_round16'],'Frozen scope')
    catalogbytes=read(ROOT/audit['catalog_path']);need(sha(catalogbytes)==audit['catalog_sha256']=='b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab','Catalog pin')
    catalog=json.loads(catalogbytes);cat={e['wording_id']:e for e in catalog['records']};need(len(cat)==573,'Catalog population')
    manifest=json.loads(read(OUT/'manifest.json'));freeze=json.loads(read(HERE/'code_freeze.json'))
    for k in ('runtime_verified','human_approval','design_approval','selected_for_game_build','distribution_eligible'):need(manifest[k] is False,'Approval guard')
    need(manifest['exclusions']=={'unresolved_catalog_records':13,'pending_combat_round_records':16,'pending_training_records':58,'pending_character_records':21},'Scope fence')
    need(freeze==manifest['code_freeze'],'Freeze binding')
    for n,h in freeze['files'].items():need(sha(read(HERE/n))==h,'Frozen code mutation')
    for p,h in manifest['source_hashes_before_and_after'].items():need(sha(read(ROOT/p))==h,'Input pin:'+p)
    simple=set();entrycount=0
    for e in audit['entries']:
        if 'FONT_SIMPLE' not in e['required_font_families']:continue
        c=cat[e['wording_id']];need(e['id']==c['id'] and e['draft_text']==c['draft_text'] and e['draft_sha256']==c['draft_sha256'] and sha(e['draft_text'].encode())==c['draft_text_utf8_sha256'],'Exact current wording')
        excluded=set();text=e['draft_text']
        for control in e['controls']:
            offset=control.get('offset',control.get('offset_utf16_units'));token=control['token'];need(text[offset:offset+len(token)]==token,'Control identity')
            for i in range(offset,offset+len(token)):need(i not in excluded,'Control overlap');excluded.add(i)
        actual={ord(c) for i,c in enumerate(text) if i not in excluded};need(actual==rep(e['rendered_glyph_repertoire']),'Rendered repertoire rederivation')
        simple|=actual;entrycount+=1
    need(entrycount==335 and len(simple)==628 and simple==rep(audit['per_font_requirements']['FONT_SIMPLE']['demand']),'SIMPLE335 demand')
    prior=json.loads(read(BASE/'manifest.json'));bio=set();units=0
    for p,h in prior['draft_inputs'].items():
        need(sha(read(ROOT/p))==h,'Biography pin')
        for e in json.loads(read(ROOT/p))['entries']:bio.update(map(ord,e['draft_prose']));units+=1
    demand=simple|bio
    need(len(prior['draft_inputs'])==9 and units==119 and len(bio)==485 and len(demand)==723 and sum(0xac00<=c<=0xd7a3 for c in demand)==690,'Combined population')
    need(demand==rep(audit['combined_SIMPLE']['deduplicated_union']),'Combined audit representation')
    abc=read(OUT/'fe_font_simple.abc');baseabc=read(BASE/'fe_font_simple.abc')
    final=parse_abc(abc,2048);old=parse_abc(baseabc,1024);original=parse_abc(read(ROOT/'extracted/jam/global_en/fe_font_simple.abc'),256)
    need((len(final),len(old),len(original))==(917,878,225),'Record populations')
    allowed_header=set(range(12,16))|set(range(22,28));need(all(abc[i]==baseabc[i] for i in range(28) if i not in allowed_header),'Unexpected ABC header mutation')
    codes=[code(r) for r in final[1:]];mapping=dict(zip(codes,final[1:]));oldcodes={code(r) for r in old[1:]}
    missing=sorted(demand-oldcodes);need(len(missing)==39 and set(codes)==oldcodes|set(missing),'Exact additions, no pruning')
    need(set(missing)==rep(audit['combined_SIMPLE']['actual_unified_SIMPLE002']['combined_missing']),'Audit additions identity')
    need(demand<=set(codes) and bio<=oldcodes,'Required mapping no fallback')
    for c in range(65536):
        lo,hi=1,len(final)-1;found=final[0]
        while lo<=hi:
            mid=(lo+hi)//2;k=code(final[mid])
            if k==c:found=final[mid];break
            if c<k:hi=mid-1
            else:lo=mid+1
        need(found==mapping.get(c,final[0]),'Exhaustive uint16 lookup/fallback')
    for population,height in ((old,1024),(original,256)):
        for i,r in enumerate(population):
            q=final[0] if i==0 else mapping[code(r)]
            need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'U,metrics,code preservation')
            for off in (4,12):
                a=struct.unpack_from('<f',r,off)[0];b=struct.unpack_from('<f',q,off)[0]
                need(Fraction(a)*height==Fraction(b)*2048 and struct.pack('<f',a*height)==struct.pack('<f',b*2048),'Exact rational/binary32 H*V')
    need([code(r) for r in final[1:] if code(r) in oldcodes]==[code(r) for r in old[1:]],'Inherited order')
    atlas=read(OUT/'atlas.bc3');basepixels=read(BASE/'atlas.bc3');template=basepixels+bytes(524288)
    need(len(atlas)==1048576 and len(basepixels)==524288,'Payload lengths')
    raw=decode_bc3(atlas,512,2048);oldraw=decode_bc3(basepixels,512,1024)
    need(raw==Image.frombytes('RGBA',(512,2048),atlas,'bcn',3).tobytes(),'Independent final full RGBA versus Pillow')
    need(oldraw==Image.frombytes('RGBA',(512,1024),basepixels,'bcn',3).tobytes(),'Independent inherited full RGBA versus Pillow')
    decoded=Image.frombytes('RGBA',(512,2048),raw);before=Image.frombytes('RGBA',(512,1024),oldraw)
    protected=Image.frombytes('RGBA',(512,2048),decode_bc3(template,512,2048))
    allowed=set()
    for slot in range(653,692):
        x=slot%25*20;y=256+slot//25*28
        allowed.update((yy*128+xx)*16 for yy in range(y//4,(y+28)//4) for xx in range(x//4,(x+20)//4))
    changed={p for p in range(0,len(atlas),16) if atlas[p:p+16]!=template[p:p+16]}
    need(changed<=allowed and atlas[:131072]==basepixels[:131072],'Protected compressed bytes')
    # Every unowned old and extended block remains unchanged, including each old
    # 512-wide row's stride. Rows containing new cells differ only in owned blocks.
    for row in range(256):
        for offset in range(row*2048,(row+1)*2048,16):
            if offset not in allowed:need(atlas[offset:offset+16]==basepixels[offset:offset+16],'Original-width row stride preservation')
    source=read(ROOT/'extracted/jam/global_en/global_en.txd');_,end,_=chunk(source,0,len(source),22);need(int.from_bytes(source[24:26],'little')==73,'Original TXD73')
    p=12;native_source=[]
    while p<end:
        k,n,v=struct.unpack_from('<III',source,p);stop=p+12+n;need(stop<=end,'Source child bounds')
        if k==21 and source[p+32:p+64].split(b'\0')[0]==b'fe_font_simple':native_source.append(source[p:stop])
        p=stop
    need(len(native_source)==1 and native_payload(native_source[0],256)==atlas[:131072],'Original native bytes')
    for i,r in enumerate(old):
        q=final[0] if i==0 else mapping[code(r)];rect=support(r,1024)
        need(rect==support(q) and before.crop(rect).tobytes()==decoded.crop(rect).tobytes(),'Inherited full support RGBA')
    fontbytes=read(FONT);need(sha(fontbytes)==FONT_SHA,'Font pin');font=ImageFont.truetype(io.BytesIO(fontbytes),16)
    with TTFont(io.BytesIO(fontbytes)) as tt:cmap=tt.getBestCmap()
    per=[];maxloss=0;loss_count=0
    for i,c in enumerate(missing):
        slot=653+i;x=slot%25*20;y=256+slot//25*28;need(c in cmap and cmap[c]!='.notdef','CMAP')
        need(protected.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'Prior empty cell')
        need(mapping[c]==struct.pack('<4f3hH',x/511,y/2047,(x+19)/511,(y+24)/2047,0,18,18,c),'New record historical endpoint profile')
        canvas=Image.new('L',(60,84));ImageDraw.Draw(canvas).text((22,33),chr(c),font=font,fill=255)
        bbox=canvas.getbbox();need(bbox is not None,'Empty raster');local=(bbox[0]-20,bbox[1]-28,bbox[2]-20,bbox[3]-28)
        need(0<local[0]<local[2]<20 and 0<local[1]<local[3]<25,'Raster clipping')
        expected=canvas.crop((20,28,40,56));actual=decoded.crop((x,y,x+20,y+28)).getchannel('A');need(actual.getbbox()==local,'Decoded raster bbox')
        aa,bb=expected.tobytes(),actual.tobytes();need(all(bool(a)==bool(b) for a,b in zip(aa,bb)),'Binary ink mask')
        maxloss=max(maxloss,max(abs(a-b) for a,b in zip(aa,bb)));loss_count+=sum(a!=b for a,b in zip(aa,bb))
        box=support(mapping[c]);need(box[0]<=x+local[0] and box[1]<=y+local[1] and box[2]>=x+local[2] and box[3]>=y+local[3],'Actual support clips ink')
        for yy in range(box[1],box[3]):
            for xx in range(box[0],box[2]):
                if not(x<=xx<x+20 and y<=yy<y+28):need(decoded.getpixel((xx,yy))[3]==0,'Foreign neighbor ink')
        per.append(dict(codepoint=c,slot=slot,ink_bbox=list(local),support=list(box),raster_alpha_sha256=sha(aa),decoded_alpha_sha256=sha(bb)))
    glyphs=json.loads(read(OUT/'glyph_map.json'));oldglyphs=json.loads(read(BASE/'glyph_map.json'))
    need(glyphs[:653]==oldglyphs and len(glyphs)==692 and [g['codepoint'] for g in glyphs[653:]]==missing,'Full map inheritance/order')
    for i,g in enumerate(glyphs):
        x=i%25*20;y=256+i//25*28;need(g['slot']==i and g['allocation']==[x,y,20,28] and g['sample']==[x,y,20,25],'Full map geometry')
        need(g['character']==chr(g['codepoint']) and list(decoded.crop((x,y,x+20,y+28)).getchannel('A').getbbox())==g['ink_bbox'],'Full map decoded bbox')
    native=read(OUT/'fe_font_simple.native_texture.bin');oldnative=read(BASE/'fe_font_simple.native_texture.bin');need(native_payload(native,2048)==atlas,'Native payload')
    allowed_header=set(range(4,8))|set(range(16,20))|set(range(106,108))|set(range(112,116))
    need(all(native[i]==oldnative[i] for i in range(116) if i not in allowed_header) and native[-12:]==oldnative[-12:],'Native protected header/extension')
    txd=read(OUT/'fe_font_simple.txd');a,z,_=chunk(txd,0,len(txd),22);need(z==len(txd),'TXD extent')
    c,d,_=chunk(txd,a,z,1);need(d-c==4 and int.from_bytes(txd[c:c+2],'little')==1,'One texture only')
    e,f,_=chunk(txd,d,z,21);need(txd[d:f]==native,'TXD native exact');g,h,_=chunk(txd,f,z,3);need(g==h==z,'TXD no additional payload')
    writes=json.loads(read(OUT/'bc3_expected_writes.json'));need(len(writes)==273,'273 row writers')
    seen=set()
    for w in writes:
        start=w['offset'];stop=start+w['length'];need(w['length']==80 and start%16==0 and 131072<=start<stop<=len(atlas),'Write bounds')
        own=set(range(start,stop));need(not seen&own,'Overlapping writes');seen|=own
        need(sha(template[start:stop])==w['expected_sha256'] and sha(atlas[start:stop])==w['final_sha256'],'Source/output writer hashes')
    need(seen=={j for o in allowed for j in range(o,o+16)},'Exact write ownership')
    need(Image.open(OUT/'atlas_decoded.png').convert('RGBA').tobytes()==raw,'Saved PNG independent decode')
    need(manifest['bc3_loss']['alpha_max_abs_error']==maxloss and manifest['bc3_loss']['alpha_changed_pixels']==loss_count,'Manifest loss')
    for n,h in manifest['payload_hashes'].items():need(sha(read(OUT/n))==h and len(read(OUT/n))==manifest['payload_sizes'][n],'Payload identity')
    need(set(manifest['expected_outputs'])=={p.name for p in OUT.iterdir()},'Asset inventory')
    for p,h in manifest['source_hashes_before_and_after'].items():need(sha(read(ROOT/p))==h,'Post-check source pin')
    return dict(status='PASS_STATIC_ONLY',candidate_manifest_sha256=sha(read(OUT/'manifest.json')),audit_sha256=AUDIT_SHA,primary_catalog=573,SIMPLE_primary=335,biography_profiles=9,biography_units=119,demand_codepoints=723,demand_hangul=690,new_glyphs=39,missing_after=0,records=917,used_cells=692,capacity=1600,free_cells=908,uint16_lookup_checks=65536,independent_full_RGBA_exact=True,inherited_supports_preserved=878,original_records_exact_endpoints=225,inherited_metrics_codes_U_exact=878,inherited_V_exact_halves=878,changed_bc3_blocks=len(changed),allowed_bc3_blocks=len(allowed),row_writes=273,all692_map_cells_nonempty=True,alpha_max_abs_error=maxloss,alpha_changed_pixels=loss_count,per_glyph=per,source_hash_checks=len(manifest['source_hashes_before_and_after']),artifact_sha256={p.name:sha(read(p)) for p in OUT.iterdir()},limits=['Separate algorithmic checker authored by builder worker, not independent human review.','Static-only engineering candidate, not integration, runtime, GPU fit, visual-design or release approval.','Frozen573 scope excludes pending16/58/21 and unresolved13.'])

if __name__=='__main__':
    result=main();target=HERE/'independent_verification.json';data=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if target.exists():need(read(target)==data,'Verification report drift')
    else:
        with target.open('xb') as f:f.write(data)
    print(json.dumps({k:v for k,v in result.items() if k not in ('per_glyph','artifact_sha256')},indent=2))
