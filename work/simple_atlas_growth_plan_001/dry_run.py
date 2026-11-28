"""File-only SIMPLE atlas growth plan. All texture/ABC simulations stay in memory.
No final font, native, TXD, JAM, ISO, source or previous report is written.
--write creates reports once; --check recomputes and byte-compares them.
"""
import argparse, hashlib, importlib.util, io, json, math, re, struct, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image
import PIL
import independent_checks as I

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE='work/simple_unified_candidate_002/assets/'
PINS={
 BASE+'manifest.json':'5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd',
 'work/simple_unified_candidate_002_independent_verify/verification_report.json':'1c7dd3c8199225ea0700a1490cab98e2b254b9eed773459f7aaf56a186d6c99e',
 'work/simple_unified_candidate_002_independent_verify/verify_candidate.py':'4a1fa56fbafead27e66c5ecdef8fab136c4e0cfb7757d1af3c10a46a531ba084',
 'work/analysis/ornate_atlas_expansion_001.json':'9b58eb991e1715cad5ca6f3a3dd5378585d16af9d3f47e304f2c1a9b5e04ad3e',
 'work/analysis/font_asset_loading_001.json':'391aa893b1150d8efd923a07b74c4d08b9228b0b180ef77db19808a1635b3b3c',
 'work/analysis/font_sampling_review_001.json':'7fc80538cb413c182beda3450a4bdfa567531907cddc34f7e21c3aa6f0881c00',
 'extracted/disc/default.xbe':'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
 'extracted/jam/global_en/fe_font_simple.abc':'118cef59396720c070ea424a4202f019929a234e6b9d6e0c70aaab921a0f7520',
 'extracted/jam/global_en/global_en.txd':'07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194',
 'workspace/text/reports/draft_worklist_011.json':'e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85',
 'workspace/text/translation/level_descriptions_authored_001.json':'b59866e30e0062d7a9b8bb76ec425faba4b44410b30437589141fe081fd9d7cf',
 'workspace/text/translation/combat_rules_rounds_authored_001.json':'c79f7c5b4ef159f8cc2a4f37f23a9dc65c2070b819b242556e051440e0ae1c2a',
}

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(d):return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def cp(r):return struct.unpack_from('<H',r,22)[0]
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def rep(s):
    s=sorted(s)
    return dict(count=len(s),hangul=sum(0xac00<=c<=0xd7a3 for c in s),characters=''.join(map(chr,s)),codepoints=['U+%04X'%c for c in s])
def slots(w,h):
    need((w,h) in ((512,1024),(512,2048),(1024,1024),(512,4096)),'Unassessed dimensions')
    # Wider alternative preserves every old cell position and old append order.
    # Fill the old 675-cell left region, then append a separate right region.
    cells=[(x,y) for y in range(256,h-27,28) for x in range(0,493,20)] if w==512 else \
          [(x,y) for y in range(256,997,28) for x in range(0,493,20)]+[(x,y) for y in range(0,997,28) for x in range(512,1005,20)]
    need(len(cells)==len(set(cells)),'Allocation duplicates')
    need(all(x%4==y%4==0 and x+20<=w and y+28<=h for x,y in cells),'Allocation bounds/alignment')
    return cells
def scale_record(r,w,h):
    b=bytearray(r)
    for o,old,new in ((0,512,w),(4,1024,h),(8,512,w),(12,1024,h)):
        v=struct.unpack_from('<f',r,o)[0];struct.pack_into('<f',b,o,v*old/new)
        q=struct.unpack_from('<f',b,o)[0]
        need(Fraction(v)*old==Fraction(q)*new and f32(v*old)==f32(q*new),'Exact coordinate invariant')
    need(bytes(b[16:])==r[16:],'Metrics/code change')
    return bytes(b)
def abc_bytes(old,records,w,h):
    need(len(records)<=65536,'ABC count overflow')
    codes=[cp(r) for r in records[1:]];need(codes==sorted(set(codes)),'Duplicate/unsorted code')
    b=bytearray(old[:28]);struct.pack_into('<II',b,8,w,h)
    struct.pack_into('<H',b,22,max(codes));struct.pack_into('<I',b,24,len(records))
    return bytes(b)+b''.join(records)
