"""Final protected snapshot, independent rejection fixtures, and review index."""
import json,struct,sys
sys.dont_write_bytecode=True
import verify as v

manifest=v.js(v.ASSETS/'manifest.json')
data=(v.ASSETS/'fe_font_simple.abc').read_bytes()
texture=(v.ASSETS/'fe_font_simple.native_texture.bin').read_bytes()
cases=[]
for off,fmt,value in ((0,'<I',0),(12,'<I',1024),(22,'<H',65535),(24,'<I',916),(28,'<f',float('nan')),(28,'<f',1.1)):
    b=bytearray(data);struct.pack_into(fmt,b,off,value);cases.append(('abc_mutation_'+str(off),v.parse_abc,bytes(b),2048))
cases.extend([('abc_truncated',v.parse_abc,data[:-1],2048),('abc_trailing',v.parse_abc,data+b'\0',2048)])
for off,fmt,value in ((4,'<I',0xffffffff),(16,'<I',100),(106,'<H',1024),(109,'<B',2),(111,'<B',14),(112,'<I',1048592)):
    b=bytearray(texture);struct.pack_into(fmt,b,off,value);cases.append(('native_mutation_'+str(off),v.native,bytes(b),2048))
rejected=[]
for name,fn,b,h in cases:
    try:fn(b,h)
    except AssertionError as exc:rejected.append({'fixture':name,'reason':str(exc)})
    else:raise AssertionError('Independent checker accepted malformed fixture: '+name)
pixels=(v.ASSETS/'atlas.bc3').read_bytes();image=v.decode(pixels,512,2048)
visible=0
for g in v.js(v.ASSETS/'glyph_map.json')[653:]:
    x,y,w,h=g['allocation']
    for rgba in image.crop((x,y,x+w,y+h)).getdata():
        if rgba[3]:v.check(rgba[:3]==(255,255,255),'New glyph visible RGB deviates from white source');visible+=1
rejection_report={'status':'PASS','malformed_ABC_native_fixtures_rejected':rejected,'visible_new_glyph_pixels_with_exact_white_RGB':visible}
if (v.HERE/'independent_rejection_fixtures.json').exists():
    v.check(rejection_report==v.js(v.HERE/'independent_rejection_fixtures.json'),'Independent rejection report drift')
else:v.write_new('independent_rejection_fixtures.json',rejection_report)
after=v.protect_snapshot();before=v.js(v.HERE/'protected_before.json')
v.check(all(k in after and after[k]==value for k,value in before.items()),'Pre-existing protected asset changed after tests/reproduction')
concurrent_additions=sorted(set(after)-set(before))
v.write_new('protected_after_all.json',after)
reports=['verification_report.json','source_demand.json','inherited_full_rgba_preservation.json','new_glyphs.json','builder_tests.json','builder_tests.log','reproduction.json','independent_rejection_fixtures.json','protected_before.json','protected_after.json','protected_after_all.json']
summary={'status':'PASS_STATIC_ONLY','blocking_artifact_findings':[],
    'candidate_manifest_sha256':v.filehash(v.ASSETS/'manifest.json'),
    'source_simple002_manifest_sha256':v.filehash(v.BASE/'manifest.json'),
    'scope':{'frozen_primary_catalog':573,'simple_primary':335,'biography_units':119,'demand_codepoints':723,'new_glyphs':39,'explicit_glyph_records':916,'total_records':917,'used_cells':692,'capacity':1600},
    'all65536_lookup_cases_pass':True,'all878_inherited_RGBA_supports_preserved':True,'all225_original_WU_HV_and_RGBA_supports_preserved':True,
    'independent_BC3_full_RGBA':True,'assets_reproduced_byte_exact':12,'builder_contract_tests_passed':30,'own_malformed_artifact_fixtures_rejected':len(rejected),
    'synthetic_fixture':{'cells':947,'all65536_lookup_cases_pass':True,'final_texel_RGBA':[255,255,255,255],'not_actual_corpus_fill':True},
    'all744_preexisting_protected_files_unchanged_after_all_checks':True,
    'concurrent_new_workspace_files_not_written_by_this_review':concurrent_additions,
    'memory_geometry':{'width':512,'height':2048,'BC3_payload_bytes':1048576,'delta_vs002':524288,'conditional_staging_plus_resource_increment':1048576,'offline_RGBA_bytes':4194304,'actual_GPU_dimension_acceptance':None,'free_contiguous_memory':None,'coexisting_dictionary_lifetimes':None,'peak_runtime_memory':None},
    'limits':v.js(v.HERE/'verification_report.json')['limits'],
    'reviewer_code':{n:v.filehash(v.HERE/n) for n in ['verify.py','reproduce_and_test.py','finalize.py']},
    'evidence':{n:v.filehash(v.HERE/n) for n in reports}}
