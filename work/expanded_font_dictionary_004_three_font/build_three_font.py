"""Separate three-font local development option. Always rebuilds from immutable source."""
import argparse
import copy
import importlib.util
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('frozen_two_font',ROOT/'work/expanded_font_dictionary_004_two_font/build_dictionary.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
TARGETS={'fe_font_ornate':61,'fe_font_simple':68,'fe_font_system':47}
SYSTEM_MANIFEST_SHA='da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79'
SYSTEM_ABC_SHA='5bd9d7e8209d4fa464c7f17060696b807e1b7d1c928fa98b9f61be3bb2efbede'
SYSTEM_NATIVE_SHA='dbf7516d28a4007c45f5da30196ec751a7d9f7340f7b1fac5b865a36c340bbbd'

def system_native(before,after):
    src,dst=b.native(before),b.native(after)
    b.require(src['name']==dst['name']=='fe_font_system','SYSTEM texture identity')
    b.require((src['width'],src['height'])==(512,256) and (dst['width'],dst['height'])==(512,512),'SYSTEM source/candidate dimensions')
    b.require(b.sha(after)==SYSTEM_NATIVE_SHA,'SYSTEM candidate native pin')
    for a,z in [(0,4),(8,16),(20,106),(108,112)]:b.require(before[a:z]==after[a:z],'SYSTEM native protected header')
    b.require(before[-12:]==after[-12:] and before[116:-12]==after[116:116+src['payload_size']],'SYSTEM old pixels/extension')
    return dst

def plan(source,replacements):
    children,textures=b.dictionary(source)
    b.require(set(replacements)==set(TARGETS),'All and only three target fonts required')
    names={t['start']:t['name'] for t in textures}
    for name,index in TARGETS.items():b.require(textures[index]['name']==name,'Three-font source order/name')
    output_offset=12;spans=[]
    for child in children:
        a,z=child['start'],child['end'];before=source[a:z];name=names.get(a);after=replacements.get(name,before)
        if name in replacements:
            if name=='fe_font_system':system_native(before,after)
            else:b.check_replacement(before,after,name)
        spans.append(dict(source_offset=a,source_size=len(before),output_offset=output_offset,output_size=len(after),name=name,
                          mode='replace_native' if name in replacements else 'copy_source',source_sha256=b.sha(before),output_sha256=b.sha(after)))
        output_offset+=len(after)
    header=source[:4]+struct.pack('<I',output_offset-12)+source[8:12]
    return [dict(source_offset=0,source_size=12,output_offset=0,output_size=12,name=None,mode='root_length',
                 source_sha256=b.sha(source[:12]),output_sha256=b.sha(header),before_hex=source[:12].hex(),after_hex=header.hex())]+spans

def assemble(source,replacements,writes):
    b.require(writes==plan(source,replacements),'Three-font plan identity')
    output=bytearray();sc=oc=0
    for w in writes:
        b.require(w['source_offset']==sc and w['output_offset']==oc,'Three-font plan gap/overlap')
        before=source[sc:sc+w['source_size']]
        if w['mode']=='root_length':after=bytes.fromhex(w['after_hex'])
        elif w['mode']=='replace_native':after=replacements[w['name']]
        else:after=before
        b.require(len(before)==w['source_size'] and len(after)==w['output_size'],'Three-font writer bounds')
        b.require(b.sha(before)==w['source_sha256'] and b.sha(after)==w['output_sha256'],'Three-font writer hashes')
        output.extend(after);sc+=len(before);oc+=len(after)
    b.require(sc==len(source) and oc==len(output),'Three-font final tail')
    output=bytes(output);verify(source,output,replacements,writes)
    return output

def verify(source,output,replacements,writes):
    b.require(writes==plan(source,replacements),'Three-font source-derived plan')
    a,old=b.dictionary(source);z,new=b.dictionary(output)
    b.require([x['name'] for x in old]==[x['name'] for x in new],'Three-font order')
    b.require(output[:12]==bytes.fromhex(writes[0]['after_hex']),'Three-font root bytes')
    inverse=bytearray(source[:12]);changed=[]
    for oc,nc,w in zip(a,z,writes[1:]):
        before=source[oc['start']:oc['end']];after=output[nc['start']:nc['end']]
        b.require(w['source_offset']==oc['start'] and w['output_offset']==nc['start'],'Three-font planned offsets')
        expected=replacements.get(w['name'],before)
        b.require(after==expected and b.sha(after)==w['output_sha256'],'Three-font unexplained final difference')
        if before!=after:changed.append(w['name'])
        inverse.extend(before)
    b.require(set(changed)==set(TARGETS) and bytes(inverse)==source,'Three-font exact change set/source inverse')

def validate_system(binding,source_native):
    rec=binding['families']['system'];inputs=binding['inputs']
    manifest_raw=b.checked(rec['manifest_path'],inputs[rec['manifest_path']]);b.require(b.sha(manifest_raw)==SYSTEM_MANIFEST_SHA,'SYSTEM manifest pin')
    manifest=json.loads(manifest_raw);fm=manifest['families']['system']
    review_raw=b.checked(rec['independent_review_path'],inputs[rec['independent_review_path']]);review=json.loads(review_raw)
    b.require(review['status'].startswith('PASS'),'SYSTEM separate review pending/failed')
    b.require(SYSTEM_MANIFEST_SHA.encode() in review_raw and SYSTEM_ABC_SHA.encode() in review_raw,'SYSTEM review artifact binding')
    payloads={}
    for name,meta in fm['outputs'].items():
        path=rec['asset_dir']+'/'+name
        data=b.checked(path,inputs[path]);b.require(len(data)==meta['bytes'] and b.sha(data)==meta['sha256'],'SYSTEM payload manifest mismatch');payloads[name]=data
    abc=payloads['fe_font_system.abc'];native=payloads['fe_font_system.native_texture.bin'];b.require(b.sha(abc)==SYSTEM_ABC_SHA,'SYSTEM ABC pin')
    ni=system_native(source_native,native);b.require(payloads['atlas.bc3']==native[116:-12],'SYSTEM BC3/native mismatch')
    rows,codes=b.abc(abc);b.require(len(rows)==303 and struct.unpack_from('<II',abc,8)==(512,512),'SYSTEM ABC geometry/count')
    source_abc=b.checked('extracted/jam/global_en/fe_font_system.abc',inputs['extracted/jam/global_en/fe_font_system.abc']);oldrows,oldcodes=b.abc(source_abc)
    b.require(len(oldrows)==225,'SYSTEM original population')
    b.require(abc[:12]==source_abc[:12] and abc[16:22]==source_abc[16:22],'SYSTEM original protected ABC header')
    for old,row in zip(oldrows,rows[:225]):
        b.require(old[:4]+old[8:12]+old[16:]==row[:4]+row[8:12]+row[16:],'SYSTEM original glyph U/metric/code')
        for p in (4,12):
            ov=struct.unpack_from('<f',old,p)[0];nv=struct.unpack_from('<f',row,p)[0]
            b.require(row[p:p+4]==struct.pack('<f',ov/2) and 256*ov==512*nv,'SYSTEM original actual H*V')
    maps=json.loads(payloads['glyph_map.json']);codepoints=[m['codepoint'] for m in maps]
    b.require(len(codepoints)==len(set(codepoints))==78 and set(codes)==set(range(32,256))|set(codepoints),'SYSTEM ABC/glyph-map populations')
    for g in maps:
        cp=g['codepoint'];x,y,w,h=g['sample'];b.require(g['character']==chr(cp),'SYSTEM character/map')
        b.require(codes[cp][:16]==struct.pack('<4f',x/511,y/511,(x+w-1)/511,(y+h-1)/511),'SYSTEM map/UV bytes')
    audit_path='work/analysis/ui_font_requirements_014.json';audit=json.loads(b.checked(audit_path,inputs[audit_path]));demand=audit['per_font_requirements']['FONT_SYSTEM']
    needs={int(x[2:],16) for x in demand['demand']['codepoints']}
    b.require(demand['primary_record_count']==6 and len(needs)==90 and needs<=set(codes),'SYSTEM current six-warning demand')
    b.require(needs==set(fm['required_codepoints']),'SYSTEM current/historical exact demand')
    entries=[e for e in audit['entries'] if 'FONT_SYSTEM' in e['required_font_families']]
    b.require(len(entries)==6 and sorted(e['wording_id'] for e in entries)==sorted(demand['wording_ids']),'SYSTEM warning identities')
    b.require(set().union(*[{int(cp[2:],16) for cp in e['rendered_glyph_repertoire']['codepoints']} for e in entries])==needs,'SYSTEM warning repertoire union')
    return payloads,dict(records=303,appended_map_cells=78,demand_codepoints=90,current_warning_records=6,missing=0,native=ni,
                        abc_sha256=b.sha(abc),abc_bytes=len(abc),original_HV_endpoints_verified=450,
                        reused_candidate='font_expanded_candidates_002/system',review_path=rec['independent_review_path'],
                        review_sha256=inputs[rec['independent_review_path']],historical_manifest_sha256=SYSTEM_MANIFEST_SHA)

def build(binding):
    b.require(binding['status']=='FINAL004_INPUTS_INDEPENDENTLY_REVIEWED','Final independent reviews required')
    # This validates both004 families but emits nothing and is not the source for the3-font dictionary.
    _,two_report=b.build(binding)
    source,group=b.bind_source();_,textures=b.dictionary(source);source_by_name={t['name']:source[t['start']:t['end']] for t in textures}
    system,system_info=validate_system(binding,source_by_name['fe_font_system'])
    replacements={}
    outputs={}
    for family in ('simple','ornate','system'):
        asset_dir=binding['families'][family]['asset_dir'];name='fe_font_'+family
        replacements[name]=b.checked(asset_dir+'/'+name+'.native_texture.bin',binding['inputs'][asset_dir+'/'+name+'.native_texture.bin'])
        outputs[name+'.abc']=b.checked(asset_dir+'/'+name+'.abc',binding['inputs'][asset_dir+'/'+name+'.abc'])
    writes=plan(source,replacements);result=assemble(source,replacements,writes)
    b.require(assemble(source,replacements,plan(source,replacements))==result,'Three-font deterministic assembly')
    outputs['global_en.txd']=result
    audit_path='work/analysis/ui_font_requirements_014.json'
    audit=json.loads(b.checked(audit_path,binding['inputs'][audit_path]))
    family_codes={'FONT_'+family.upper():set(b.abc(outputs['fe_font_'+family+'.abc'])[1]) for family in ('simple','ornate','system')}
    coverage=[];unresolved=[];family_counts={f:0 for f in family_codes}
    for entry in audit['entries']:
        families=entry['required_font_families']
        if not families:
            unresolved.append(entry['wording_id']);continue
        needs={int(cp[2:],16) for cp in entry['rendered_glyph_repertoire']['codepoints']}
        for family in families:
            b.require(family in family_codes and needs<=family_codes[family],'Final dictionary/ABC missing current glyphs: '+entry['wording_id'])
            family_counts[family]+=1
        coverage.append(dict(wording_id=entry['wording_id'],text_sha256=entry['text_sha256'],families=families,demand_codepoints=len(needs),missing=0))
    b.require(len(coverage)==667 and len(unresolved)==1 and family_counts=={'FONT_SIMPLE':409,'FONT_ORNATE':252,'FONT_SYSTEM':6},'Current primary scope denominator')
    report=copy.deepcopy(two_report)
    old_bytes=sum(b.native(source_by_name[n])['payload_size'] for n in TARGETS);new_bytes=sum(b.native(replacements[n])['payload_size'] for n in TARGETS);delta=new_bytes-old_bytes
    report.update(candidate_id='expanded_font_dictionary_004_three_font',glyph_supply_scope=['FONT_SIMPLE final004','FONT_ORNATE final004','FONT_SYSTEM expanded002'],
                  excluded_font_families=['FONT_NUMBER'],audit014_system_warning_records_not_supported_by_this_option=0,
                  scope_limit='Static glyph supply for667 known-family primary records only. No text reinsertion, consumer/layout closure, all-route runtime or whole-game claim.',
                  primary_static_glyph_supply=dict(audit_path=audit_path,audit_sha256=binding['inputs'][audit_path],known_primary_records=667,unresolved_primary_records=1,
                      family_record_counts=family_counts,missing_glyphs=0,unresolved_wording_ids=unresolved,known_route_runtime_verified=False),
                  output_bytes=len(result),growth_bytes=len(result)-len(source),replaced_textures=3,byte_identical_non_target_textures=70,
                  mapping={name:dict(texture_index=index,abc_name=name+'.abc') for name,index in TARGETS.items()},
                  payload_hashes={n:b.sha(x) for n,x in outputs.items()},payload_sizes={n:len(x) for n,x in outputs.items()},write_plan=writes,
                  producer_sha256=b.sha(Path(__file__).read_bytes()),
                  verifier_sha256=b.sha(Path(__file__).with_name('verify_three_font.py').read_bytes()),
                  checks=['Full73 dictionary preserves order and all original names', '73 native BC3 reads fully consume declared extents',
                          '70 non-target native chunks and dictionary envelope preserved except root length', 'Every final byte covered by immutable-source plan',
                          'Three separate ABCs match independently reviewed font assets', 'SYSTEM current six-warning demand equals reviewed00290-codepoint set',
                          'Second in-memory assembly exact', 'No text, JAM or ISO written'])
    report['fonts']['system']=system_info
    report.pop('all667_known_routes_supported',None)
    report['size_and_allocation_model']=dict(source_dictionary_bytes=len(source),output_dictionary_bytes=len(result),
        dictionary_staging_2048_aligned_source=(len(source)+2047)//2048*2048,dictionary_staging_2048_aligned_output=(len(result)+2047)//2048*2048,
        serialized_and_staging_delta_bytes=len(result)-len(source),target_bc3_source_bytes=old_bytes,target_bc3_output_bytes=new_bytes,
        target_bc3_payload_delta_bytes=delta,resource_header_bytes_per_texture=20,resource_header_delta_bytes=0,
        conditional_staging_plus_compressed_resource_delta_bytes=2*delta,conditional_subtotal_not_peak_memory=True,
        allocator_overhead_and_fragmentation_unknown=True,actual_2048_gpu_acceptance=False,free_memory_known=False,
        separate_abc_bytes=sum(len(x) for n,x in outputs.items() if n.endswith('.abc')))
    report['limits']=['Local non-distributable development files only; no actual game text integrated.',
                      'Current SYSTEM six-warning glyph supply is checked; wording/layout and warning-path runtime not verified.',
                      'Xbox2048 texture/GPU, allocation success, peak/free memory, language/residency and transitions NOT_VERIFIED.',
                      'Later JAM integration must repack directory-order member bytes and exact sizes/sectors; this is only a full TXD with separate ABCs.']
    for p,h in binding['inputs'].items():b.checked(p,h)
    outputs['primary_glyph_supply.json']=b.js(dict(status='PASS_STATIC_GLYPH_SUPPLY_ONLY',known_records=667,unresolved_records=unresolved,checks=coverage))
    report['primary_glyph_supply_sha256']=b.sha(outputs['primary_glyph_supply.json'])
    outputs['write_plan.json']=b.js(writes);outputs['verification.json']=b.js(report)
    return outputs,report

def main():
    p=argparse.ArgumentParser();p.add_argument('--binding',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    binding=json.loads((ROOT/a.binding).read_text(encoding='utf-8'));files,report=build(binding);b.write_create_only(ROOT/a.output,files)
    print(json.dumps({k:report[k] for k in ['status','candidate_id','output_bytes','growth_bytes','payload_hashes','runtime_status']}))

if __name__=='__main__':main()
