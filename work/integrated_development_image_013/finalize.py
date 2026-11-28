import pathlib,json,hashlib
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1];B=R/'build/poc_integrated_1010_013'
J=lambda p:json.loads(p.read_bytes())
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,b):
 with p.open('xb') as f:f.write(b)
v=J(B/'verification.json');p=J(B/'expected_writes.json');native=J(W/'persisted_native_font_verification.json');m=J(B/'manifest.json');assert v['output_sha256']==native['iso_sha256']==m['sha256']
changed=sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in p['delta013_writes'])
report=f'''# Integrated development ISO013

PASS_STATIC_DEVELOPMENT_ONLY. Runtime NOT_RUN. Human artwork approval false. Release candidate false. Independent final reviewer still required. Do not distribute this copyrighted image.

Artifact: build/poc_integrated_1010_013/{m['artifact']}
Bytes: {m['bytes']}
SHA256: {m['sha256']}

## Selected changes

- Exactly two authored terminology revisions: CHIKI instruction final line and STAT_LIVES_GAINED use 생명 증가. INF120332 bytes, exactly20 changed bytes against012. The selected translation count is still1010;1113 other records and105 held source records remain covered by the pinned review002 evidence.
- SIMPLE997→998 and ORNATE611→612: U+C99D 증 only. ABC +24 bytes each. Both512×2048 native atlases retain their dimensions and lengths. All old ABC records, fallback and65536 lookup results per family preserve identity, plus every inherited filtered RGBA sample.
- Exact-mask 출구 natives sci_exit and scics_exit.43 owned BC3 block writes and334 actual changed bytes per level. All14 mips independently decoded from persisted final ISO. Frame, handle, original alpha and outside-mask decoded source RGBA preserved. Raw synthetic clean-reference outside-mask bytes are not claimed source-identical. Mip5 equivalent re-encoding is retained.

## Layout and original-source ownership

Frozen012 prepared graph is revalidated against its complete input pins and original source applicability. No patched ISO is used as construction input.012 is comparison-only. The builder composes the complete current global JAM from original plus all inherited and selected members, rebuilding member sector/size metadata and canonical alignment. New ABC sizes23980 and14716 remain in their prior sector allocation spans; both size records are updated. All member offsets, global archive3934208 bytes, appended file placements, filesystem records and ISO length remain exactly012. No adjacent asset is overwritten and no new relocation or code hook is introduced.

Only global_en.group, scifi.level and scifi_closing_scene.level differ from012, for {changed} actual bytes. Shared 생명 증가 HUD, 바보!, all9 film-name natives, every unrelated global member, SYSTEM, front-end, inherited XBE/count-loop/signature bytes and all movies stay012-identical. Source400-file denominator verified.

## Tests and persisted evidence

- Complete source-prefix reconstruction and inverse SHA2563056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; appended contributions individually owned and checked; exact EOF.
- Complete012 inverse SHA256dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4. Every final byte outside the write set is unchanged, with explicit final ownership and no overlaps.
- Independent segment-stream source reconstruction matches the final hash. Before/after complete input pin maps agree. Source JAM no-op plus complete original and012 JAM inverses pass.
-10 rejection controls cover overlaps, preimage, overflow, length change, protected JAM profile, member sector, total length, truncation, undeclared member, and unexpected image-complement mutation.
- Separate persisted ISO checks parse JAM and RW dictionaries using the frozen independent component parser, decode14 exit mips through its independent BC3 decoder, compare both font families across131072 lookup keys, and compare all997/611 inherited filtered sample regions. See persisted_native_font_verification.json.

Reproduction: python -B work/integrated_development_image_013/build.py --verify (read-only). --emit is create-only and intentionally rejects existing outputs. All project paths resolve from the script. The build dependency graph includes code, package manifests, selected inputs and complete inherited pins. verify_final.py is create-only for its report and must not be rerun against the existing report without adjusting its output destination.

Remaining gates: independent final reviewer; actual-game load/residency/layout and all affected runtime routes; unresolved scics_exit consumer and dojo source identity; human final artwork/wording approval; all unfinished project-wide localization/release gates. See RUNTIME_CHECKLIST.md. No UI, xemu, live HDD/EEPROM, title work or external upload occurred.
'''
put(W/'FINAL_REPORT.md',report.encode('utf-8'))
files={}
for folder in [W,B]:
 for path in sorted(folder.rglob('*')):
  if path.is_file() and path.name!='PACKAGE_FREEZE.json':files[str(path.relative_to(R)).replace('\\','/')]=dict(sha256=fh(path),bytes=path.stat().st_size)
freeze=dict(status='FROZEN_PRODUCER_PASS',classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',human_artwork_approval=False,release_candidate=False,independent_final_review='PENDING',files=files)
put(W/'PACKAGE_FREEZE.json',(json.dumps(freeze,indent=2)+'\n').encode())
print('FREEZE '+fh(W/'PACKAGE_FREEZE.json'));print('ACTUAL_CHANGED_BYTES_FROM012',changed)
