"""File-only ORNATE capacity analysis; never emits or changes game assets.

--write publishes two new, collision-refusing analysis files.
--check recomputes them, including immutable ISO reads, and compares bytes.
Only this script's JSON/Markdown are writable. No UI or runtime inspection.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import argparse
import hashlib
import json
import math
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
OUT = 'work/analysis/ornate_atlas_expansion_001.json'
DOC = 'docs/ornate_atlas_expansion_001.md'
ISO_SHA = '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
DEMAND_SHA = 'c46691e0c187dd1f89f09193d060ce849e24b4becd487d4af189a46c4d3ec5e7'
ABC_SHA = '93dad7d728b1546a0f93badbc83edbc1933e5a082414072907f86c012053ac1b'
TXD_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
RANGES = [
 ('group_member_dispatch',0x1947a0,0x194914),
 ('dictionary_native_dispatch',0x1f54b0,0x1f5679),
 ('device_standard_table_request',0x1f1250,0x1f130f),
 ('device_descriptor_getter',0x200940,0x200946),
 ('device_descriptor_copy',0x200795,0x2007c0),
 ('device_standard_selector11',0x2008a8,0x2008c4),
 ('device_selector19_value4096',0x2008d9,0x2008ed),
 ('device_standard_table',0x200470,0x2006a1),
 ('native_xbox_texture_reader',0x207220,0x20749a),
 ('raster_constructor',0x1f2b10,0x1f2b9a),
 ('raster_format_flags',0x1f2230,0x1f24f5),
 ('raster_driver_constructor',0x1f26f0,0x1f2862),
 ('compressed_texture_creation',0x1f2540,0x1f2589),
 ('driver_texture_allocation',0x2baa10,0x2baac3),
 ('driver_texture_size_and_format',0x2bf100,0x2bf305),
 ('power_of_two_exponent_bsf',0x2be9e0,0x2be9ee),
 ('native_lock_wrapper',0x1f2ba0,0x1f2bcd),
 ('native_lock_pointer_path',0x1f1cd0,0x1f1f8c),
 ('native_unlock_path',0x1f1fe0,0x1f2124),
 ('game_texture_resource_accounting',0x19e8c0,0x19e9a4),
 ('raster_binding_resource_pointer',0x1fc410,0x1fc481),
 ('cached_texture_bind_flush',0x1fb270,0x1fb299),
 ('driver_texture_gpu_submission',0x2b9fa0,0x2ba154),
 ('separate_image_conversion_dimension_clamps',0x201dd0,0x201ef8),
]

def sha(data): return hashlib.sha256(data).hexdigest()
def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def js(value): return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def need(test,reason):
    if not test: raise ValueError(reason)
def u32(data,off): return struct.unpack_from('<I',data,off)[0]
def roundup(n,a): return (n+a-1)//a*a
def f32(v): return struct.unpack('<f',struct.pack('<f',v))[0]

def chunks(data,start,end):
    result=[]; pos=start
    while pos<end:
        need(pos+12<=end,'Short RenderWare header')
        typ,n,version=struct.unpack_from('<III',data,pos)
        need(pos+12+n<=end,'RenderWare chunk exceeds parent')
        result.append((pos,typ,n,version)); pos+=12+n
    need(pos==end,'RenderWare trailing bytes')
    return result

def textures(data):
    root=chunks(data,0,len(data));need(len(root)==1 and root[0][1]==22,'Not a dictionary')
    children=chunks(data,12,len(data));need(children[0][1:3]==(1,4),'Dictionary struct')
    count=struct.unpack_from('<H',data,children[0][0]+12)[0]; rows=[]
    for off,typ,n,version in children[1:]:
        if typ!=21:continue
        sub=chunks(data,off+12,off+12+n);need(sub[0][1]==1,'Native struct')
        p=sub[0][0]+12;end=p+sub[0][2]
        need(p+88<=end and u32(data,p)==5,'Xbox native header')
        w,h=struct.unpack_from('<HH',data,p+80)
        depth,levels,raster_type,fmt=struct.unpack_from('<4B',data,p+84)
        raster_format,alpha=struct.unpack_from('<II',data,p+72)
        cursor=p+88
        if raster_format&0x4000:cursor+=128
        elif raster_format&0x2000:cursor+=1024
        mip=[]
        for i in range(levels):
            need(cursor+4<=end,'Missing mip length')
            size=u32(data,cursor);cursor+=4
            need(cursor+size<=end,'Mip bytes outside struct')
            mw,mh=max(1,w>>i),max(1,h>>i)
            expected=((mw+3)//4)*((mh+3)//4)*(8 if fmt==12 else 16) if fmt in (12,14,15) else None
            if expected is not None:need(expected==size,'Compressed mip size mismatch')
            mip.append(dict(level=i,width=mw,height=mh,bytes=size,payload_offset=cursor))
            cursor+=size
        need(cursor==end,'Unexplained native struct remainder')
        rows.append(dict(name=data[p+8:p+40].split(b'\0')[0].decode('ascii'),
            native_offset=off,native_bytes=n+12,struct_offset=p,struct_bytes=sub[0][2],
            version_hex=hex(version),platform=5,raster_format=hex(raster_format),
            alpha_field=alpha,width=w,height=h,depth_field=depth,mip_count=levels,
            raster_type=raster_type,format_byte=hex(fmt),header_hex=data[p:p+88].hex(),
            mip_payloads=mip,native_sha256=sha(data[off:off+12+n])))
    need(len(rows)==count,'Texture count mismatch')
    return rows

def driver_size_format(width,height,format_property=8):
    """Static arithmetic model of the inspected one-mip format0x0F branch.

    The target uses BSF, not general log2 rounding. Require powers of two here.
    This predicts request/descriptor bytes, not GPU acceptance or allocation success.
    """
    need(width>=4 and height>=4 and width&(width-1)==0 and height&(height-1)==0,'POT BC3 dimensions')
    wu,hv=width.bit_length()-1,height.bit_length()-1
    need(wu<16 and hv<16,'Exponent would overlap packed fields')
    bits=format_property&0x3c
    size=(1<<(max(wu,2)+max(hv,2)))*bits//8
    word=((((((hv<<4)|wu)<<4)|1)<<8)|15)
    word=((((word<<4)|2)<<4)|9)
    need(((word>>20)&15)==wu and ((word>>24)&15)==hv,'Packed exponent roundtrip')
    return dict(width_exponent=wu,height_exponent=hv,depth_exponent=0,mips=1,
        payload_request_bytes=size,descriptor_format_hex=f'0x{word:08X}',descriptor_size_dword=0,
        driver_resource_object_request_bytes=20,allocation_alignment_argument=128,
        allocation_highest_address_argument='0x07FFFFFF',allocation_kernel_import_ordinal=166,
        allocation_success='UNKNOWN',gpu_acceptance='UNKNOWN')

def calculate_options(abc,need_count,source_txd_bytes,source_members,props):
    count=u32(abc,24);need(count==225,'Source record count')
    records=[abc[28+i*24:28+(i+1)*24] for i in range(count)]
    need(struct.unpack_from('<3I',abc,4)==(31,512,512),'Source ORNATE geometry')
    options=[]
    for width,height,regions,label in [
        (512,1024,[(0,512,512,512)],'current_geometry_only'),
        (512,2048,[(0,512,512,1536)],'preferred_next_static_candidate'),
        (1024,1024,[(512,0,512,512),(0,512,1024,512)],'same_payload_wider_alternative'),
        (512,4096,[(0,512,512,3584)],'larger_reserve_not_first_choice'),
    ]:
        rows=[];max_support=[-1,-1]
        for index,record in enumerate(records):
            coords=struct.unpack_from('<4f',record);cp=struct.unpack_from('<H',record,22)[0]
            for component,value in enumerate(coords):
                size=width if component%2==0 else height
                scaled=f32(value*512/size)
                old=Fraction(value)*512;new=Fraction(scaled)*size
                need(old==new,'Exact rational texel position changed')
                need(struct.pack('<f',f32(512*value))==struct.pack('<f',f32(size*scaled)),'Binary32 texel position changed')
                support=math.floor(512*value-.5)+1
                max_support[component%2]=max(max_support[component%2],support)
                need(support<512,'Original linear support reaches expanded edge')
                rows.append(dict(record=index,codepoint=f'U+{cp:04X}',component=('u0','v0','u1','v1')[component],
                    source_f32_hex=struct.pack('<f',value).hex(),planned_f32_hex=struct.pack('<f',scaled).hex(),
                    exact_old_times_dimension=str(old),exact_new_times_dimension=str(new)))
        cap=sum((w//28)*(h//36) for _,_,w,h in regions)
        payload=width*height;need(driver_size_format(width,height,props)['payload_request_bytes']==payload,'BC3 size model')
        abc_bytes=28+24*(225+need_count)
        sizes={m['name']:m['size'] for m in source_members}
        sizes['global_en.txd']=source_txd_bytes+payload-262144
        sizes['fe_font_ornate.abc']=abc_bytes
        sequential=[];cursor=4096
        for m in source_members:
            n=sizes[m['name']]
            sequential.append(dict(name=m['name'],logical_bytes=n,offset=cursor,absolute_sector=cursor//2048,rounded_bytes=roundup(n,2048)))
            cursor+=roundup(n,2048)
        tex_delta_vs002=payload-524288
        options.append(dict(label=label,width=width,height=height,cell_width=28,cell_height=36,
            sample_height=33,metric_height=31,regions=[dict(x=x,y=y,width=w,height=h,capacity=(w//28)*(h//36)) for x,y,w,h in regions],
            appended_capacity=cap,current_demand009_appended_cells=need_count,unallocated_cells=cap-need_count,
            bc3_payload_bytes=payload,native_texture_bytes=payload+128,
            bc3_delta_vs_original=payload-262144,bc3_delta_vs_candidate002=tex_delta_vs002,
            abc_records_at_demand009=225+need_count,abc_bytes_at_demand009=abc_bytes,
            abc_delta_vs_candidate002=abc_bytes-8860,abc_delta_vs_original=abc_bytes-len(abc),
            source_u_scale=f'512/{width}',source_v_scale=f'512/{height}',
            exact_endpoint_checks=len(rows),source_max_linear_support_xy=max_support,
            source_bc3_bytes_to_preserve=262144,source_bc3_layout='contiguous prefix' if width==512 else '128 old block rows re-strided from128 to256 blocks; old512×512 at origin',
            old_source_endpoint_evidence=rows,driver_model=driver_size_format(width,height,props),
            game_resource_counter_bytes=roundup(payload,4096),game_resource_counter_delta_vs002=tex_delta_vs002,
            staged_txd_delta_vs002_same_other_assets=tex_delta_vs002,
            conditional_coexisting_staging_plus_payload_delta_vs002=2*tex_delta_vs002,
            total_runtime_peak_bytes=None,available_contiguous_memory_bytes=None,
            source_group_ornate_only_simulation=dict(final_bytes=cursor,delta_vs_original=cursor-2115584,
                payload_header_field=cursor-4096,member_count=len(sequential),members=sequential,
                scope='Hypothetical ORNATE-only source group, unchanged other fonts/text; no group written.')))
    return options

def build():
    inputs={}; cached={}
    def read(path,expected=None):
        data=(ROOT/path).read_bytes();h=sha(data)
        if expected:need(h==expected,'Pinned input changed: '+path)
        if path in inputs:need(inputs[path]==h,'Input changed during read: '+path)
        inputs[path]=h;cached[path]=data;return data
    source_profile=json.loads(read('workspace/config/source_profile.json'))
    need(source_profile['source']['sha256']==ISO_SHA,'Source identity')
    inv=json.loads(read('work/analysis/disc_inventory.json'))
    population=json.loads(read('work/analysis/text_population_survey_001.json'))
    demand=json.loads(read('work/analysis/ui_font_requirements_009.json',DEMAND_SHA))
    need((demand['unique_draft_count'],demand['known_consumer_draft_count'],demand['unresolved_consumer_draft_count'])==(318,305,13),'Demand scope')
    need(demand['human_approval_count']==0 and not demand['runtime_verified'],'Demand approval/runtime state')
    # Pin every dependency already named by demand009; do not discover/include new drafts.
    for p,h in demand['source_hashes'].items():read(p,h['sha256'] if isinstance(h,dict) else h)
    for p in ['docs/font_asset_loading_001.md','docs/font_sampling_review_001.md','docs/jam_loading_constraints_001.md',
              'docs/expanded_font_candidates_002.md','workspace/scripts/build_expanded_font_candidates_002.py',
              'work/analysis/font_asset_loading_001.json','work/analysis/font_sampling_review_001.json',
              'work/analysis/jam_loading_constraints_001.json','work/font_expanded_candidates_002/verification.json']:
        read(p)
    abc=read('extracted/jam/global_en/fe_font_ornate.abc',ABC_SHA)
    txd=read('extracted/jam/global_en/global_en.txd',TXD_SHA)
    old=read('work/font_expanded_candidates_002/ornate/fe_font_ornate.abc')
    read('work/font_expanded_candidates_002/ornate/fe_font_ornate.native_texture.bin')
    read(str(Path(__file__).relative_to(ROOT)).replace('\\','/'))
    need(len(old)==8860 and u32(old,24)==368,'Comparison ORNATE candidate002')
    requested=set(ord(c) for c in demand['per_font_requirements']['FONT_ORNATE']['demand']['characters'])
    original_codes={struct.unpack_from('<H',abc,28+i*24+22)[0] for i in range(1,u32(abc,24))}
    current_codes={struct.unpack_from('<H',old,28+i*24+22)[0] for i in range(1,u32(old,24))}
    additions=requested-original_codes
    need(len(additions)==244 and len(requested-current_codes)==101,'Current demand coverage')
    need(current_codes<=original_codes|additions,'Source/candidate glyph regression')
    xbe=read('extracted/disc/default.xbe',XBE_SHA);base=u32(xbe,0x104)
    sections=[struct.unpack_from('<9I',xbe,u32(xbe,0x120)-base+56*i) for i in range(u32(xbe,0x11c))]
    def off(v,n=1):
        s=next(s for s in sections if s[1]<=v and v+n<=s[1]+s[4]);return s[3]+v-s[1]
    decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    machine=[]
    for name,start,end in RANGES:
        raw=xbe[off(start,end-start):off(start,end-start)+end-start];ins=list(decoder.disasm(raw,start))
        need(sum(i.size for i in ins)==len(raw),'Incomplete bounded decode: '+name)
        machine.append(dict(id=name,start=hex(start),end_exclusive=hex(end),file_offset=off(start),bytes_hex=raw.hex(),
            instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
    tables=[]
    for name,v,n in [('device_descriptor',0x344e40,14),('device_selector_jump_table',0x2008f0,20),
                     ('raster_type_constructor_jump_table',0x1f2864,6),('raster_type_format_jump_table',0x1f24f8,6),
                     ('raster_type_lock_jump_table',0x1f1fbc,6),('raster_type_unlock_jump_table',0x1f2124,6)]:
        raw=xbe[off(v,n*4):off(v,n*4)+n*4]
        tables.append(dict(id=name,va=hex(v),file_offset=off(v),bytes_hex=raw.hex(),values=[hex(x) for x in struct.unpack('<'+'I'*n,raw)]))
    props=xbe[off(0x2c83d8)+15]
    need(props==8 and u32(xbe,off(0x2d2ca8))==0x800000a6,'Driver format/allocation identity')
    need(u32(xbe,off(0x2008f0)+19*4)==0x2008d9,'Selector19 join')
    need(u32(xbe,off(0x344e40)+4)==0x2006b0,'Device callback')
    source_iso=ROOT/population['source']['path'];before=source_iso.stat()
    need(before.st_size==3478323200 and digest(source_iso)==ISO_SHA,'Immutable source ISO')
    inventory_by_path={e['path']:e for e in inv['entries']}
    texture_files=[];alltextures=[];source_members=None
    need(len(population['containers'])==176,'Root container denominator')
    with source_iso.open('rb') as f:
        for c in population['containers']:
            e=inventory_by_path[c['container']];f.seek(e['directory_entry_offset']);de=f.read(14)
            sector,size=struct.unpack_from('<II',de,4);name=f.read(de[13]).decode('ascii')
            need(sector*2048==c['iso_offset'] and size==c['size'] and name==c['container'],'Directory join')
            f.seek(c['iso_offset']);header=f.read(c['payload_start'])
            need(sha(header)==c['header_sha256'] and header[:4]==b'JAM1','Group header identity')
            need(u32(header,0x220)==len(c['members']),'Member count')
            for m in c['members']:
                rec=struct.unpack_from('<7I',header,m['record_offset'])
                namepos=m['record_offset']+rec[1]
                mn=header[namepos:header.index(b'\0',namepos)].decode('ascii')
                need(mn==m['name'] and rec[2]*2048==m['offset'] and rec[3]==m['size'],'Member join')
                if not mn.lower().endswith('.txd'):continue
                f.seek(c['iso_offset']+m['offset']);data=f.read(m['size']);need(len(data)==m['size'],'Short TXD')
                tr=textures(data)
                texture_files.append(dict(container=c['container'],member=mn,iso_offset=c['iso_offset']+m['offset'],
                    bytes=len(data),sha256=sha(data),texture_count=len(tr)))
                alltextures.extend(dict(container=c['container'],member=mn,**t) for t in tr)
                if c['container']=='global_en.group':need(data==txd,'Extracted TXD differs from original ISO')
            if c['container']=='global_en.group':
                source_members=c['members'];need(c['payload_start']==4096 and c['size']==2115584,'Source group baseline')
                member=next(m for m in c['members'] if m['name']=='fe_font_ornate.abc')
                f.seek(c['iso_offset']+member['offset']);need(f.read(member['size'])==abc,'ABC differs from ISO')
    need(len(texture_files)==88 and len(alltextures)==1737,'TXD population changed')
    source_ornate=next(t for t in textures(txd) if t['name']=='fe_font_ornate')
    need((source_ornate['native_offset'],source_ornate['width'],source_ornate['height'],source_ornate['format_byte'],source_ornate['mip_count'])==(1205916,512,512,'0xf',1),'Source ORNATE native contract')
    need(source_ornate['mip_payloads'][0]['bytes']==262144,'Source BC3 payload')
    options=calculate_options(abc,len(additions),len(txd),source_members,props)
    # Negative cases make the static sizing model fail closed on non-POT/undersized inputs.
    rejected=[]
    for pair in [(512,1536),(500,2048),(512,0),(2,2048),(65536,512)]:
        try:driver_size_format(*pair,props)
        except ValueError:rejected.append(list(pair))
        else:raise ValueError('Invalid dimensions accepted')
    need(digest(source_iso)==ISO_SHA and source_iso.stat().st_mtime_ns==before.st_mtime_ns,'ISO changed during analysis')
    for p,h in inputs.items():need(digest(ROOT/p)==h,'Input changed during analysis: '+p)
    result=dict(schema_version=1,audit_id='ornate_atlas_expansion_001',status='STATIC_DESIGN_ASSESSMENT_ONLY',
        runtime_verified=False,gpu_compatibility_verified=False,resource_budget_verified=False,
        authored_or_changed_game_assets=False,translation_wording_changed=False,new_miniseries54_included=False,
        demand=dict(path='work/analysis/ui_font_requirements_009.json',sha256=DEMAND_SHA,drafts=318,
            static_or_conditional_family_records=305,unresolved_family_records=13,ornate_records=192,
            ornate_hangul_cells=244,current_candidate002_cells=143,missing101=101,baseline_capacity=252,baseline_remaining=8,
            unknown='Unresolved13, separate54 drafts under review, future corpus and runtime insertions are not allocated.'),
        source=dict(iso_path=str(source_iso.relative_to(ROOT)),iso_sha256_before=ISO_SHA,iso_sha256_after=ISO_SHA,
            xbe_sha256=XBE_SHA,abc_sha256=ABC_SHA,txd_sha256=TXD_SHA,ornate_texture=source_ornate),
        input_sha256=inputs,decoder=dict(name='capstone',version=capstone.__version__),
        native_header_fields=dict(offset_basis='Xbox native struct payload; add24 for offsets within native chunk',
            platform=[0,'uint32',5],filter_address=[4,'uint32','preserve'],name=[8,32,'fe_font_ornate'],
            mask_name=[40,32,'preserve'],raster_format=[72,'uint32',1280],alpha_field=[76,'uint32',1],
            width=[80,'uint16',512],height=[82,'uint16',512],depth=[84,'uint8',32],mips=[85,'uint8',1],
            raster_type=[86,'uint8',4],compressed_format=[87,'uint8',15],mip0_length=[88,'uint32',262144],
            mip0_data=[92,262144,'BC3/DXT5 block data']),
        observed_source_usage=dict(scope='Every named TXD in176 root JAM .group/.level containers; demos, other extensions, embedded/non-TXD textures excluded.',
            txd_files=len(texture_files),textures=len(alltextures),payload_file_bytes=sum(t['bytes'] for t in texture_files),
            maximum_width=max(t['width'] for t in alltextures),maximum_height=max(t['height'] for t in alltextures),
            dimension_counts=[dict(width=w,height=h,count=n) for (w,h),n in sorted(Counter((t['width'],t['height']) for t in alltextures).items())],
            at_least1024=[t for t in alltextures if max(t['width'],t['height'])>=1024],files=texture_files,textures_detail=alltextures),
        proposed_options=options,machine_evidence=machine,tables=tables,
        driver_format_property=dict(va='0x2C83E7',byte=props,bits_per_texel=props&0x3c),
        negative_model_cases_rejected=rejected,
        limits=[
            '16-bit native dimensions and packed exponent representability are serialization facts, not maximum supported hardware dimensions.',
            'Device selector19 returns4096 and a separate image-conversion path clamps axes to4096. The native compressed path does not call that image-conversion function; no1024 clamp was found in the joined native path.',
            'Root source assets reach1024, not2048. No original2048 precedent or successful2048 allocation/render is claimed.',
            'The driver requests exact BC3 bytes plus a20-byte resource header. Allocator metadata, fragmentation, other resident assets, duplicate dictionaries and total peak/free memory are unknown.',
            'Staging and transformed texture allocations overlap on the normal type0 JAM consumer.2×payload delta is a conditional two-buffer subtotal, not a measured or complete peak-memory delta.',
            'Current demands are not a finished-corpus bound. New54 drafts and unresolved13 font paths are intentionally excluded.',
            'Source metrics and sample coordinates can be exactly preserved. New-glyph endpoint-denominator convention, guards, rendering and layout still require their own validation.',
            'Bounded decoding is not whole-program control-flow or exhaustive-writer proof. Device initialization, language/residency and GPU execution were not observed.',
            'No font, ABC, TXD, INF, JAM or ISO was produced/changed; no UI, window, focus, input, process or emulator operation occurred.'])
    return result

def markdown(r):
    lines=['# ORNATE atlas expansion001: static capacity decision','',
        '## Finding','',
        '**512×2048 is the lowest-change next engineering option, not a compatible or approved build.** It provides756 appended28×36 cells. Pinned demand009 needs244, leaving512 geometrical cells. Compared with the unchanged512×1024 candidate002, the BC3 payload and driver allocation request each grow by524,288 bytes (512KiB). No prose shortening or glyph-size change is needed for that pinned demand.','',
        'The54 separately authored miniseries drafts, thirteen unresolved font-family records, future corpus and runtime insertion values are deliberately not folded into this count.318 drafts,305 conditional/static family records and13 unresolved remain the evidence denominator. None is human-approved by this report.','',
        '## Actual source and loader','',
        'Original English ORNATE is512×512, metric height31,225 ABC records of24 bytes, native format0x0F, one mip, raster format0x500, alpha field1, depth field32 and raster type4. The compressed payload is262,144 bytes, not width×height×4. Native chunk overhead is128 bytes, including the empty12-byte extension. Header field offsets and source bytes are in JSON.','',
        'Type4 JAM member →0x1947BC stream setup →dictionary reader0x1F54B0 →standard callback[0x393730]. Device setup0x1F12C9 requests29 standard functions at0x3936C8; selector11 at0x2008A8 calls0x200470, which installs native reader0x207220 at index26. The device descriptor0x344E40 binds system callback0x2006B0. These are inspected setup edges, not observed bootstrap state.','',
        'Native reader0x207220 validates platform5 and version, reads72+16 header bytes, widens uint16 width/height into the raster constructor, and follows the nonzero-format branch. It temporarily sets do-not-allocate flag0x80, creates the raster, then calls0x1F2540 with the stored compressed format and mip count.0x1F2540 passes width,height,depth1,mips1,format15 to0x2BAA10. No height1024 clamp occurs on this joined compressed path.','',
        '0x2BF100 computes compressed sizing from dimension exponents. Its helper0x2BE9E0 uses BSF, so power-of-two inputs must remain a contract; non-power-of-two dimensions are not a safe alternative. Format15 has property byte8 at0x2C83E7, giving8bits/texel. The proposed exponents9 and11 and single-mip descriptor are representable. This is a static request/descriptor calculation, not hardware acceptance.','',
        'The reader locks each mip with flags9, reads its32-bit stored byte count directly into the locked resource, and unlocks. Compressed-format checks skip the uncompressed conversion buffer/transform in the inspected lock/unlock paths. The size must equal the driver allocation: the inspected native copy does not establish a defensive check against an oversized stored payload.','',
        'The raster extension holds the allocated resource.0x1FC410 caches it at0x393620;0x1FB270 flushes through0x2B9FA0. At0x2BA05C the driver copies resource+0xC (the dimension/format word) and resource+4 (data address) to the push buffer. No further1024 clamp is visible in this inspected submission path. Actual GPU execution is unobserved.','',
        '## Limits versus observed usage','',
        '- Native width/height fields are uint16. That is a file-format limit, not a supported texture-size promise.',
        '- Device selector19 returns4096 at0x2008D9. A separate image-to-raster conversion routine0x201DD0 clamps axes to4096. This is target-engine evidence for a4096 design boundary, but this report does not turn it into a proven native BC3/GPU limit. The compressed native path does not call that conversion routine.',
        '- An independent source-ISO scan joins all176 root group/level directory records, then parses all88 named TXDs and1,737 textures. Maximum observed width and height are1024. Eight textures have an axis1024; all are format15, with9 or10 mips. There is no2048 precedent in this declared population.',
        '- Demos, other containers/extensions and unnamed embedded textures are excluded. Observed use is not a hardware maximum.',
        '- No platform-memory total, safe VRAM budget, free contiguous memory or peak-residency budget is invented. No proprietary SDK source or online specification is required for the recorded target-byte facts.','',
        '## Options and byte costs','',
        '|Option|Appended cells|Free after244|BC3 bytes|Native bytes|BC3 delta vs002|Old U,V|',
        '|---|---:|---:|---:|---:|---:|---|']
    for o in r['proposed_options']:
        lines.append(f"|{o['width']}×{o['height']}|{o['appended_capacity']}|{o['unallocated_cells']}|{o['bc3_payload_bytes']:,}|{o['native_texture_bytes']:,}|{o['bc3_delta_vs_candidate002']:+,}|{o['source_u_scale']}, {o['source_v_scale']}|")
    lines += ['',
        '512×2048 appends one1536-row region below the immutable512×512 source.512×1024 is the current geometry only; a244-glyph version has not been built.1024×1024 has the same payload/capacity when using a512×512 right region plus1024×512 lower region, but it requires both U and V scaling and re-striding old BC3 block rows.512×4096 buys substantially more reserve at2MiB payload and approaches the target4096 boundary; it is not justified as the first experiment by the present244-cell demand.','',
        'The demand009-only ABC would contain469 records and11,284 bytes at every option, versus368 records/8,860 bytes in candidate002: +101 records/+2,424 logical bytes. It is5,856 bytes larger than the immutable source ABC. Empty atlas cells consume no lookup records. Keep uint16 codepoint identity, sorted explicit records, fallback0,24-byte stride and existing31-pixel metric height.','',
        'The game resource accountant0x19E8C0 sums mip width×height for format15 and rounds to4096. All listed one-mip payloads are already4096-aligned, so its isolated ORNATE resource-counter delta is the same as the BC3 delta. This counter is not complete real process memory.','',
        '0x2BAA10 requests a20-byte resource object and the computed payload through kernel import ordinal166, with128-byte alignment and upper-address argument0x07FFFFFF. That address argument is not evidence that128MiB is available. Allocation can fail, and actual allocator overhead/page policy and fragmentation are unknown. Neither the native depth value32 nor an offline RGBA preview means a4×RGBA texture is allocated on this compressed path.','',
        'With all other assets fixed, moving from the candidate002 texture geometry to512×2048 increases the rounded TXD staging extent by512KiB and its texture payload request by512KiB. The normal type0 loader retains staging until deserialization returns, so those two larger buffers overlap: a conditional1MiB two-buffer increment. This is not the total peak-memory delta or a safe-memory claim. Other staged members, fonts, level textures, caches and simultaneous dictionaries are unmeasured.','',
        '## Exact preservation and build contract','',
        'For every old endpoint, require newWidth×newU=512×sourceU and newHeight×newV=512×sourceV, both as exact rationals and binary32 products. The script checks900 endpoints per option directly from immutable ABC bytes. For512×2048, U is unchanged and V is sourceV/4, not an incremental candidate rescale and not V×511/2047. Metric/code bytes are to remain untouched.','',
        'Old linear-filter support reaches at most column507,row366, safely inside the preserved512×512 source region; top/left clamp boundaries remain unchanged. The static coordinate proof therefore does not cross into appended pixels. Preserve all262,144 source BC3 bytes. A wider option must relocate intact16-byte blocks by block-row, not concatenate the original stream as a full-width prefix. No pixel regeneration, raster resizing or new source-glyph packing is allowed.','',
        'For new glyphs retain the current24px Galmuri raster source,28×36 allocation,33px sample height,31px font metric,draw origin(2,5) and advance26 unless a separate reviewed design changes them. The current endpoint-denominator UV convention for new glyphs is still unverified: original H×V preservation does not validate new sampling bounds or gutters. Before any candidate build, independently define/check those normalized texel bounds, clipping, nonempty ink and filter support.','',
        'Future construction must derive the complete sorted repertoire deterministically from an explicitly pinned demand, fail on missing mappings/ink/capacity, and never use the thirteen unknown paths or54 pending drafts as proven ORNATE demand. Do not reclaim source pixels/unused-looking cells or shrink wording to avoid an unresolved resource question.','',
        'Native edits, if later built, are limited to declared dimensions, payload length and both enclosing native chunk lengths, plus outer TXD length. Preserve platform, format, mip count, filter/address fields, names, extension and other native header bytes. The512-wide option keeps source compressed bytes at their original payload offsets.','',
        'JAM type0 must stay sequential in directory order with2,048-byte padding. Recompute logical member sizes, absolute sectors, payload extent and every subsequent member offset. Do not resurrect append-only layout. JSON gives an ORNATE-only source-group simulation for each option; this is not the current UI63/ISO003 layout, and no JAM or ISO was written.','',
        '## Next discriminating question','',
        'Once runtime work is explicitly permitted and a separately versioned candidate satisfies the static contracts: can the selected-language global dictionary allocate and sample the512×2048 format15 resource, including bottom-half glyphs, throughout the most memory-demanding applicable frontend/level transitions while preserving old Latin/accented glyphs, Korean layout and other resident resources? Capture actual allocation/residency, failure behavior and transitions against the fixed baseline. A title-screen-only pass cannot answer peak-lifetime feasibility.','',
        'The current 244 dense-packed additions all fit below row 1024: their last 33-pixel sample ends at row 1013 exclusive. Merely seeing those glyphs cannot prove the added lower half is sampled. A later authorized boundary probe must deliberately place an identified test glyph above row 1023, including near the new bottom edge, or otherwise verify those exact resource rows. That probe is separate from normal corpus placement and has not been built.','',
        'If the larger height fails but allocation headroom is adequate, the equal-payload1024×1024 layout discriminates an axis-specific consumer issue. If allocation fails under the same residency, changing aspect ratio does not save memory; reconsider residency/representation only with evidence. Neither choice authorizes prose loss.','',
        '## Reproduce and limits','',
        '`python -B workspace/scripts/assess_ornate_atlas_expansion_001.py --check` recomputes the report read-only. `--write` is initial publication only and refuses collisions. The script independently parses source headers/mips, verifies the full ISO SHA before/after, rereads demand009 dependencies, hashes every inspected TXD and verifies exact XBE machine bytes. It emits only this Markdown and the JSON, never font/INF/JAM/ISO assets.','',
        '24 gap-free bounded instruction ranges, pointer/jump tables, every source TXD texture header, mip extents, option arithmetic and source endpoint proofs are in `work/analysis/ornate_atlas_expansion_001.json`. Bounded decoding is not exhaustive CFG/writer discovery. No UI/emulator/input/window/focus/process operation, live memory inspection, compatibility approval or translation approval occurred.','',
        f"XBE SHA-256: `{XBE_SHA}`. Demand009 SHA-256: `{DEMAND_SHA}`."]
    return ('\n'.join(lines)+'\n').encode('utf-8')

def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.write:
        for p in (OUT,DOC):need(not (ROOT/p).exists(),'Refuse output collision: '+p)
    r=build();outputs={OUT:js(r),DOC:markdown(r)}
    for path,data in outputs.items():
        p=ROOT/path
        if a.write:
            with p.open('xb') as f:f.write(data)
        need(p.read_bytes()==data,'Report differs: '+path)
    print(json.dumps(dict(status='verified',mode='write' if a.write else 'check',
        input_files=len(r['input_sha256']),source_txd_files=r['observed_source_usage']['txd_files'],
        source_textures=r['observed_source_usage']['textures'],bounded_machine_ranges=len(r['machine_evidence']),
        preferred={k:r['proposed_options'][1][k] for k in ['width','height','appended_capacity','unallocated_cells','bc3_payload_bytes','bc3_delta_vs_candidate002']},
        output_sha256={p:sha(data) for p,data in outputs.items()}),indent=2))

if __name__=='__main__':main()
