import verify as q
import sys,json
R=q.R;W=q.W
freeze=R/'work/integrated_development_image_011/PACKAGE_FREEZE.json'
q.ck(len(sys.argv)==2 and q.fh(freeze)==sys.argv[1],'producer freeze identity')
j=json.loads(freeze.read_bytes());q.ck(j['status']=='FROZEN' and j['runtime']=='NOT_RUN','producer frozen static state')
after={p:q.fh(R/p) for p in j['files']};q.ck(after==j['files'],'all producer frozen files')
rc=q.J('build/poc_integrated_1010_011/read_only_recheck.json');q.ck(rc['status']=='READ_ONLY_PASS' and rc['returncode']==0 and rc['all_preexisting_package_files_unchanged'],'persisted read-only recheck')
q.ck(all(q.fh(R/p)==h for p,h in rc['files'].items()),'persisted read-only file pins')
v=q.J('work/integrated_image_independent_verify_011/verification.json');s=q.J('work/integrated_image_independent_verify_011/supplement.json')
q.ck(v['status']=='PASS_STATIC_CHECKS_PENDING_PACKAGE_FREEZE' and s['status']=='PASS_STATIC','independent checks complete')
q.ck(v['hashes']['final']==q.FINAL and q.fh(q.F)==q.FINAL,'actual final still frozen')
q.put('package_freeze_verification.json',dict(status='PASS',freeze_sha256=sys.argv[1],files=after,read_only_recheck_sha256=q.fh(R/'build/poc_integrated_1010_011/read_only_recheck.json')))
status=dict(status='PASS_STATIC_DEVELOPMENT_ONLY',ISO_sha256=q.FINAL,bytes=q.F.stat().st_size,producer_freeze_sha256=sys.argv[1],runtime='NOT_RUN',human_presentation='PENDING',release='NOT_READY')
q.put('final_status.json',status)
report=f"""# Independent actual ISO011 review

PASS_STATIC_DEVELOPMENT_ONLY

Artifact: {q.F.relative_to(R)}
SHA256: {q.FINAL}
Bytes: 3482644480
Producer package freeze SHA256: {sys.argv[1]}

## Actual artifact evidence

- Fresh independent XDVDFS traversal:400 files and23 directories. Five changed files versus original,395 identical. Exactly global_en.group and fallback load_error_en.png changed from010. default.xbe is exact010.
- Exactly five selected native structs match frozen candidates:feedback four and LIVES candidate002. All68 other structs, all73 native headers,58-member JAM layout and TXD structure preserved. Native delta1746 blocks /23291 bytes; complete image delta24412 bytes.
- Target source preimages verified against immutable original native structs. Every changed native block belongs to its declared aligned rectangle; protected decoded pixels retained. Candidate009 whole dictionaries never substituted over010.
- Entire original prefix checked with expected source bytes, followed by every append extent, padding and exact EOF. Every011-to010 byte explained by independently derived writes; inverse SHA256 equals010 {q.BASE}.
- Actual fallback PNG is1249 bytes with hash225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2. Named file size6121 becomes1249; sector unchanged. Entire old tail/slack remains original. PNG chunks, CRCs, independent scanline decoding, Pillow agreement and exact selected pixels pass.
- Actual final token images passed27 finite numeric-first %dl compositions at24/32/16px; no label-digit alpha collision. Feedback actual final sprites passed dual-decoder checks and16 scale/fade diagnostic cases. Consumer code/constants/descriptors checked against actual final XBE. Diagnostic sheets were visually inspected; Korean labels and fallback wording are present without obvious clipping in these CPU specimens.
- {len(v['negative_controls'])} independent image/native negative controls and{len(s['PNG_negative_controls'])} PNG semantic/CRC/geometry negative controls reject relevant corruptions.
-5051 input files hashed before/after unchanged. Producer package and persisted successful read-only recheck pinned and rehashed. Original and frozen component inputs unmodified.

## Scope and limits

Static non-distributable development evidence only. Runtime NOT_RUN; human art/prose/presentation approval PENDING; release NOT_READY. No UI, emulator, input, live HDD, EEPROM, audio, video or code changes.

Numeric-first %dl retained; source int32/eight-sprite capacity remains unresolved. Finite CPU diagnostic composition does not prove arbitrary integers, GPU filtering/blending, timing, dispatch or gameplay. Native load_error, LIFEUP, DONKEY and KO were not selected. Existing unfinished localization and ending/video scope remains open.

Independent010 parser/BC3 decoder and expected-prefix architecture reused, with new011 byte deltas independently derived. No producer build/validator rerun by this review. Component typography/semantic evidence transfers only through exact selected native identity and pinned independent reviews. No broad localization-completion or new runtime claim.

Evidence: verification.json, independent_expected_writes.json, native_results.json, supplement.json, package_freeze_verification.json, actual_numeric_compositions.png, actual_feedback_compositions.png, actual_fallback_decoded.png.
"""
(W/'FINAL_REPORT.md').write_text(report,encoding='utf8')
q.put('SHA256.json',{p.name:q.fh(p) for p in sorted(W.iterdir()) if p.is_file() and p.name not in ['SHA256.json','finalize_stdout.txt']})
print('PASS_STATIC_DEVELOPMENT_ONLY '+q.FINAL)