v.write_new('completion_summary.json',summary)
review='''# Independent frozen SIMPLE003 verification

Result: **PASS, static font-asset checks only. No blocking artifact defect found.**

The frozen manifest is `c84c3e4d90e46348b8ed6bcf606ff78da340a8139fccc7b85e75af855e0ba4f8`.

- Demand was independently reconstructed from actual authored draft files and449 parsed UTF-16 controls, bound to frozen audit013/catalog012. Scope is335 SIMPLE primary records plus119 biography units:723 codepoints, including690 Hangul. All39 missing codepoints are now explicit records. Pending95 drafts and the12 newly resolved short-UI routes are excluded.
- All65,536 lookup inputs match the independently modeled unsigned-u16 search:916 explicit mappings and64,620 fallback cases. Required demand never uses fallback. Record0 remains the original sentinel; explicit U+007F resolves to record96, not the sentinel.
- A reviewer-authored BC3 decoder, including both alpha modes and four-color RGB, matches the entire decoded RGBA image. All878 inherited records preserve U, metrics, code, exact H*V through V/2, and full sampled RGBA support. All225 original records also preserve exact W*U/H*V and sampled RGBA directly against source. The original131,072 compressed bytes remain identical.
- All39 new glyphs are present in the pinned Galmuri11 CMAP, nonempty and unclipped. Binary alpha masks and ink bounds match independent source rasterization; all visible RGB is white. BC3 alpha is lossy: maximum error45 over2,684 changed alpha pixels. Actual sampling support uses W*U/H*V, not W-1/H-1. No foreign neighboring ink is sampled.
- The273 disjoint80-byte planned writes cover21,840 bytes/1,365 BC3 blocks. Actual differences are6,088 bytes in877 blocks; every byte outside the plan is unchanged. Actual allocations end at y1040.
- ABC22,036 bytes/917 records, BC3 payload1,048,576 bytes, native texture1,048,704 bytes and standalone TXD1,048,744 bytes parse exactly. The candidate has one texture and is not a replacement for the original73-texture dictionary.
- All12 assets reproduce byte for byte from frozen builder inputs in memory, with no output writes. All30 builder contract tests pass. Fourteen independent malformed ABC/native fixtures are rejected.
- A separately implemented947-cell saturation fixture preserves all878 inherited supports, checks all65,536 lookup outcomes and all synthetic cells through slot1599, then verifies an opaque marker at the exact last texel(511,2047). These are synthetic stress fixtures, not actual corpus fill or runtime evidence.
- The744 pre-existing protected files have identical before/after hashes after all work, including original ISO, currentISO003, canonical workspace, source assets, frozen code and candidate assets. Concurrent work added two new workspace scripts, recorded separately in completion_summary.json; no pre-existing protected file changed or disappeared. No UI, emulator, window/focus/input, or process-control action was performed. This review's new outputs exist only in this independent-review directory.

## Limits

The512x2048 BC3 payload is1MiB,512KiB larger than SIMPLE002. A simultaneously live staging copy and compressed resource would add1MiB together; this is conditional, not total peak memory. GPU dimension acceptance, available contiguous memory, dictionary residency/lifetimes, real sampling, layout and gameplay readability remain unknown. No human visual-design approval, game integration, release eligibility or runtime success is implied.

Machine-readable evidence and exact reviewer-code identities are indexed by `completion_summary.json`. Re-run into a fresh output directory because all report writes deliberately refuse existing paths.
'''
with (v.HERE/'REVIEW.md').open('x',encoding='utf-8',newline='\n') as f:f.write(review)
print('PASS: final protected hashes,14 independent malformed fixtures, and completion index written.')
