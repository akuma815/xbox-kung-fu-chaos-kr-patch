"""Frozen file-only SYSTEM003. Extends SYSTEM002 within its 512x512 geometry.
No old record or cell moves. No game integration, UI, process-state or runtime work.
Inherited records are exact; new UV and sampling use actual W,H dimensions.
"""
import argparse, bisect, hashlib, importlib.util, io, json, math, re, struct, sys
from pathlib import Path
sys.dont_write_bytecode=True
import PIL, PIL._imaging, PIL._imagingft, fontTools
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
from decode_rgba import decode_bc3
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUDIT='work/analysis/ui_font_requirements_016.json'
CAT='workspace/text/reports/draft_worklist_015.json'
FONT=ROOT.parents[1]/'Font/Galmuri11.ttf'
FONT_SHA='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
PROFILES={'system':dict(cw=20,ch=28,sh=28,size=16,metric=26,oldh=256,cols=25,capacity=225,prior_cells=78,prior_records=303,delta=25)}
def need(c,m):
    if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(o):return (json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def checked(p,h):
    b=p.read_bytes();need(sha(b)==h,'Input identity mismatch: '+str(p));return b
def cp(r):return int.from_bytes(r[22:24],'little')
def records(b):
    need(len(b)>=28,'Truncated ABC');n=int.from_bytes(b[24:28],'little')
    need(1<=n<=65536 and len(b)==28+24*n,'ABC extent')
    rs=[b[i:i+24] for i in range(28,len(b),24)];codes=[cp(r) for r in rs[1:]]
    need(codes==sorted(set(codes)),'ABC ordering/duplicates');return rs
def lookup(rs,c):
    lo,hi=1,len(rs)-1
    while lo<=hi:
        m=(lo+hi)//2;k=cp(rs[m])
        if k==c:return rs[m]
        if c<k:hi=m-1
        else:lo=m+1
    raise ValueError('Missing required glyph U+%04X; fallback forbidden'%c)
def support(r):
    u,v,U,V=struct.unpack_from('<4f',r)
    need(all(math.isfinite(x) and 0<=x<=1 for x in (u,v,U,V)) and u<U and v<V,'UV bounds')
    return max(0,math.floor(u*512-.5)),max(0,math.floor(v*512-.5)),min(512,math.floor(U*512-.5)+2),min(512,math.floor(V*512-.5)+2)
def rep(o):
    codes=[int(x[2:],16) for x in o['codepoints']]
    need(codes==sorted(set(codes)) and ''.join(map(chr,codes))==o['characters'] and len(codes)==o['count'],'Repertoire mismatch')
    need(all(32<=c<=65535 and not 0xd800<=c<=0xdfff for c in codes),'Unsupported demanded code');return set(codes)
def rendered(text):
    p=re.match(r'^<0\.[789]>',text);body=text[p.end():] if p else text
    need(not re.search(r'[<>{}\r\n]',body),'Unproved control grammar')
    commands=re.findall(r'\\.',body)
    need(all(c in ['\\n']+['\\'+c for c in 'hfarsjtgbx'] for c in commands) and body.count('\\')==len(commands),'Unproved command')
    return set(map(ord,re.sub(r'\\.','',body)))
def guard(pins):
    for p,h in pins.items():checked(ROOT/p,h)
def frozen():
    d=json.loads((HERE/'code_freeze.json').read_bytes());need(d['status']=='FROZEN_BEFORE_FINAL_OUTPUTS','Unfrozen code')
    for p,h in d['files'].items():checked(HERE/p,h)
    return d
def chunks(b,a,z):
    out=[]
    while a<z:
        need(a+12<=z,'Chunk header');k,n,v=struct.unpack_from('<3I',b,a);end=a+12+n
        need(end<=z,'Chunk overflow');out.append((k,a,end,v));a=end
    need(a==z,'Chunk extent');return out
def native(b,f):
    top=chunks(b,0,len(b));need(len(top)==1 and top[0][0]==21,'Native root')
    kids=chunks(b,12,len(b));need([k[0] for k in kids]==[1,3] and kids[-1][2]-kids[-1][1]==12,'Native children')
    need(struct.unpack_from('<I',b,24)[0]==5 and b[32:64].split(b'\0')[0]==('fe_font_'+f).encode(),'Native identity')
    need(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,512,32,1,4,15,262144),'Native header')
    need(len(b)==262272 and kids[0][2]==len(b)-12,'Native extent');return b[116:-12]
