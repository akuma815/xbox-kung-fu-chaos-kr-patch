"""Frozen file-only candidate005. Extends004 in place within its 512x2048 geometry.
No old record or cell moves. No game integration, UI, process-state or runtime work.
Historical endpoint-denominator storage is retained; sampling always uses W*U,H*V.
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
PROFILES=json.loads((HERE/'profiles.json').read_bytes())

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
    return max(0,math.floor(u*512-.5)),max(0,math.floor(v*2048-.5)),min(512,math.floor(U*512-.5)+2),min(2048,math.floor(V*2048-.5)+2)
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
    need(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,2048,32,1,4,15,1048576),'Native header')
    need(len(b)==1048704 and kids[0][2]==len(b)-12,'Native extent');return b[116:-12]
def slot_xy(p,s):
    need(type(s) is int and 0<=s<p['capacity'],'Cell capacity overflow')
    return s%p['cols']*p['cw'],p['oldh']+s//p['cols']*p['ch']
def allocate(p,old):
    """Append only to whole cells disjoint from every inherited sample support.
    An empty alpha gutter may still carry sampled RGB. Reserving its whole cell
    avoids a compressor special case and preserves all four channels exactly.
    """
    boxes=[support(r) for r in old];available=[];reserved=[]
    for slot in range(p['capacity']):
        if slot in p['prior_slots']:continue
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
    need(len(slots)==p['delta'] and len(set(slots))==len(slots) and all(0<=s<p['capacity'] and s not in p['prior_slots'] and s not in p['protected_slots'] for s in slots),'Unsafe planned slot set')
    allowed={((slot_xy(p,s)[1]//4+k)*128+slot_xy(p,s)[0]//4)*16 for s in slots for k in range(p['ch']//4)}
    need(len(ws)==p['delta']*(p['ch']//4),'Missing/extra cell writers')
    end=0;out=bytearray(src)
    for w in sorted(ws,key=lambda w:w['offset']):
        o,n=w['offset'],w['length'];need(o in allowed and o>=end and n==p['cw']//4*16 and len(w['data'])==n,'Protected/overlap/invalid writer')
        need(sha(src[o:o+n])==w['expected_sha256'],'Writer source mismatch');out[o:o+n]=w['data'];end=o+n
    need(len({w['offset'] for w in ws})==len(allowed),'Incomplete writer ownership');return bytes(out)
def png(im):
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def load_demand(binding,audit,catalog,f):
    need((audit['audit_id'],audit['unique_draft_count'],audit['known_consumer_draft_count'],audit['unresolved_consumer_draft_count'])==tuple(binding['audit_scope']),'Audit scope')
    need(audit['human_approval_count']==0 and not audit['runtime_verified'] and not audit['font_changed'] and not audit['iso_changed'],'Audit policy')
    need(audit['catalog_path']==CAT and audit['catalog_sha256']==binding['pins'][CAT],'Catalog binding')
    need(len(catalog['records'])==catalog['authored_unique_primary_records']==binding['audit_scope'][1] and catalog['human_approved_records']==0,'Catalog population/policy')
    cat={e['id']:e for e in catalog['records']};family='FONT_'+f.upper();selected=[e for e in audit['entries'] if family in e['required_font_families']]
    need(len(audit['entries'])==binding['audit_scope'][1] and len(cat)==binding['audit_scope'][1],'Entry population');primary=set()
    for e in selected:
        c=cat[e['id']];need(e['wording_id']==c['wording_id'] and e['draft_text']==c['draft_text'] and e['text_sha256']==c['draft_text_utf8_sha256'],'Wording binding')
        need(sha(e['draft_text'].encode())==c['draft_text_utf8_sha256'] and not e['human_approved'],'Wording digest/policy')
        r=rendered(e['draft_text']);need(r==rep(e['rendered_glyph_repertoire']),'Re-derived rendered glyph demand');primary|=r
    summary=audit['per_font_requirements'][family]
    need(len(selected)==PROFILES[f]['primary']==summary['primary_record_count'] and primary==rep(summary['demand']),'Family scope')
    need({e['id'] for e in selected}==set(summary['ids']),'Wording membership')
    bios=set();bio_sources={};bio_units=0
    if f=='simple':
        for e in audit['biography_units']:
            need(e['required_font_families']==['FONT_SIMPLE'] and not e['human_approved'] and not e['selected_for_build'] and not e['runtime_verified'],'Biography policy')
            d=json.loads(checked(ROOT/e['draft_path'],e['draft_sha256']));texts=[x['draft_prose'] for x in d['entries']]
            need(e['draft_prose'] in texts and set(map(ord,e['draft_prose']))==rep(e['rendered_glyph_repertoire']),'Biography exact prose')
            bios.update(map(ord,e['draft_prose']));bio_sources[e['draft_path']]=e['draft_sha256'];bio_units+=1
        need(len(bio_sources)==9 and bio_units==119 and len(bios)==485,'Biography denominator')
        need(primary|bios==rep(audit['combined_SIMPLE']['deduplicated_union']),'Combined SIMPLE demand')
        need(audit['combined_SIMPLE']['biography_missing']['count']==0,'Biographies add no004 missing demand')
        need(set(map(ord,audit['runtime_insertion_repertoire']['numeric_characters']))<=primary,'Decimal runtime repertoire')
    need(len(primary|bios)==PROFILES[f]['primary_bios_demand'] and sum(0xac00<=c<=0xd7a3 for c in primary|bios)==PROFILES[f]['primary_bios_hangul'],'Demand exact totals')
    credits_path='work/credits_package_001/draft.json'
    credits_doc=json.loads(checked(ROOT/credits_path,binding['pins'][credits_path]))
    need(len(credits_doc['entries'])==80 and credits_doc['human_approval'] is False and credits_doc['selected_for_build'] is False,'Credits population/policy')
    cr={e['id']:e for e in credits_doc['entries']};credits=set()
    rows=audit['credits']['per_font_requirements'][family]['row_bindings']
    need(len(rows)==(79 if f=='simple' else 1) and len({e['id'] for e in rows})==len(rows),'Credits family population')
    for e in rows:
        r=cr[e['id']];need(r['human_approval'] is False and r['selected_for_build'] is False,'Credits row policy');need(e['line']==r['line'] and e['draft_text']==r['draft_text'] and e['required_font_families']==[family],'Credits exact family binding')
        match=re.match(r'^\{t[0-9]+\}',r['draft_text']);need(match is not None,'Credits leading style')
        body=r['draft_text'][match.end():];need(body==e['rendered_body'] and not re.search(r'[{}\r\n]',body),'Credits rendered body')
        credits.update(map(ord,body))
    need(sorted(credits)==binding['credits_codepoints'],'Credits repertoire binding')
    return primary,bios,selected,bio_sources,credits
def build_data():
    freeze=frozen();binding=json.loads((HERE/'input_binding.json').read_bytes());f=binding['family'];p=PROFILES[f];pins=binding['pins']
    need('README.md' not in pins and 'docs/STATUS.md' not in pins,'Administrative files cannot be live build inputs');guard(pins)
    audit=json.loads(checked(ROOT/AUDIT,pins[AUDIT]));cat=json.loads(checked(ROOT/CAT,pins[CAT]));base=ROOT/binding['base']
    primary,bio,selected,bio_sources,credits=load_demand(binding,audit,cat,f);demand=primary|bio|credits
    prior=json.loads(checked(base/'manifest.json',pins[(base/'manifest.json').relative_to(ROOT).as_posix()]))
    blobs={n:checked(base/n,h) for n,h in prior['payload_hashes'].items()}
    oldabc=blobs[f'fe_font_{f}.abc'];old=records(oldabc);oldcodes={cp(r) for r in old[1:]};missing=sorted(demand-oldcodes)
    need(len(demand)==p['demand'] and sum(0xac00<=c<=0xd7a3 for c in demand)==p['hangul'],'Combined demand totals')
    need(len(old)==p['prior_records'] and len(missing)==p['delta'] and missing==binding['new_codepoints'] and all(0xac00<=c<=0xd7a3 for c in missing),'Exact additions')
    need(set(missing)==rep(audit['credits']['per_font_requirements']['FONT_'+f.upper()]['proposed_combined_missing']),'Audit combined missing identity')
    need(struct.unpack_from('<3I',oldabc,4)==(p['metric'],512,2048),'ABC source geometry')
    oldmap=json.loads(blobs['glyph_map.json']);need(len(oldmap)==p['prior_cells'],'Prior cells')
    slots,reserved,safe_free=allocate(p,old)
    need(slots==binding['new_slots'] and reserved==binding['reserved_guard_cells'],'Guarded allocation binding')
    need([g['slot'] for g in reserved]==p['protected_slots'],'Protected-slot binding')
    src=blobs['atlas.bc3'];need(src==native(blobs[f'fe_font_{f}.native_texture.bin'],f),'Prior native payload')
    before=Image.frombytes('RGBA',(512,2048),src,'bcn',3);need(before.tobytes()==decode_bc3(src,512,2048),'Complete inherited RGBA decoding')
    fontbytes=checked(FONT,FONT_SHA)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap=tt.getBestCmap();versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
        license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3))
    need('Open Font License' in license_text,'Font rights metadata');font=ImageFont.truetype(io.BytesIO(fontbytes),p['size'])
    new=[];ws=[];newmap=[];rasters={}
    for i,c in enumerate(missing):
        slot=slots[i];x,y=slot_xy(p,slot);w,h=p['cw'],p['ch']
        need(before.crop((x,y,x+w,y+h)).getchannel('A').getbbox() is None,'Append cell not empty')
        tile,box=raster(font,c,cmap,p);again,_=raster(font,c,cmap,p);need(tile.tobytes()==again.tobytes(),'Raster nondeterminism')
        encoded=encode_bc3(tile);need(encoded==encode_bc3(tile),'Encoder nondeterminism');rasters[c]=tile
        # Stored endpoint-denominator construction. Actual sample positions are
        # 512*U and 2048*V and are independently checked below.
        new.append(struct.pack('<4f3hH',x/511,y/2047,(x+w-1)/511,(y+p['sh']-1)/2047,0,w-2,w-2,c))
        newmap.append(dict(codepoint=c,character=chr(c),allocation=[x,y,w,h],sample=[x,y,w,p['sh']],ink_bbox=box,slot=slot,provenance='frozen_audit016_catalog015_1017_plus_bios119_and_separate_credits80',cmap_glyph=cmap[c]))
        ws.extend(writers(src,p,slot,encoded,c))
    pixels=apply_writes(src,ws,p,slots);image=Image.frombytes('RGBA',(512,2048),pixels,'bcn',3)
    fullraw=decode_bc3(pixels,512,2048);need(image.tobytes()==fullraw,'Complete final RGBA decoding')
    final=[old[0]]+sorted(old[1:]+new,key=cp);mapping={cp(r):r for r in final[1:]}
    need(final[0]==old[0] and [r for r in final[1:] if cp(r) in oldcodes]==old[1:],'Inherited record bytes/order changed')
    preserved=[]
    for i,r in enumerate(old):
        q=final[0] if i==0 else mapping[cp(r)];box=support(r)
        need(q==r and before.crop(box).tobytes()==image.crop(box).tobytes(),'Inherited sampling support changed')
        preserved.append(dict(inherited_record=i,codepoint=cp(r),abc_hex=r.hex(),support=list(box),rgba_sha256=sha(image.crop(box).tobytes())))
    checks=[];inventory=[]
    allmap=oldmap+newmap
    for i,g in enumerate(allmap):
        slot=g['slot']
        x,y=slot_xy(p,slot);w,h=p['cw'],p['ch'];c=g['codepoint']
        need(g['slot']==slot and g['allocation']==[x,y,w,h] and g['sample']==[x,y,w,p['sh']] and g['character']==chr(c),'Full glyph allocation inventory')
        tile=image.crop((x,y,x+w,y+h));box=tile.getchannel('A').getbbox();need(box is not None and list(box)==g['ink_bbox'],'Full glyph inventory ink')
        inventory.append(dict(codepoint=c,slot=slot,allocation=g['allocation'],ink_bbox=list(box),rgba_sha256=sha(tile.tobytes()),inherited=i<p['prior_cells']))
    for g in newmap:
        c=g['codepoint'];x,y,w,h=g['allocation'];a=image.crop((x,y,x+w,y+h)).getchannel('A').tobytes();b=rasters[c].getchannel('A').tobytes()
        need(all(bool(m)==bool(n) for m,n in zip(a,b)),'BC3 ink mask changed');box=support(mapping[c]);ink=g['ink_bbox']
        need(box[0]<=x+ink[0] and box[1]<=y+ink[1] and box[2]>=x+ink[2] and box[3]>=y+ink[3],'Actual support clips ink')
        for yy in range(box[1],box[3]):
            for xx in range(box[0],box[2]):
                if not(x<=xx<x+w and y<=yy<y+h):need(image.getpixel((xx,yy))[3]==0,'Actual support includes neighboring ink')
        need(max(abs(m-n) for m,n in zip(a,b))<=64,'BC3 alpha error exceeds explicit64 threshold')
        checks.append(dict(source_raster_RGBA_sha256=sha(rasters[c].tobytes()),codepoint=c,slot=g['slot'],raster_alpha_sha256=sha(b),decoded_alpha_sha256=sha(a),alpha_max_abs_error=max(abs(m-n) for m,n in zip(a,b)),alpha_changed_pixels=sum(m!=n for m,n in zip(a,b)),binary_ink_mask_equal=True,actual_texel_endpoints=[v*d for v,d in zip(struct.unpack_from('<4f',mapping[c]),[512,2048,512,2048])],linear_support=list(box),foreign_ink=False))
    for c in demand:lookup(final,c)
    for c in range(65536):
        try:got=lookup(final,c)
        except ValueError:got=final[0]
        need(got==mapping.get(c,final[0]),'Exhaustive lookup mismatch')
    header=bytearray(oldabc[:28]);struct.pack_into('<H',header,22,max(mapping));struct.pack_into('<I',header,24,len(final));abc=bytes(header)+b''.join(final)
    need(records(abc)==final and abc[:22]==oldabc[:22],'ABC unplanned header change')
    nativeout=blobs[f'fe_font_{f}.native_texture.bin'][:116]+pixels+blobs[f'fe_font_{f}.native_texture.bin'][-12:];need(native(nativeout,f)==pixels,'Native serialization')
    oldtxd=blobs[f'fe_font_{f}.txd'];parts=chunks(oldtxd,12,len(oldtxd));need([k[0] for k in parts]==[1,21,3] and int.from_bytes(oldtxd[24:26],'little')==1,'One-texture dictionary')
    _,a,z,_=parts[1];need(oldtxd[a:z]==blobs[f'fe_font_{f}.native_texture.bin'],'Prior standalone native')
    txd=oldtxd[:a]+nativeout+oldtxd[z:];need(len(txd)==len(oldtxd) and chunks(txd,0,len(txd))[0][0]==22,'Standalone TXD serialization')
    chart=Image.new('RGB',(1000,80+math.ceil(len(newmap)/10)*88),(239,239,239));draw=ImageDraw.Draw(chart)
    draw.text((12,12),f'{f.upper()}005: {len(newmap)} NEW GLYPHS / DECODED BC3 / STATIC ONLY',fill=(120,25,25));draw.text((12,34),'Catalog013 / audit016. Not a gameplay, layout, readability or design approval.',fill=(40,40,40))
    for i,g in enumerate(newmap):
        x=i%10*100+12;y=80+i//10*88;ax,ay,w,h=g['allocation'];mask=image.crop((ax,ay,ax+w,ay+h)).getchannel('A').resize((w*2,h*2),Image.Resampling.NEAREST)
        chart.paste((20,20,20),(x,y),mask);draw.text((x,y+73),'U+%04X'%g['codepoint'],fill=(30,30,30))
    future_p=dict(p,prior_slots=[g['slot'] for g in allmap],delta=0)
    _,future_reserved,future_safe=allocate(future_p,final)
    assets={f'fe_font_{f}.abc':abc,f'fe_font_{f}.native_texture.bin':nativeout,f'fe_font_{f}.txd':txd,'atlas.bc3':pixels,'atlas_decoded.rgba':fullraw,'atlas_decoded.png':png(image),'glyph_map.json':js(allmap),'complete_glyph_inventory.json':js(inventory),'raster_decode_checks.json':js(checks),'inherited_sampling_preservation.json':js(preserved),'new_glyphs_STATIC_NOT_RUNTIME.png':png(chart),'new_source_rasters.rgba':b''.join(rasters[c].tobytes() for c in missing),'bc3_expected_writes.json':js([{k:v for k,v in w.items() if k!='data'}|{'final_sha256':sha(w['data'])} for w in ws])}
    guard(pins);checked(FONT,FONT_SHA);frozen()
    report=dict(schema_version=1,candidate_id=f+'_expanded_candidate_005',status='STATIC_ONLY_UNAPPROVED_DEVELOPMENT_FONT_CANDIDATE',runtime_verified=False,human_approval=False,design_approval=False,selected_for_game_build=False,distribution_eligible=False,
        audit_path=AUDIT,audit_sha256=pins[AUDIT],catalog_path=CAT,catalog_sha256=pins[CAT],base_candidate=binding['base'],base_manifest_sha256=pins[binding['base']+'/manifest.json'],
        scope=dict(catalog_primary_records=binding['audit_scope'][1],statically_joined_primary_records=binding['audit_scope'][2],unresolved_primary_records=binding['audit_scope'][3],supplementary_credits_rows=80,family_supplementary_credits_rows=79 if f=='simple' else 1,credits_outside_primary_denominator=True,family_primary_records=len(selected),biography_profiles=len(bio_sources),biography_units=119 if f=='simple' else 0,biographies_outside_primary_denominator=True,conditional_routes_remain_conditional=True,unknown_family_allocation=False,whole_game_coverage=False),
        coverage=dict(primary_codepoints=len(primary),biography_codepoints=len(bio),supplementary_credits_codepoints=len(credits),union_codepoints=len(demand),union_hangul=sum(0xac00<=c<=0xd7a3 for c in demand),missing_before=len(missing),missing_after=0,new_codepoints=missing,total_records=len(final),mapped_codepoints=len(final)-1,uint16_lookup_checks=65536,fallback_for_demand=False),
        profile=dict(atlas=[512,2048],allocation_cell=[p['cw'],p['ch']],sample=[p['cw'],p['sh']],metric_height=p['metric'],metrics=[0,p['cw']-2,p['cw']-2],font_size=p['size'],draw_origin=[2,5],capacity=p['capacity'],inherited_cells=p['prior_cells'],used_cells=len(allmap),unoccupied_cells=p['capacity']-len(allmap),reserved_guard_cells=reserved,guard_cell_count=len(reserved),unused_pool_against_prior_support=safe_free,safely_appendable_free_cells=future_safe,future_reserved_guard_cells=future_reserved,new_slot_ids=slots,new_slot_range=[slots[0],slots[-1]],last_allocation=allmap[-1]['allocation'],inherited_uv='All prior004 ABC record bytes retained exactly, including mixed historical endpoint conventions. No V scaling because geometry is unchanged.',new_uv=f"Historical endpoint-denominator storage x/511,y/2047,(x+{p['cw']-1})/511,(y+{p['sh']-1})/2047. This is not a sampling rule and is not runtime-validated.",sampling='Actual positions are 512*U,2048*V. Linear support uses floor(position-0.5) through next tap; inherited sampled RGBA is identical.'),
        preservation=dict(inherited_records_bytes_exact=len(old),inherited_support_RGBA_exact=len(old),inherited_glyph_map_objects_exact=p['prior_cells'],inherited_blocks_never_reencoded=True,non_target_blocks_preserved=True,complete_inherited_and_final_RGBA_decode_exact=True,decoded_RGBA_texels_per_atlas=1048576,original_bc3_prefix_bytes=512*p['oldh'],original_bc3_prefix_sha256=sha(src[:512*p['oldh']])),
        bc3_loss=dict(lossy=True,alpha_max_abs_error_limit=64,new_binary_masks_equal=len(checks),alpha_max_abs_error=max(x['alpha_max_abs_error'] for x in checks),alpha_changed_pixels=sum(x['alpha_changed_pixels'] for x in checks)),
        write_plan=dict(template=binding['base']+'/atlas.bc3',cell_writers=len(missing),reserved_guard_cells=reserved,new_slot_ids=slots,nonoverlapping_row_writes=len(ws),allowed_changed_bytes=sum(w['length'] for w in ws),abc_changes='Only max-code/count header fields and sorted new24-byte records; every inherited record byte exact.',native_changes='Only declared BC3 row writes; all header and extension bytes exact.',txd='One-texture standalone only; never a replacement for full global_en.txd.'),
        memory=dict(bc3_payload_bytes=len(pixels),bc3_delta_vs004=0,native_bytes=len(nativeout),standalone_txd_bytes=len(txd),abc_bytes=len(abc),abc_delta_vs004=len(abc)-len(oldabc),offline_RGBA_bytes=len(fullraw),offline_RGBA_is_not_runtime_GPU_memory=True,modeled_compressed_payload_delta_vs004=0,gpu_fit_proven=False,total_peak_memory_verified=False,loading_and_residency_verified=False),
        source_hashes_before_and_after=pins,biography_draft_inputs=bio_sources,code_freeze=freeze,font=dict(path_hint=str(FONT),sha256=FONT_SHA,versions=versions,license='SIL OFL1.1',license_url='https://github.com/quiple/galmuri/blob/main/ofl.md',license_metadata=license_text),
        dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__,file_sha256={str(Path(m.__file__).resolve()):sha(Path(m.__file__).read_bytes()) for m in (PIL,Image,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}),
        limits=['No source, canonical prose, prior candidate, full TXD, JAM or ISO change. No UI, emulator, focus or input operations.','Static glyph supply only for the exact frozen audit016 routes, SIMPLE biographies and separately counted credits80; unresolved primary records are not assigned a font.','Historical endpoint denominators are retained, never substituted for actual W*U/H*V sampling.','Full RGBA checks use a separate algorithm in this builder, not separately authored independent review.','Glyph style, spacing, readability, composed-screen layout, 2048 texture acceptance, driver behavior, residency and peak memory remain unverified.','No full dictionary integration or runtime claim; source-derived assets remain local unapproved development evidence.'],payload_hashes={n:sha(v) for n,v in assets.items()},payload_sizes={n:len(v) for n,v in assets.items()},expected_outputs=sorted([*assets,'manifest.json']))
    assets['manifest.json']=js(report);return assets,report
def write_outputs(out,assets):
    out=out.resolve();need(out.is_relative_to(HERE) and out!=HERE,'Output must stay inside isolated candidate')
    need(all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in assets),'Unsafe output path')
    if out.exists():raise FileExistsError('Refuse existing output: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for n,b in assets.items():
        with (out/n).open('xb') as f:f.write(b)
        need((out/n).read_bytes()==b,'Final-write readback')
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check-existing',action='store_true');args=ap.parse_args();out=HERE/'assets'
    if not args.check_existing and out.exists():raise FileExistsError('Final assets already exist')
    assets,r=build_data()
    if args.check_existing:
        need({p.name for p in out.iterdir()}==set(assets),'Unexpected inventory')
        for n,b in assets.items():need((out/n).read_bytes()==b,'Byte reproduction mismatch: '+n)
        print('PASS: all %d candidate outputs reproduce byte-for-byte.'%len(assets))
    else:write_outputs(out,assets);print(json.dumps(r['coverage']))
if __name__=='__main__':main()
