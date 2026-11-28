import pathlib,json,hashlib
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent;B=R/'build/poc_integrated_1014_015'
j=lambda p:json.loads(p.read_bytes())
v=j(B/'verification.json');m=j(B/'manifest.json');iso=B/m['artifact'];plan=j(B/'expected_writes.json')
h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert iso.stat().st_size==3494893568 and h(iso)==v['output_sha256']==m['sha256']
e=plan['expected_filesystem']['video/nc_intro_en.wmv']
with iso.open('rb') as f:f.seek(e['offset']);data=f.read(e['size'])
assert hashlib.sha256(data).hexdigest()==v['intro']['payload_sha256']
with (W/'nc_intro_en.reextracted.wmv').open('xb') as f:f.write(data)
p=W/'RUNTIME_CHECKLIST.md';s=p.read_text(encoding='utf-8');p.write_text(s.replace('Status: NOT_RUN.','ISO015: '+m['artifact']+'\nBytes: '+str(m['bytes'])+'\nSHA256: '+m['sha256']+'\n\nStatus: NOT_RUN.',1),encoding='utf-8')
report=f'''# Integrated development ISO015

PASS_STATIC_DEVELOPMENT_ONLY. Independent final review PENDING. Runtime NOT_RUN. Release eligibility false. Do not distribute this copyrighted local development image.

Artifact: build/poc_integrated_1014_015/{m['artifact']}
Bytes: {m['bytes']}
SHA256: {m['sha256']}

Source-first cumulative build preserves ISO014's1014 selected strings, fonts, HUD, images and code. Exactly one additional file differs from ISO014: video/nc_intro_en.wmv. Its approved eight Korean source groups/nine cards are supplied by the sealed scoped approval, not added to the1014 content counter. Native WMV quality, Xbox decoder behavior and full-game localization remain unapproved/unverified.

The additional source-prefix writer is8 bytes at3292424588: original sector1695613/size5448871 becomes sector1700510/size12248429. Payload is appended at3482644480 with659 zero pad bytes. Growth over014 is12249088 bytes. Entire old5449728-byte allocation stays untouched, as do all other videos and all ancillary descriptor bytes.

All original-prefix bytes, inherited append bodies, payload and padding match the predeclared composition; full source inverse matches3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Reversing only the video metadata and removing the new tail recovers ISO014 hash0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307. Both filesystem parsers agree on400files/23directories; all400 files were re-extracted through their current metadata and hashed. All inherited selected assets equal their source-recomposed expectations; all other files equal immutable source. Only the video differs from014. Final EOF and fresh whole-file hash passed. All pinned inputs match before/after.

11 bounded loader ranges and relevant import values are identical in original,014 and reconstructed015 XBE. The language-suffixed file is opened by filename, queried for dynamic length and read by handle/file-relative offset. This supports relocation through XDVDFS, not universal code-reference absence. Original ISO9660 PVD retains original volume count and empty root/path-table fields; no full ISO9660 compatibility claim. Target-consumer runtime, decoder residency, bitrate tolerance, audio drain, natural transition, skip and reentry are NOT_RUN.

The input/negative gates and complete plan are in the build directory. DESIGN.md states scope and support limits. RUNTIME_CHECKLIST.md binds exact ISO/video and all9cards to later authorized testing, plus representative inherited regressions. The native video re-extraction is nc_intro_en.reextracted.wmv. No GUI, emulator, HDD, EEPROM, title movie, crate or distribution work occurred.
'''
(W/'FINAL_REPORT.md').write_text(report,encoding='utf-8')
files={}
for p in sorted(list(W.iterdir())+list(B.iterdir())):
 if p.is_file() and p.name!='PACKAGE_FREEZE.json':files[str(p.relative_to(R)).replace('\\','/')]=dict(bytes=p.stat().st_size,sha256=h(p))
freeze=dict(status='FROZEN_PRODUCER_PASS',classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',release_candidate=False,release_eligible=False,independent_final_review='PENDING',files=files)
with (W/'PACKAGE_FREEZE.json').open('x',encoding='utf-8') as f:json.dump(freeze,f,ensure_ascii=False,indent=2)
print(json.dumps({'iso':m,'freeze_sha256':h(W/'PACKAGE_FREEZE.json'),'builder_sha256':h(W/'build.py'),'negative_tests':j(B/'negative_tests.json'),'pins':len(j(B/'frozen_before.json'))},indent=2))