def transplant(payload,w,h):
    need(len(payload)==512*1024,'Baseline payload extent')
    out=bytearray(w*h)
    for row in range(256):out[row*(w//4)*16:row*(w//4)*16+2048]=payload[row*2048:(row+1)*2048]
    return bytes(out)
def native_bytes(old,payload,w,h):
    need(len(payload)==w*h and w%4==h%4==0,'Native payload/dimensions')
    b=bytearray(old[:116]);struct.pack_into('<I',b,4,len(payload)+116)
    struct.pack_into('<I',b,16,len(payload)+92)
    struct.pack_into('<HH',b,104,w,h);struct.pack_into('<I',b,112,len(payload))
    need(all(b[i]==old[i] for i in range(116) if i not in set(range(4,8))|set(range(16,20))|set(range(104,108))|set(range(112,116))),'Undeclared native header edit')
    return bytes(b)+payload+old[-12:]
def txd_bytes(old,native):
    body=old[12:28]+native+old[-12:]
    typ,size,v=struct.unpack_from('<III',old)
    need(typ==22 and struct.unpack_from('<H',old,24)[0]==1,'Not isolated TXD')
    return struct.pack('<III',22,len(body),v)+body
def driver(w,h):
    need(w>=4 and h>=4 and not w&(w-1) and not h&(h-1),'Require power-of-two dimensions')
    u,v=w.bit_length()-1,h.bit_length()-1;need(u<16 and v<16,'Exponent field overflow')
    word=((((((v<<4)|u)<<4)|1)<<8)|15);word=((((word<<4)|2)<<4)|9)
    return dict(exponents=[u,v],payload_request_bytes=1<<(u+v),descriptor_hex='0x%08X'%word,resource_object_request_bytes=20,alignment_argument=128,highest_address_argument='0x07FFFFFF',allocation_success=None,gpu_acceptance=None)
def new_record(x,y,c,w,h):
    # Explicit proposal for NEW records only: analogous historical endpoint profile.
    # Inherited records NEVER use /(newHeight-1) regeneration.
    return struct.pack('<4f3hH',x/(w-1),y/(h-1),(x+19)/(w-1),(y+24)/(h-1),0,18,18,c)
def row_writes(template,w,x,y,tile,c):
    need(x%4==y%4==0 and len(tile)==560,'Cell writer dimensions')
    return [dict(offset=((y//4+k)*(w//4)+x//4)*16,length=80,codepoint=c,data=tile[k*80:(k+1)*80],expected_sha256=sha(template[((y//4+k)*(w//4)+x//4)*16:((y//4+k)*(w//4)+x//4)*16+80])) for k in range(7)]
def apply(template,writes,allowed):
    end=0
    for a in sorted(writes,key=lambda x:x['offset']):
        p,n=a['offset'],a['length'];need((p,n) in allowed and p>=end and p+n<=len(template),'Writer overlap/protected/out-of-range')
        need(len(a['data'])==n and sha(template[p:p+n])==a['expected_sha256'],'Writer source expectation')
        end=p+n
    out=bytearray(template)
    for a in writes:out[a['offset']:a['offset']+a['length']]=a['data']
    return bytes(out)

def run():
    seen={}
    def read(p,h=None):
        b=(ROOT/p).read_bytes();v=sha(b)
        need(h is None or v==h,'Pinned input changed: '+p)
        need(p not in seen or seen[p]==v,'Concurrent input mutation: '+p)
        seen[p]=v;return b
    for p,h in PINS.items():read(p,h)
    for n in ('dry_run.py','independent_checks.py','input_binding.json'):
        p=str((HERE/n).relative_to(ROOT)).replace('\\','/');read(p)
    binding=json.loads((HERE/'input_binding.json').read_bytes())
    audit=json.loads(read(binding['audit_path'],binding['audit_sha256']))
    need(audit['catalog_path']=='workspace/text/reports/draft_worklist_011.json' and audit['catalog_sha256']==PINS['workspace/text/reports/draft_worklist_011.json'],'Audit/current catalog binding')
    need(audit['unique_draft_count']==463,'Current catalog scope')
    manifest=json.loads(read(BASE+'manifest.json'))
    for n,h in manifest['payload_hashes'].items():read(BASE+n,h)
    sourceabc=read('extracted/jam/global_en/fe_font_simple.abc')
    abc=read(BASE+'fe_font_simple.abc');payload=read(BASE+'atlas.bc3')
    native=read(BASE+'fe_font_simple.native_texture.bin');txd=read(BASE+'fe_font_simple.txd')
    old=I.parse_abc(abc,512,1024);codes={cp(r) for r in old[1:]}
    glyphs=json.loads(read(BASE+'glyph_map.json'));need(len(glyphs)==653,'Append slot baseline')
    for i,g in enumerate(glyphs):need(g['slot']==i and g['allocation']==[*slots(512,1024)[i],20,28],'Inherited placement drift')
    original=[sourceabc[i:i+24] for i in range(28,len(sourceabc),24)]
    need(len(original)==225,'Original records')
    # Original records are proven against immutable source, never assumed from ancestry.
    base_map={cp(r):r for r in old[1:]}
    for i,r in enumerate(original):
        q=old[0] if i==0 else base_map[cp(r)]
        need(r[:4]==q[:4] and r[8:12]==q[8:12] and r[16:]==q[16:],'Original U/metrics/code drift')
        need(all(Fraction(struct.unpack_from('<f',r,o)[0])*256==Fraction(struct.unpack_from('<f',q,o)[0])*1024 for o in (4,12)),'Original H*V drift')
    # Derive, do not merely copy, route-qualified current demand plus exact biographies.
    route=set();primary=[]
    catalog=json.loads(read(audit['catalog_path']));cat={r['wording_id']:r for r in catalog['records']}
    for e in audit['entries']:
        if 'FONT_SIMPLE' not in e['required_font_families']:continue
        need(e['draft_text']==cat[e['wording_id']]['draft_text'],'Route wording/corpus mismatch')
        s=I.REVIEW.derive_rendered(e);I.REVIEW.assert_representation(s,e['rendered_glyph_repertoire']);route|=s;primary.append(e)
    bio=set();units=0
    for p,h in manifest['draft_inputs'].items():
        d=json.loads(read(p,h))
        for e in d['entries']:bio.update(map(ord,e['draft_prose']));units+=1
    need(units==119 and len(bio)==485,'Biography population')
    demand=route|bio
    I.REVIEW.assert_representation(demand,audit['combined_SIMPLE']['deduplicated_union'])
    missing=sorted(demand-codes);need(len(demand)==717 and len(missing)==33,'Frozen audit012 capacity observation changed')
    # Validate the shared native path's ORIGINAL bytes against already reviewed evidence.
    engine=json.loads(read('work/analysis/ornate_atlas_expansion_001.json'))
    xbe=read('extracted/disc/default.xbe')
    for e in engine['machine_evidence']:
        b=bytes.fromhex(e['bytes_hex']);need(xbe[e['file_offset']:e['file_offset']+len(b)]==b,'Shared native machine evidence changed')
    for e in engine['tables']:
        b=bytes.fromhex(e['bytes_hex']);need(xbe[e['file_offset']:e['file_offset']+len(b)]==b,'Shared native table evidence changed')
    source_txd=read('extracted/jam/global_en/global_en.txd')
    simple=[n for n in I.REVIEW.parse_txd(source_txd) if n[32:64].split(b'\0')[0]==b'fe_font_simple']
    need(len(simple)==1 and I.REVIEW.parse_native(simple[0])==('fe_font_simple',512,256,payload[:131072]),'Original SIMPLE native contract')
    original_fields=struct.unpack_from('<IHHHHBBBBI',simple[0],96)
    need(original_fields==(1280,1,0,512,256,32,1,4,15,131072),'SIMPLE format differs from reused engine branch')
    options=[];endpoints={};allocation={}
    for w,h in ((512,1024),(512,2048),(1024,1024),(512,4096)):
        cells=slots(w,h);scaled=[scale_record(r,w,h) for r in old]
        ab=abc_bytes(abc,scaled,w,h);px=transplant(payload,w,h);na=native_bytes(native,px,w,h);td=txd_bytes(txd,na)
        test,proof=I.check_expansion(abc,payload,ab,na,td,w,h)
        delta=w*h-524288;key='%dx%d'%(w,h)
        model=driver(w,h);need(model['payload_request_bytes']==len(px),'Driver allocation versus native copy size')
        # All original225 records remain directly equivalent to immutable 256-high source.
        outmap={cp(r):r for r in scaled[1:]}
        for i,r in enumerate(original):
            q=scaled[0] if i==0 else outmap[cp(r)]
            for o,od,nd in ((0,512,w),(4,256,h),(8,512,w),(12,256,h)):
                need(Fraction(struct.unpack_from('<f',r,o)[0])*od==Fraction(struct.unpack_from('<f',q,o)[0])*nd,'Original direct endpoint proof')
        options.append(dict(dimensions=[w,h],append_cells=len(cells),used_inherited=653,free_before_new_demand=len(cells)-653,current_additions=33,current_used=686,current_free=len(cells)-686,abc_records_current=911,abc_bytes_current=21892,bc3_payload_bytes=w*h,native_bytes=w*h+128,isolated_txd_bytes=len(td),payload_delta_vs_SIMPLE002=delta,conditional_staging_plus_payload_delta=2*delta,offline_RGBA_bytes=4*w*h,driver_model=model,checks=test,in_memory_only_hashes=dict(abc=sha(ab),bc3=sha(px),native=sha(na),txd=sha(td)),old_record_change='Only V /2' if (w,h)==(512,2048) else 'Scale U by512/W and V by1024/H exactly',new_production_glyphs_built=False))
        endpoints[key]=proof
        allocation[key]=[dict(slot=i,x=x,y=y,width=20,height=28,inherited=i<653) for i,(x,y) in enumerate(cells)]
    # Exhaustively fill every proposed NEW cell with a COPY of one inherited cell.
    # Synthetic codepoints are not translations and these bytes never leave memory.
    w,h=512,2048;cells=slots(w,h);template=transplant(payload,w,h)
    representative=max(glyphs,key=lambda g:((g['ink_bbox'][2]-g['ink_bbox'][0])*(g['ink_bbox'][3]-g['ink_bbox'][1]),-g['slot']))
    rx,ry,_,_=representative['allocation'];tile=b''.join(payload[((ry//4+k)*128+rx//4)*16:((ry//4+k)*128+rx//4)*16+80] for k in range(7))
    scaled=[scale_record(r,w,h) for r in old];add=[];newcells=[];writes=[];allowed=set()
    for slot in range(653,len(cells)):
        x,y=cells[slot];c=0x4000+slot-653;need(c not in codes,'Synthetic code collision')
        add.append(new_record(x,y,c,w,h));newcells.append(dict(slot=slot,x=x,y=y,codepoint=c))
        planned=row_writes(template,w,x,y,tile,c);writes+=planned;allowed|={(a['offset'],a['length']) for a in planned}
    saturated=apply(template,writes,allowed)
    saturated_abc=abc_bytes(abc,[scaled[0]]+sorted(scaled[1:]+add,key=cp),w,h)
    changed={i for i,(a,b) in enumerate(zip(template,saturated)) if a!=b}
    writable={i for o,n in allowed for i in range(o,o+n)}
    need(changed<=writable,'Undeclared saturation byte mutation')
    # Independent literal BC3 opaque-white block; diagnostic only, not a letterform.
    marker=bytes([255,255])+bytes(6)+struct.pack('<HHI',65535,65535,0)
    marked=bytearray(saturated);marked[-16:]=marker
    saturation=I.verify_saturation(abc,payload,saturated_abc,saturated,w,h,newcells,(508,2044,512,2048),bytes(marked))
    saturation.update(representative_source=dict(codepoint=representative['codepoint'],slot=representative['slot'],allocation=representative['allocation'],ink_bbox=representative['ink_bbox']),synthetic_row_writers=len(writes),planned_write_bytes=len(writable),changed_BC3_bytes=len(changed),append_order_preserved=True,all_old_non_target_bytes_unchanged=True,saved_font_assets=False)
    # Negative tests have to reject the exact failures that could corrupt a texture.
    rejected=[]
    def reject(name,f):
        try:f()
        except (ValueError,struct.error,IndexError):rejected.append(name)
        else:raise ValueError('Negative test accepted: '+name)
    reject('non_power_of_two_512x1536',lambda:driver(512,1536))
    reject('non_power_of_two_500x2048',lambda:driver(500,2048))
    reject('packed_exponent_overflow_65536x512',lambda:driver(65536,512))
    reject('native_payload_one_byte_short',lambda:I.parse_native(native_bytes(native,template,w,h)[:-1],w,h))
    bad=bytearray(native_bytes(native,template,w,h));struct.pack_into('<I',bad,112,len(template)+16)
    reject('native_stored_size_larger_than_allocation',lambda:I.parse_native(bytes(bad),w,h))
    bad=bytearray(saturated_abc);struct.pack_into('<I',bad,24,1826)
    reject('ABC_count_extent_mismatch',lambda:I.parse_abc(bytes(bad),w,h))
    reject('overlapping_writers',lambda:apply(template,writes+[writes[0]],allowed))
    reject('protected_cell_writer',lambda:apply(template,[dict(writes[0],offset=0)],allowed))
    reject('wrong_expected_source_hash',lambda:apply(template,[dict(writes[0],expected_sha256='0'*64)],allowed))
    bad=bytearray(saturated_abc);bad[52:76]=bad[28+2*24:28+3*24]
    reject('ABC_duplicate_code',lambda:I.parse_abc(bytes(bad),w,h))
    reject('first_out_of_capacity_slot1600',lambda:cells[1600])
    # Mutate inherited V using the rejected H-1 ratio: exact sample preservation must fail.
    bad=list(scaled);j=next(i for i,r in enumerate(old) if struct.unpack_from('<f',r,12)[0]>0)
    q=bytearray(bad[j]);struct.pack_into('<f',q,12,struct.unpack_from('<f',old[j],12)[0]*1023/2047);bad[j]=bytes(q)
    reject('inherited_endpoint_ratio_1023_over2047',lambda:I.check_expansion(abc,payload,abc_bytes(abc,bad,w,h),native_bytes(native,template,w,h),txd_bytes(txd,native_bytes(native,template,w,h)),w,h))
    # Authored files are demand sensitivity only: not current catalog selection or route proof.
    tentative={};unions={}
    for label,path in [('level_descriptions110','workspace/text/translation/level_descriptions_authored_001.json'),('combat_rules_rounds16','workspace/text/translation/combat_rules_rounds_authored_001.json')]:
        d=json.loads(read(path));entries=[e for u in d['units'] for e in u['entries']] if 'units' in d else d['entries']
        s=set();controls=[]
        for e in entries:
            text=e['draft_text'];found=re.findall(r'\\.',text);need(all(x==r'\n' for x in found),'Unexpected tentative control requires separate analysis')
            controls+=found;visible=text.replace(r'\n','');need('\\' not in visible and all(32<=ord(c)<=65535 for c in visible),'Tentative visible code range')
            s.update(map(ord,visible))
        unions[label]=s;extra=s-(codes|demand)
        tentative[label]=dict(entries=len(entries),visible_repertoire=rep(s),literal_newline_tokens_excluded=len(controls),missing_vs_SIMPLE002=rep(s-codes),additional_after_current717=rep(extra),conditional_cells_after_current=686+len(extra),conditional_free_2048=1600-686-len(extra),catalog_inclusion_claimed=False,SIMPLE_route_proven=False,production_selected=False)
    combined=set().union(*unions.values());extra=combined-(codes|demand)
    tentative['both_combined']=dict(additional_after_current717=rep(extra),all_missing_vs_SIMPLE002=rep((combined|demand)-codes),conditional_cells=653+len((combined|demand)-codes),conditional_free_2048=1600-653-len((combined|demand)-codes),conditional_ABC_records=878+len((combined|demand)-codes),catalog_inclusion_claimed=False,SIMPLE_route_proven=False)
    # Input identity recheck is limited to named read files, not a false whole-ISO rehash claim.
    for p,hsh in seen.items():need(sha((ROOT/p).read_bytes())==hsh,'Input changed during dry-run: '+p)
    result=dict(plan_id='simple_atlas_growth_plan_001',status='PASS_STATIC_PLAN_AND_IN_MEMORY_DRY_RUN_ONLY',runtime_verified=False,production_candidate_built=False,game_assets_written=False,scope_binding_for_production='WAIT_FOR_PARENT_FINAL_SCOPE',input_sha256=seen,baseline=dict(records=878,atlas=[512,1024],cells_used=653,capacity=675,free=22,original225_source_preservation=True),current_demand=dict(audit_path=binding['audit_path'],audit_sha256=binding['audit_sha256'],catalog_records=463,proven_or_conditional_SIMPLE_records=len(primary),biography_profiles=9,biography_units=119,union=rep(demand),missing=rep(missing),retained_supply_not_pruned=True,needed_cells=686,existing_shortfall=11,current_projected_ABC_records=911),preferred_dimensions=[512,2048],options=options,saturation=saturation,negative_tests_rejected=rejected,tentative_demand=tentative,source_evidence=dict(original_SIMPLE_native_fields=list(original_fields),shared_native_bounded_ranges_rechecked=len(engine['machine_evidence']),shared_native_tables_rechecked=len(engine['tables']),observed_source_population=engine['observed_source_usage']['scope'],observed_named_TXDs=88,observed_textures=1737,observed_max_axes=[1024,1024],source_population_scan_repeated_this_run=False,source_population_report_sha256=PINS['work/analysis/ornate_atlas_expansion_001.json'],native_dimensions_uint16=True,selector19_returns4096=True,separate_conversion_clamp4096_not_native_path=True,actual_hardware_maximum=None),new_record_profile=dict(status='STATIC_PROPOSAL_NOT_PRODUCTION_ADOPTED',U='float32(x/(W-1)), float32((x+19)/(W-1))',V='float32(y/(H-1)), float32((y+24)/(H-1))',inherited='Keep all U bytes for512-wide; exactly divide both existing V values by2. Do not regenerate old records against2047.',metrics=[0,18,18],metric_height=23,allocation=[20,28],sample=[20,25],font_source_unchanged='Galmuri11 16px; future actual glyph raster validation still required',actual_sampling='W*U and H*V; endpoint denominators do not change this rule'),limits=['No UI, emulator, process, window, focus or input operation.','No font, ABC, native texture, TXD, JAM or ISO output; synthetic stress bytes existed only in memory.','Old source/candidates, canonical text, README/STATUS and old reports are unchanged.','No ORNATE asset touched. Its separately missing glyph is outside this task.','No production scope binding, translation acceptance, layout/readability, runtime loading, residency, GPU filtering or hardware2048 guarantee.','Independent decoder is reused from frozen independently authored SIMPLE002 verification; this new plan/checker is not a new independent human approval.','Source population dimensions are inherited pinned prior scan evidence, not a new ISO scan. Full original/current ISO hashes were not rerun.','Tentative110/16 authored texts are sensitivity analysis only. They are neither claimed as catalog members nor proven SIMPLE routes.','Total/free/peak memory unknown; doubled payload delta is only a conditional two-buffer staging+texture subtotal.'])
    return result,endpoints,allocation

def document(r):
    lines=['# SIMPLE atlas growth plan001','', '**Static plan and in-memory dry-run only. No production font was built.**','',
    '## Recommended branch','',
    'Use512x2048 as the first separately versioned engineering candidate after final scope binding. Keep all653 inherited20x28 allocations and their order. Its64 rows by25 columns give1600 cells. Current audit012 demand needs33 additions,686 total cells,914 spare. The old512x1024 arrangement is11 cells short. Its projected ABC has911 records and21892 bytes; empty cells do not add lookup records.','',
    'All878 inherited records, including fallback, retain metric/code bytes. At512x2048 each existing V is divided by2 exactly; every U byte remains unchanged. The original225 records are additionally compared directly with immutable256-high source. New V=oldV*1023/2047 is explicitly rejected. Both rational and binary32 W*U/H*V equality are required.','',
    '## Proven static contracts','',
    '- Original SIMPLE:512x256, line metric23,225 records. Native Xbox platform5, raster0x500, alpha1, depth32, one mip, kind4, compressed format15. This matches the native BC3 reader branch used by the ORNATE investigation, not ORNATE cell or metric geometry.',
    '- Native reader0x207220 widens uint16 dimensions, creates the compressed resource through0x1F2540/0x2BAA10, and reads stored mip bytes into its allocation. File fields alone do not establish safe maximum dimensions. Require stored payload=W*H exactly: an oversized copy is not safe.',
    '- Driver model0x2BF100 uses BSF dimension exponents through0x2BE9E0. Require power-of-two axes, format15, one mip.512x2048 has exponents9/11 and descriptor0x0B910F29. The modeled payload request is1048576 bytes plus a20-byte resource-object request.',
    '-24 prior bounded native-path ranges and six tables are rechecked against the pinned XBE bytes. A no1024-clamp observation on this joined path is not exhaustive CFG or GPU proof.',
    '- Prior pinned scan:88 named TXDs,1737 textures in176 root containers, maximum observed axis1024. No original2048 precedent. This dry-run rechecks the scan report identity, not the entire ISO population.',
    '- Selector19 returns4096; another image conversion routine clamps to4096. Those are engine facts, not a demonstrated native-compressed/hardware2048 or4096 capability. No theoretical GPU maximum is promoted to compatibility evidence.','',
    '## Options','',
    '|Dimensions|Cells|Free after686|BC3 bytes|Delta vs002|Preservation operation|','|---|---:|---:|---:|---:|---|']
    for o in r['options']:
        w,h=o['dimensions'];lines.append(f'|{w}x{h}|{o["append_cells"]}|{o["current_free"]}|{o["bc3_payload_bytes"]}|{o["payload_delta_vs_SIMPLE002"]:+}|{o["old_record_change"]}|')
    lines += ['', '512x2048 keeps the old compressed atlas as a524288-byte contiguous prefix and adds a transparent524288-byte extension. The1024x1024 alternative retains the old image at its origin by relocating each intact2048-byte BC3 block row into a4096-byte stride. It scales inherited U by1/2 and leaves V unchanged. Its preserved left-grid plus right region has1575 cells, not1600. This is an axis-specific fallback with the same memory cost, not a memory-saving option.512x4096 is representable in the static model but costs2MiB and is not justified as the first experiment.','',
    '## Planned write contract','',
    '1. Pin the final catalog, route audit, biographies, any accepted additional drafts, SIMPLE002 manifest and independent review. Derive sorted new demanded codepoints, preserve inherited slots0..652, append missing codepoints in sorted order. Do not prune retained supply or shorten prose.',
    '2. At512x2048, use x=(slot%25)*20 and y=256+(slot//25)*28. Slots653..674 finish old row26 at y984. Slot675 begins y1012 and crosses old1024; slot700 begins y1040 wholly below it. Last slot1599 is(480,2020), allocation ending2048. Actual sample height remains25, leaving a3-row gutter.',
    '3. Create new extension as transparent BC3 blocks. Existing whole payload remains byte-exact until declared new-cell writers are applied. A cell owns seven80-byte compressed row spans. Source expectation hashes, disjoint writes, exact output bounds and non-target bytes must be checked. Existing blank pixels may change only within those declared new slots; all878 inherited sampling-support RGBA regions must remain exactly equal.',
    '4. ABC edits: dimensions at+8/+12 as needed, both V float fields per inherited record for the tall option, max/count when adding records. Keep24-byte records, metric height23, per-glyph metrics and codepoints, sorted unique table, fallback0. All65536 uint16 lookups must agree with explicit mapping and fallback behavior. Required corpus must never fall back.',
    '5. Native edits: height at+106 (and width+104 only for the wide option), mip0 byte length+112, root chunk length+4, struct chunk length+16. Preserve names, format, platform, mip count, filter/address fields, extension and all other header bytes. Native length isW*H+128. Standalone one-texture TXD root length must agree. This isolated TXD is not a replacement for the73-texture global dictionary.',
    '6. Proposed NEW-record UV generation mirrors the historical per-dimension endpoint profile: x/511,(x+19)/511 and y/2047,(y+24)/2047 for512x2048. This is explicitly separate from inherited V/2. Support is always checked with512*U,2048*V. New letters must be rasterized from the pinned16px Galmuri source and independently checked for cmap coverage, nonempty ink, clipping, decoded binary ink mask, alpha loss and foreign neighbor ink. No actual newly demanded glyph has been rasterized in this plan.','',
    '## Dry-run and deep boundary evidence','',
    'All four geometries pass878 full sample-support preservations,3512 exact endpoint checks, independent full RGBA decoding versus Pillow, all65536 lookup cases and compressed source-row preservation. The preferred option is then stress-filled in memory with947 copies of a preserved cell under synthetic, non-translation codepoints. This produces1825 synthetic ABC records and6629 disjoint row writers. All947 cells are nonempty with no foreign sampled ink; all878 inherited support regions still match. Both the first crossing cell and cells deep in the new lower half are checked.','',
    'The saturated atlas checks slot1599 at(480,2020). A separate literal opaque-white4x4 diagnostic block at(508,2044) proves the static decoder reaches exact texel(511,2047), rather than pretending the natural bottom gutter of a letter proves the final row. Neither copied letters nor this non-letter marker were saved as assets. Runtime proof would require separately authorized probe artifacts and actual sampling of identified bottom-half/deep-end regions.','',
    'Mutation tests reject non-power-of-two geometry, exponent overflow, truncated native payload, an oversized stored length, ABC count mismatch, duplicate codes, overlapping/protected writes, wrong expected-source hashes, slot1600 and the old endpoint-ratio mistake.','',
    '## Memory and runtime boundary','',
    'From SIMPLE002 to512x2048, BC3 payload and modeled driver request increase524288 bytes. The unchanged-other-assets TXD staging extent increases the same amount. If normal staging and deserialized resource coexist, that two-buffer increment is1048576 bytes. It is not total peak memory. The4MiB decoded RGBA image is an offline check, not the compressed texture allocation. The20-byte resource object excludes allocator metadata. Highest-address argument0x07FFFFFF does not prove128MiB is available. Free/contiguous memory, fragmentation, simultaneous dictionaries, ORNATE and other resource lifetimes remain unknown.','',
    'When runtime work is permitted, hold an exact baseline and verify selected language/dictionary identity, allocation/upload success, actual dimensions/format/mips, lower-half and near-bottom samples, Latin/accented glyph regression, actual font styles/scales/backgrounds, and the most demanding frontend/level transitions across residency lifetime. A title-only pass or glyphs confined above1024 cannot establish the expanded region. No JAM/ISO integration is authorized by this plan.','',
    '## Tentative demand sensitivity','']
    for key,d in r['tentative_demand'].items():
        if key=='both_combined':lines.append(f'- Both: {d["additional_after_current717"]["count"]} further codepoints after current demand; conditional total{d["conditional_cells"]} cells, {d["conditional_free_2048"]} free; projected ABC{d["conditional_ABC_records"]} records.')
        else:lines.append(f'- {key}: {d["entries"]} authored entries; {d["additional_after_current717"]["count"]} further codepoints after current demand; conditional{d["conditional_cells_after_current"]} cells, {d["conditional_free_2048"]} free.')
    lines += ['', 'These110 description and16 combat texts remain separate sensitivity inputs. Exact missing sets, including non-Hangul punctuation, are in report.json. Only literal\\n tokens are excluded here, after verifying there are no other escapes. No claim is made that these drafts belong to current catalog011, have a proven SIMPLE route, are selected or approved. Final scope must be bound before any production candidate.','',
    '## Reproduction','',
    'Run python -B work/simple_atlas_growth_plan_001/dry_run.py --check from the project root. It reconstructs all simulated bytes in memory and compares reports exactly. --write is initial publication only and refuses existing outputs. All writes remain in this new directory. Report inputs name the exact files/hashes read; the source/current ISO was not rehashed by this dry-run. No UI, process/window/focus/input operations, existing-file edits or font/JAM/ISO outputs occur.']
    return ('\n'.join(lines)+'\n').encode('utf-8')

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    names=['report.json','endpoint_preservation.json','allocation_plan.json','PLAN.md']
    if a.write:need(all(not(HERE/n).exists() for n in names),'Refuse output collision')
    r,e,l=run();out=dict(zip(names,[js(r),js(e),js(l),document(r)]))
    for name,b in out.items():
        target=HERE/name
        if a.write:
            with target.open('xb') as f:f.write(b)
        need(target.read_bytes()==b,'Report reproducibility mismatch: '+name)
    print(json.dumps(dict(status=r['status'],current_missing=r['current_demand']['missing']['count'],capacity=1600,remaining_after_current=914,tentative_combined_cells=r['tentative_demand']['both_combined']['conditional_cells'],negative_tests=len(r['negative_tests_rejected']),hashes={n:sha(b) for n,b in out.items()}),indent=2))
if __name__=='__main__':main()