def slot_xy(p,s):
    need(type(s) is int and 0<=s<p['capacity'],'Cell capacity overflow')
    return s%p['cols']*p['cw'],p['oldh']+s//p['cols']*p['ch']
def allocate(p,old):
    """Append only to whole cells disjoint from every inherited sample support.
    An empty alpha gutter may still carry sampled RGB. Reserving its whole cell
    avoids a compressor special case and preserves all four channels exactly.
    """
    boxes=[support(r) for r in old];available=[];reserved=[]
    for slot in range(p['prior_cells'],p['capacity']):
        x,y=slot_xy(p,slot);box=(x,y,x+p['cw'],y+p['ch'])
        hits=[dict(codepoint=cp(r),support=list(z)) for r,z in zip(old,boxes) if box[0]<z[2] and z[0]<box[2] and box[1]<z[3] and z[1]<box[3]]
        if hits:reserved.append(dict(slot=slot,allocation=list(box),inherited_supports=hits))
        else:available.append(slot)
    need(len(available)>=p['delta'],'Safe append capacity overflow')
    return available[:p['delta']],reserved,len(available)-p['delta']
def raster(font,c,cmap,p):
    need(c in cmap and cmap[c]!='.notdef','Missing CMAP U+%04X'%c)
    w,h=p['cw'],p['ch'];canvas=Image.new('RGBA',(3*w,3*h),(255,255,255,0))
    ImageDraw.Draw(canvas).text((w+2,h+5),chr(c),font=font,fill='white');box=canvas.getchannel('A').getbbox()
    need(box is not None,'Empty glyph');box=[box[0]-w,box[1]-h,box[2]-w,box[3]-h]
    need(0<box[0]<box[2]<w and 0<box[1]<box[3]<p['sh'],'Clipped raster')
    return canvas.crop((w,h,2*w,2*h)),box
def encode_bc3(im):
    b=io.BytesIO();im.save(b,format='DDS',pixel_format='DXT5');raw=b.getvalue()
    need(raw[:4]==b'DDS ' and raw[84:88]==b'DXT5' and len(raw)==128+im.width*im.height,'BC3 encoding');return raw[128:]
