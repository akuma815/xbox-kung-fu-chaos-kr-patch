"""Separate current-audit014 SYSTEM acceptance. No candidate-builder imports.
Reuses the frozen reviewer's independent binary/BC3 helpers, not producer code.
"""
import bisect, io, json, math, struct, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
from PIL import Image,ImageDraw,ImageFont,features
from fontTools.ttLib import TTFont
ROOT=v.ROOT; HERE=Path(__file__).resolve().parent
ASSET=ROOT/'work/font_expanded_candidates_002/system'
PINS={'fe_font_system.abc':'5bd9d7e8209d4fa464c7f17060696b807e1b7d1c928fa98b9f61be3bb2efbede',
      'fe_font_system.native_texture.bin':'dbf7516d28a4007c45f5da30196ec751a7d9f7340f7b1fac5b865a36c340bbbd',
      'atlas.bc3':'dfc2ce52046de07913e8fccb635979c443e124f594dd8dbd2c91a4b80e5ac8a2',
      'atlas_preview.png':'8bad853caa59f758588ce0a2396733d5522c12db5e8a31c4b89e2ad6bec8d470',
      'glyph_map.json':'5773d9c4f49ec8c9f413993c3af9894d88b22d89108be2aebaf8fc46d47e1105'}
def require(x,m): v.require(x,m)
def main():
    i=1
    while (HERE/f'system{i:03}').exists(): i+=1
    out=HERE/f'system{i:03}'; out.mkdir(exist_ok=False)
    def emit(n,o):
        with (out/n).open('x',encoding='utf-8',newline='\n') as file: json.dump(o,file,ensure_ascii=False,indent=2); file.write('\n')
    v.pin(ROOT/v.CAT,v.CAT_SHA); v.pin(ROOT/v.AUDIT,v.AUDIT_SHA); v.pin(v.FONT,v.FONT_SHA)
    for n,h in PINS.items(): v.pin(ASSET/n,h)
    originalabc=ROOT/'extracted/jam/global_en/fe_font_system.abc'; txdpath=ROOT/'extracted/jam/global_en/global_en.txd'
    v.pin(originalabc,'d328881b3c83f849da9de93d194a6872314ad976502c35ba1ffca3799bcaaf7d')
    v.pin(txdpath,'07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194')
    audit=v.readj(ROOT/v.AUDIT); catalog={r['id']:r for r in v.readj(ROOT/v.CAT)['records']}
    warnings=[r for r in audit['entries'] if 'FONT_SYSTEM' in r['required_font_families']]
    require(len(warnings)==6,'Current six warnings')
    needed=set(); warning_results=[]; protected={originalabc,txdpath,v.FONT,ROOT/v.CAT,ROOT/v.AUDIT,HERE/'verify.py',Path(__file__)}
    for entry in warnings:
        c=catalog[entry['id']]; p=ROOT/c['draft_path']; protected.add(p); v.pin(p,c['draft_sha256'])
        d=[r for r in v.readj(p)['entries'] if r['id']==entry['id']]
        require(len(d)==1 and d[0]['draft_text']==entry['draft_text']==c['draft_text'],'Warning authored text')
        require(v.sha(c['draft_text'].encode())==c['draft_text_utf8_sha256'],'Warning text digest')
        codes,controls=v.render_units(entry['draft_text']); require(codes==v.repertoire(entry['rendered_glyph_repertoire']),'Warning independently parsed demand')
        require([x[1] for x in controls]==[x if isinstance(x,str) else x['token'] for x in entry['controls']],'Warning controls excluded exactly'); needed|=codes
        warning_results.append(dict(id=entry['id'],wording_id=entry['wording_id'],draft_path=c['draft_path'],draft_sha256=c['draft_sha256'],codepoints=sorted(codes),controls=controls))
    require(len(needed)==90 and sum(0xac00<=c<=0xd7a3 for c in needed)==78,'Current90 codes/78 Hangul')
    require(needed==v.repertoire(audit['per_font_requirements']['FONT_SYSTEM']['demand']),'SYSTEM audit union')
    producer=ROOT/'work/font_expanded_candidates_002/verification.json'; manifest=v.readj(producer); protected.add(producer)
    for group in ('builder_hashes','dependency_hashes'):
        for path,h in manifest[group].items(): p=ROOT/path; v.pin(p,h); protected.add(p)
    for version in ('001','002'):
        protected.update(p for p in (ROOT/f'work/font_expanded_candidates_{version}/system').iterdir() if p.is_file())
    before=v.snapshot(protected); emit('protected_before.json',before)
    blobs={p.name:p.read_bytes() for p in ASSET.iterdir() if p.is_file()}
    require(set(blobs)==set(PINS),'Exact five payload files')
    for n in blobs: require(blobs[n]==(ROOT/'work/font_expanded_candidates_001/system'/n).read_bytes(),'Unchanged001 SYSTEM '+n)
    original=originalabc.read_bytes(); abc=blobs['fe_font_system.abc']; geo,rows,codes=v.parse_abc(abc); og,oldrows,oldcodes=v.parse_abc(original)
    require(geo==(26,512,512) and og==(26,512,256) and len(oldrows)==225 and oldcodes==list(range(32,256)) and len(rows)==303,'Source and final ABC profiles')
    added=sorted(needed-set(oldcodes)); require(len(added)==78 and codes==oldcodes+added,'Exactly current78 additions')
    mapping=dict(zip(codes,rows[1:])); require(needed<=set(codes),'Current required codes explicit')
    for code in range(65536):
        lo,hi=1,len(rows)-1; actual=0
        while lo<=hi:
            mid=(lo+hi)//2; value=v.record_cp(rows[mid])
            if code==value: actual=mid; break
            if code<value: hi=mid-1
            else: lo=mid+1
        idx=bisect.bisect_left(codes,code); expected=idx+1 if idx<len(codes) and codes[idx]==code else 0
        require(actual==expected,'All65536 lookup'); require(code not in needed or actual!=0,'No demand fallback')
    _,natives=v.parse_txd(txdpath.read_bytes()); src=[n for n in natives if n[32:64].split(b'\0')[0]==b'fe_font_system']
    require(len(src)==1,'One original SYSTEM native'); src=src[0]
    w,h,oldbc3=v.parse_native(src,'fe_font_system'); W,H,bc3=v.parse_native(blobs['fe_font_system.native_texture.bin'],'fe_font_system')
    require((w,h,W,H)==(512,256,512,512) and bc3==blobs['atlas.bc3'] and bc3[:len(oldbc3)]==oldbc3,'Source prefix/native match')
    sourceimage=v.decode_bc3(oldbc3,512,256); finalimage=v.decode_bc3(bc3,512,512)
    require(finalimage.crop((0,0,512,256)).tobytes()==sourceimage.tobytes(),'Original full RGBA exact')
    require(finalimage.tobytes()==Image.open(io.BytesIO(blobs['atlas_preview.png'])).convert('RGBA').tobytes(),'Entire PNG independently decoded RGBA exact')
    preserved=[]; expectedrows=[]
    for index,(old,new) in enumerate(zip(oldrows,rows[:225])):
        expected=bytearray(old)
        for off in (4,12): struct.pack_into('<f',expected,off,struct.unpack_from('<f',old,off)[0]/2)
        require(new==bytes(expected),'Only original V half-scaled; U metrics/codes exact'); expectedrows.append(bytes(expected))
        oldsupport,oldpos=v.sample_support(old,512,256); newsupport,newpos=v.sample_support(new,512,512)
        require(oldpos==newpos and oldsupport==newsupport and oldsupport[3]<=256,'Actual normalized sampler endpoint/support exact')
        require(sourceimage.crop(oldsupport).tobytes()==finalimage.crop(newsupport).tobytes(),'Original entire sampled RGBA exact')
        for k in range(17):
            t=Fraction(k,16)
            require(oldpos[1]*(1-t)+oldpos[3]*t==newpos[1]*(1-t)+newpos[3]*t,'Affine exact sample interpolation')
        preserved.append(dict(index=index,codepoint=v.record_cp(old),original_hex=old.hex(),final_hex=new.hex(),actual_positions=[str(p) for p in newpos],support=list(newsupport),sampled_rgba_sha256=v.sha(finalimage.crop(newsupport).tobytes())))
    oldheader=bytearray(original[:28]); struct.pack_into('<I',oldheader,12,512); struct.pack_into('<H',oldheader,22,max(codes)); struct.pack_into('<I',oldheader,24,303)
    font=ImageFont.truetype(str(v.FONT),16)
    with TTFont(str(v.FONT)) as tt:
        cmap=tt.getBestCmap(); license_metadata={str(i):sorted({n.toUnicode() for n in tt['name'].names if n.nameID==i and n.platformID in (0,3)}) for i in (0,5,13,14)}
    require(any('SIL Open Font License 1.1' in s for s in license_metadata['13']),'Exact OFL metadata')
    lower=Image.new('RGBA',(512,256),(255,255,255,0)); glyphs=[]; expectedmap=[]; boxes=[]
    for slot,code in enumerate(added):
        require(cmap.get(code) not in (None,'.notdef'),'Source glyph cmap')
        x,y=(slot%25)*20,256+(slot//25)*28; box=(x,y,x+20,y+28)
        require(not any(v.intersects(box,b) for b in boxes),'No allocated overlaps'); boxes.append(box)
        large=Image.new('RGBA',(100,140),(255,255,255,0)); ImageDraw.Draw(large).text((42,61),chr(code),font=font,fill=(255,255,255,255))
        ink=large.getchannel('A').getbbox(); require(ink is not None,'Uncropped source ink')
        ink=(ink[0]-40,ink[1]-56,ink[2]-40,ink[3]-56)
        require(0<ink[0]<ink[2]<20 and 0<ink[1]<ink[3]<28,'Unclipped source ink')
        tile=large.crop((40,56,60,84)); lower.paste(tile,(x,y-256)); actual=finalimage.crop(box)
        a=tile.getchannel('A').tobytes(); b=actual.getchannel('A').tobytes(); require(all(bool(p)==bool(q) for p,q in zip(a,b)),'Every78 glyph exact binary ink')
        row=struct.pack('<4f3hH',x/511,y/511,(x+19)/511,(y+27)/511,0,18,18,code)
        require(row==mapping[code],'Historical endpoint storage exact'); expectedrows.append(row)
        support,positions=v.sample_support(row,512,512)
        require(support[0]<=x+ink[0] and support[1]<=y+ink[1] and support[2]>=x+ink[2] and support[3]>=y+ink[3],'Actual support includes all ink')
        for sy in range(support[1],support[3]):
            for sx in range(support[0],support[2]):
                if not(x<=sx<x+20 and y<=sy<y+28): require(finalimage.getpixel((sx,sy))[3]==0,'Actual support contains no foreign glyph ink')
        expectedmap.append(dict(codepoint=code,character=chr(code),allocation=[x,y,20,28],sample=[x,y,20,28],ink_bbox=list(ink)))
        glyphs.append(dict(codepoint=code,slot=slot,ink_bbox=list(ink),source_alpha_sha256=v.sha(a),decoded_alpha_sha256=v.sha(b),alpha_changed=sum(p!=q for p,q in zip(a,b)),alpha_max_error=max(abs(p-q) for p,q in zip(a,b)),binary_ink_equal=True,actual_support=list(support),actual_positions=[str(p) for p in positions]))
    encoded=io.BytesIO(); lower.save(encoded,format='DDS',pixel_format='DXT5'); dds=encoded.getvalue(); require(dds[:4]==b'DDS ' and dds[84:88]==b'DXT5' and len(dds)==128+512*256,'Encoded lower extent')
    rebuilt_bc3=oldbc3+dds[128:]; require(rebuilt_bc3==bc3,'Entire BC3 independently reproduced')
    loweralpha=lower.getchannel('A').tobytes(); actualalpha=finalimage.crop((0,256,512,512)).getchannel('A').tobytes()
    require(all(bool(a)==bool(b) for a,b in zip(loweralpha,actualalpha)),'Entire appended half includes no missing/stray ink')
    rebuilt_abc=bytes(oldheader)+b''.join(expectedrows); require(rebuilt_abc==abc,'Entire ABC independently reproduced')
    nativeheader=bytearray(src[:116]); struct.pack_into('<I',nativeheader,4,116+len(bc3)); struct.pack_into('<I',nativeheader,16,92+len(bc3)); struct.pack_into('<H',nativeheader,106,512); struct.pack_into('<I',nativeheader,112,len(bc3))
    rebuilt_native=bytes(nativeheader)+rebuilt_bc3+src[-12:]; require(rebuilt_native==blobs['fe_font_system.native_texture.bin'],'Entire native header/write allowlist reconstructed')
    png=io.BytesIO(); finalimage.save(png,format='PNG'); rebuilt_map=(json.dumps(expectedmap,ensure_ascii=False,indent=2)+'\n').encode()
    require(png.getvalue()==blobs['atlas_preview.png'] and rebuilt_map==blobs['glyph_map.json'],'Entire PNG and glyph-map byte reproduction')
    after=v.snapshot(protected); require(before==after,'Source/current inputs/old candidates protected unchanged')
    emit('protected_after.json',after); emit('warnings.json',warning_results); emit('old_RGBA_support.json',preserved); emit('new_glyphs.json',glyphs)
    report=dict(status='PASS_STATIC_ARTIFACT_ONLY',candidate='work/font_expanded_candidates_002/system',candidate_payloads={n:dict(bytes=len(b),sha256=v.sha(b)) for n,b in blobs.items()},candidate002_manifest_sha256=v.hashfile(producer),catalog_sha256=v.CAT_SHA,audit_sha256=v.AUDIT_SHA,reviewer_sha256=v.hashfile(Path(__file__)),helper_sha256=v.hashfile(HERE/'verify.py'),frozen_source_font_sha256=v.FONT_SHA,font_license=license_metadata,warning_records=6,required_codepoints=90,required_hangul=78,original_records=225,total_records=303,mapped_codepoints=302,lookup_uint16_denominator=65536,missing_current_demand=0,fallback_counted_as_supply=False,old_U_metrics_codes_exact=True,old_V_exact_half=True,old_WU_HV_endpoints_exact=900,old_RGBA_supports_identical=225,old_affine_checks=3825,new_glyphs_independently_rasterized=78,new_binary_ink_masks_exact=True,alpha_max_error=max(g['alpha_max_error'] for g in glyphs),alpha_changed_pixels=sum(g['alpha_changed'] for g in glyphs),atlas_dimensions=[512,512],geometric_append_cells=225,occupied_append_cells=78,unused_geometric_cells=147,unused_safe_append_capacity='NOT_CLAIMED: future cells must be checked against all current sample supports',all_five_payloads_independently_reproduced=True,producer_builder_and_dependency_hashes_matched=True,original_native_bc3_bytes_preserved=131072,bc3_payload_bytes=262144,bc3_growth_vs_original=131072,offline_full_RGBA_bytes=1048576,protected_files=len(protected),runtime='NOT_VERIFIED',loading_residency_memory='NOT_VERIFIED',full_dictionary_integration=False,limits=['Current6 warning static demand only; consumer joins are audit014 inputs, not newly inferred here.','All five SYSTEM payloads remain byte-identical to expanded001; no producer functions imported.','BC3 is lossy: binary ink support equal, antialias coverage values not all exact.','New UVs retain endpoint-denominator storage; actual support proof uses W*U/H*V.','No UI, emulator, focus, input, user process, integration or runtime operations.','No new approval of font style, readability, layout, warning interaction, GPU upload, memory fit or distribution.'])
    emit('report.json',report); print(json.dumps(dict(status=report['status'],report=str((out/'report.json').relative_to(ROOT)),sha256=v.hashfile(out/'report.json'),alpha_max_error=report['alpha_max_error'],alpha_changed_pixels=report['alpha_changed_pixels'])))
if __name__=='__main__': main()
