"""Create-only source/consumer evidence. No final004 integration output is emitted."""
import io
import json
import struct
import unittest
from pathlib import Path
import capstone
import build_dictionary as b
import test_contracts
import verify_dictionary

def main():
    source, group=b.bind_source();children,textures=b.dictionary(source)
    stream=verify_dictionary.walk(source)
    b.require([x['name'] for x in stream]==[x['name'] for x in textures],'Independent source stream identity')
    xbe=b.checked('extracted/disc/default.xbe',b.XBE_SHA)
    source_paths=['extracted/disc/default.xbe','extracted/disc/global_en.group',b.SOURCE,
                  'work/analysis/font_asset_loading_001.json','work/analysis/ornate_atlas_expansion_001.json',
                  'work/analysis/jam_loading_constraints_001.json',
                  'workspace/scripts/build_menu_resource_candidate_003.py','workspace/scripts/verify_menu_003_independent.py']
    hashes={p:b.sha((b.ROOT/p).read_bytes()) for p in source_paths}
    loading=json.loads((b.ROOT/source_paths[3]).read_text(encoding='utf-8'))
    expansion=json.loads((b.ROOT/source_paths[4]).read_text(encoding='utf-8'))
    names=loading['tables']['texture_keys']['strings'];abc=loading['tables']['abc_names']['strings']
    b.require(names[0]=='fe_font_ornate' and names[2]=='fe_font_simple','Executable texture-name table')
    b.require(abc[0]=='fe_font_ornate.abc' and abc[2]=='fe_font_simple.abc','Executable ABC-name table')
    ranges=[];md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    selected={'dictionary_native_dispatch','native_xbox_texture_reader','compressed_texture_creation',
              'driver_texture_allocation','driver_texture_size_and_format','game_texture_resource_accounting'}
    for e in expansion['machine_evidence']:
        if e['id'] not in selected:continue
        raw=bytes.fromhex(e['bytes_hex']);a=e['file_offset']
        b.require(xbe[a:a+len(raw)]==raw,'XBE range identity '+e['id'])
        instructions=list(md.disasm(raw,int(e['start'],16)))
        b.require(sum(i.size for i in instructions)==len(raw),'Complete bounded disassembly '+e['id'])
        b.require([(hex(i.address),i.bytes.hex()) for i in instructions]==[(i['va'],i['bytes_hex']) for i in e['instructions']],'Recorded instruction boundaries '+e['id'])
        ranges.append(dict(id=e['id'],start=e['start'],end=e['end_exclusive'],file_offset=a,bytes=len(raw),sha256=b.sha(raw),decoded_instructions=len(instructions)))
    b.require(len(ranges)==len(selected),'Missing consumer range')
    for table in ['texture_keys','abc_names']:
        t=loading['tables'][table];raw=bytes.fromhex(t['bytes_hex']);b.require(xbe[t['file_offset']:t['file_offset']+len(raw)]==raw,'Name-table bytes')
    log=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromModule(test_contracts);result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    b.require(result.wasSuccessful(),'Contract tests failed: '+log.getvalue())
    report=dict(status='PASS_STATIC_SOURCE_AND_TOOLING_PREFLIGHT',final004_integration_status='WAITING_FOR_SEPARATE_FONT_REVIEW',
        runtime_status='NOT_VERIFIED',source_inputs_sha256=hashes,group_binding=group,
        source_bytes=len(source),source_dictionary_children=len(children),source_texture_count=len(textures),
        native_streaming_checked=stream,source_chunk_roundtrip_sha256=b.sha(b.assemble(source,{},b.make_plan(source,{}))),
        target_mapping=[dict(name=t['name'],texture_index=t['index'],source_offset=t['start'],source_native_bytes=t['native_bytes'],source_payload_bytes=t['payload_size']) for t in textures if t['name'] in b.TARGETS],
        native_profile=dict(platform=5,depth=32,mips=1,raster_type=4,compressed_format=15),
        executable_name_binding=dict(enum_order=['FONT_ORNATE','FONT_NUMBER','FONT_SIMPLE','FONT_SYSTEM'],texture_keys=names,abc_names=abc),
        rechecked_consumer_ranges=ranges,
        stream_behavior=dict(dictionary_count='0x1F5535/0x1F5541 loop count from 4-byte dictionary struct; native chunks sought as0x15',
            native_header='0x20726A reads72 bytes;0x20728E reads16; platform5 checked',
            native_payload='0x2073CA reads mip length;0x2073E2 reads exactly that length;0x207403 loops declared mips',
            lookup='Parallel enum tables select ABC filename and string-named texture; dictionary identity is not ordinal alone',
            jam_boundary='Type0 staging uses 2048-rounded exact dictionary size; later group integration must compact directory-order members',
            runtime='Static joins only. Actual language, residency, GPU2048 acceptance and allocation success remain NOT_VERIFIED'),
        projected_final004=dict(dictionary_bytes=3476648,growth_bytes=1703936,target_bc3_bytes=2097152,target_bc3_delta=1703936,
            source_dictionary_staging_2048=1773568,candidate_dictionary_staging_2048=3477504,
            resource_headers_bytes=40,resource_header_delta=0,
            conditional_staging_plus_compressed_resource_delta_bytes=3407872,
            conditional_subtotal_not_total_or_peak_memory=True),
        tests=dict(run=result.testsRun,failures=len(result.failures),errors=len(result.errors),pass_result=result.wasSuccessful()),
        no_final_dictionary_written=True,no_jam_or_iso_written=True)
    for p,h in hashes.items():b.checked(p,h)
    out=Path(__file__).parent/'preflight'
    b.write_create_only(out,{'source_preflight.json':b.js(report),'test_results.txt':log.getvalue().encode('utf-8')})
    print(json.dumps({'status':report['status'],'tests':result.testsRun,'source_textures':len(textures),'waiting':report['final004_integration_status']}))

if __name__=='__main__':main()