def writers(src,p,slot,tile,c):
    x,y=slot_xy(p,slot);w,h=p['cw'],p['ch'];need(len(tile)==w*h and x%4==y%4==0,'Cell alignment')
    span=w//4*16
    return [dict(offset=(y//4+k)*2048+x//4*16,length=span,slot=slot,codepoint=c,expected_sha256=sha(src[(y//4+k)*2048+x//4*16:(y//4+k)*2048+x//4*16+span]),data=tile[k*span:(k+1)*span]) for k in range(h//4)]
def apply_writes(src,ws,p,slots):
    need(len(slots)==p['delta'] and len(set(slots))==len(slots) and all(p['prior_cells']<=s<p['capacity'] for s in slots),'Unsafe planned slot set')
    allowed={((slot_xy(p,s)[1]//4+k)*128+slot_xy(p,s)[0]//4)*16 for s in slots for k in range(p['ch']//4)}
    need(len(ws)==p['delta']*(p['ch']//4),'Missing/extra cell writers')
    end=0;out=bytearray(src)
    for w in sorted(ws,key=lambda w:w['offset']):
        o,n=w['offset'],w['length'];need(o in allowed and o>=end and n==p['cw']//4*16 and len(w['data'])==n,'Protected/overlap/invalid writer')
        need(sha(src[o:o+n])==w['expected_sha256'],'Writer source mismatch');out[o:o+n]=w['data'];end=o+n
    need(len({w['offset'] for w in ws})==len(allowed),'Incomplete writer ownership');return bytes(out)
def png(im):
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def load_demand(binding,audit,catalog):
    need(audit['audit_id']=='ui_font_requirements_016' and audit['unique_draft_count']==1017,'Audit scope')
    need(audit['human_approval_count']==0 and not any(audit[k] for k in ('runtime_verified','font_changed','iso_changed')),'Audit policy')
    need(audit['catalog_path']==CAT and audit['catalog_sha256']==binding['pins'][CAT],'Catalog binding')
    cat={e['id']:e for e in catalog['records']};need(len(cat)==len(catalog['records'])==1017,'Catalog population')
    selected=[e for e in audit['entries'] if 'FONT_SYSTEM' in e['required_font_families']]
    summary=audit['per_font_requirements']['FONT_SYSTEM'];need(len(selected)==summary['primary_record_count']==16,'SYSTEM routes')
    demand=set()
    for e in selected:
        c=cat[e['id']];need(e['wording_id']==c['wording_id'] and e['draft_text']==c['draft_text'] and e['text_sha256']==c['draft_text_utf8_sha256'],'Exact catalog wording')
        need(sha(e['draft_text'].encode())==c['draft_text_utf8_sha256'],'Text digest')
        chars=rendered(e['draft_text']);need(chars==rep(e['rendered_glyph_repertoire']),'Rendered repertoire')
        demand|=chars
    need(demand==rep(summary['demand']) and {e['wording_id'] for e in selected}==set(summary['wording_ids']),'Exact SYSTEM demand')
    return demand,selected

def safe_slots(rs,occupied):
    p=PROFILES['system'];boxes=[support(r) for r in rs];safe=[];reserved=[]
    for s in range(225):
        if s in occupied:continue
        x,y=slot_xy(p,s);box=(x,y,x+20,y+28)
        hits=[i for i,z in enumerate(boxes) if box[0]<z[2] and z[0]<box[2] and box[1]<z[3] and z[1]<box[3]]
        (reserved if hits else safe).append(s)
    return safe,reserved

def build_data():
    freeze=frozen();binding=json.loads((HERE/'input_binding.json').read_bytes());pins=binding['pins'];guard(pins)
    p=PROFILES['system'];base=ROOT/binding['base'];audit=json.loads((ROOT/AUDIT).read_bytes());cat=json.loads((ROOT/CAT).read_bytes())
    demand,selected=load_demand(binding,audit,cat)
    oldabc=(base/'fe_font_system.abc').read_bytes();old=records(oldabc);oldcodes={cp(r) for r in old[1:]}
    need(len(old)==303 and struct.unpack_from('<3I',oldabc,4)==(26,512,512),'Prior geometry/records')
    missing=sorted(demand-oldcodes);need(missing==binding['new_codepoints'] and len(missing)==25 and set(missing)==rep(audit['per_font_requirements']['FONT_SYSTEM']['missing']),'Exact missing25')
    originalabc=(ROOT/'extracted/jam/global_en/fe_font_system.abc').read_bytes();original=records(originalabc);need(len(original)==225,'Original225')
    baseline={cp(r):r for r in old[1:]}
    for i,r in enumerate(original):
        q=old[0] if i==0 else baseline[cp(r)]
        need(r[16:]==q[16:],'Original metrics/code changed')
        a=struct.unpack_from('<4f',r);z=struct.unpack_from('<4f',q)
        need([a[0]*512,a[1]*256,a[2]*512,a[3]*256]==[v*512 for v in z],'Original sampling coordinates changed')
    oldmap=json.loads((base/'glyph_map.json').read_bytes());need(len(oldmap)==78,'Prior78')
    safe,reserved=safe_slots(old,set(range(78)));need(safe==list(range(103,225)) and reserved==list(range(78,103)),'Guarded source capacity')
    slots=safe[:25];need(slots==binding['new_slots'],'Frozen placement')
    src=(base/'atlas.bc3').read_bytes();oldnative=(base/'fe_font_system.native_texture.bin').read_bytes();need(native(oldnative,'system')==src,'Native payload')
    before=Image.frombytes('RGBA',(512,512),src,'bcn',3);need(before.tobytes()==decode_bc3(src,512,512),'Independent source RGBA algorithm')
    fontbytes=checked(FONT,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap();license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
    need('Open Font License' in license_text,'Font license');font=ImageFont.truetype(io.BytesIO(fontbytes),16)
    new=[];newmap=[];ws=[];rasters={}
    for c,s in zip(missing,slots):
        x,y=slot_xy(p,s);tile,box=raster(font,c,cmap,p);need(before.crop((x,y,x+20,y+28)).getchannel('A').getbbox() is None,'Cell not empty')
        encoded=encode_bc3(tile);need(encoded==encode_bc3(tile),'Encoder determinism');rasters[c]=tile
        # New endpoints use actual texture dimensions. Inherited endpoints stay byte-exact.
        new.append(struct.pack('<4f3hH',x/512,y/512,(x+19)/512,(y+27)/512,0,18,18,c))
        newmap.append(dict(codepoint=c,character=chr(c),slot=s,allocation=[x,y,20,28],sample=[x,y,20,28],ink_bbox=box,cmap_glyph=cmap[c],raster_rgba_sha256=sha(tile.tobytes())))
        ws.extend(writers(src,p,s,encoded,c))
    pixels=apply_writes(src,ws,p,slots);image=Image.frombytes('RGBA',(512,512),pixels,'bcn',3);raw=decode_bc3(pixels,512,512);need(raw==image.tobytes(),'Independent final RGBA algorithm')
    final=[old[0]]+sorted(old[1:]+new,key=cp);mapping={cp(r):r for r in final[1:]};need(len(mapping)==327,'Missing/extra/duplicate final records')
    preserved=[]
    for i,r in enumerate(old):
        q=final[0] if i==0 else mapping[cp(r)];box=support(r);need(q==r and before.crop(box).tobytes()==image.crop(box).tobytes(),'Old full RGBA/metrics/UV changed')
        preserved.append(dict(record_index=i,codepoint=cp(r),record_hex=r.hex(),support=list(box),rgba_sha256=sha(image.crop(box).tobytes())))
    checks=[]
    for g in newmap:
        c=g['codepoint'];x,y,w,h=g['allocation'];decoded=image.crop((x,y,x+w,y+h));original=rasters[c];a=decoded.getchannel('A').tobytes();b=original.getchannel('A').tobytes()
        need(all(bool(m)==bool(n) for m,n in zip(a,b)),'BC3 mask mismatch');need(list(decoded.getchannel('A').getbbox())==g['ink_bbox'],'Ink bounds changed')
        box=support(mapping[c]);ink=g['ink_bbox'];need(box[0]<=x+ink[0] and box[1]<=y+ink[1] and box[2]>=x+ink[2] and box[3]>=y+ink[3],'Support clips ink')
        for yy in range(box[1],box[3]):
            for xx in range(box[0],box[2]):
                if not(x<=xx<x+w and y<=yy<y+h):need(image.getpixel((xx,yy))[3]==0,'Foreign ink')
        checks.append(dict(codepoint=c,slot=g['slot'],alpha_max_abs_error=max(abs(m-n) for m,n in zip(a,b)),alpha_changed_pixels=sum(m!=n for m,n in zip(a,b)),binary_coverage_equal=True,decoded_rgba_sha256=sha(decoded.tobytes()),raster_rgba_sha256=sha(original.tobytes()),support=list(box),actual_endpoints=[v*512 for v in struct.unpack_from('<4f',mapping[c])]))
    for c in range(65536):
        try:got=lookup(final,c)
        except ValueError:got=final[0]
        need(got==mapping.get(c,final[0]),'Exhaustive lookup')
    for c in demand:lookup(final,c)
    post_safe,post_guard=safe_slots(final,set(range(78))|set(slots))
    header=bytearray(oldabc[:28]);struct.pack_into('<H',header,22,max(mapping));struct.pack_into('<I',header,24,len(final));abc=bytes(header)+b''.join(final)
    need(records(abc)==final and abc[:22]==oldabc[:22],'ABC serialization')
    nat=oldnative[:116]+pixels+oldnative[-12:];need(native(nat,'system')==pixels,'Native serialization')
    chart=Image.new('RGB',(1000,344),(239,239,239));draw=ImageDraw.Draw(chart);draw.text((12,12),'SYSTEM003 / 25 added glyphs / decoded BC3 / STATIC ONLY',fill=(120,25,25));draw.text((12,34),'Audit016 / catalog015. No gameplay, layout or design approval.',fill=(40,40,40))
    for i,g in enumerate(newmap):
        x=i%10*100+12;y=70+i//10*88;ax,ay,w,h=g['allocation'];mask=image.crop((ax,ay,ax+w,ay+h)).getchannel('A').resize((w*2,h*2),Image.Resampling.NEAREST);chart.paste((20,20,20),(x,y),mask);draw.text((x,y+60),'U+%04X'%g['codepoint'],fill=(30,30,30))
    assets={'fe_font_system.abc':abc,'fe_font_system.native_texture.bin':nat,'atlas.bc3':pixels,'atlas.rgba':raw,'atlas_decoded.png':png(image),'glyph_map.json':js(oldmap+newmap),'new_glyphs_STATIC_NOT_RUNTIME.png':png(chart),'inherited_sampling_preservation.json':js(preserved),'raster_decode_checks.json':js(checks),'bc3_expected_writes.json':js([{k:v for k,v in w.items() if k!='data'}|{'final_sha256':sha(w['data'])} for w in ws])}
    guard(pins);checked(FONT,FONT_SHA);frozen()
    report=dict(candidate_id='system_expanded_candidate_003',status='STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',runtime_verified=False,human_approval=False,design_approval=False,selected_for_game_build=False,distribution_eligible=False,audit_path=AUDIT,audit_sha256=pins[AUDIT],catalog_path=CAT,catalog_sha256=pins[CAT],source_hashes=pins,code_freeze=freeze,
      scope=dict(catalog_primary_records=1017,family_primary_records=len(selected),wording_ids=[e['wording_id'] for e in selected],whole_game_coverage=False),
      coverage=dict(new_codepoints=missing,new_characters=''.join(map(chr,missing)),missing_before=25,missing_after=0,total_records=len(final),demand_codepoints=len(demand),uint16_lookup_checks=65536),
      profile=dict(atlas=[512,512],allocation_cell=[20,28],metric_height=26,font_size=16,draw_origin=[2,5],new_metrics=[0,18,18],new_uv='x/512,y/512,(x+19)/512,(y+27)/512; inherited UV bytes unchanged',sampling='W*U,H*V half-texel linear support; no W-1/H-1 sampling',capacity=225,prior_cells=78,used_cells=103,unoccupied_cells=122,safe_before=122,prior_guard_slots=reserved,new_slots=slots,safe_future_slots=post_safe,safe_future_count=len(post_safe),future_guard_slots=post_guard,future_guard_count=len(post_guard)),
      preservation=dict(old_record_bytes_exact=303,old_full_RGBA_supports_exact=303,old_map_objects_exact=78,non_target_bc3_bytes_preserved=True,old_native_header_tail_exact=True,original225_records_included=True),
      bc3_loss=dict(alpha_max_abs_error=max(e['alpha_max_abs_error'] for e in checks),alpha_changed_pixels=sum(e['alpha_changed_pixels'] for e in checks),binary_masks_equal=25),
      memory=dict(bc3_bytes=len(pixels),native_bytes=len(nat),abc_bytes=len(abc),abc_delta=600,bc3_delta=0,offline_rgba_bytes=len(raw),runtime_memory_verified=False),font=dict(sha256=FONT_SHA,license='SIL OFL1.1',license_metadata=license_text),dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__),
      limits=['No full dictionary/JAM/ISO integration or runtime verification.','Static glyph supply only for frozen SYSTEM routes; style, readability, layout, runtime memory and rendering remain unverified.','Independent decoding algorithm in builder is not independent acceptance.'],payload_hashes={n:sha(v) for n,v in assets.items()},expected_outputs=sorted([*assets,'manifest.json']))
    assets['manifest.json']=js(report);return assets,report

def write_outputs(out,assets):
    out=out.resolve();need(out.is_relative_to(HERE) and out!=HERE,'Output escape')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in assets),'Unsafe output path')
    if out.exists():raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for n,b in assets.items():
        with (out/n).open('xb') as f:f.write(b)
        need((out/n).read_bytes()==b,'Final-write readback')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check-existing',action='store_true');args=ap.parse_args();out=HERE/'assets'
    if not args.check_existing and out.exists():raise FileExistsError('Final assets already exist')
    assets,r=build_data()
    if args.check_existing:
        need({p.name for p in out.iterdir()}==set(assets),'Unexpected inventory')
        for n,b in assets.items():need((out/n).read_bytes()==b,'Byte reproduction mismatch: '+n)
        print('PASS: all candidate outputs reproduce byte-for-byte.')
    else:write_outputs(out,assets);print(json.dumps(r['coverage'],ensure_ascii=True))
if __name__=='__main__':main()
