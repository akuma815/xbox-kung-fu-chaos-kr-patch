import pathlib,json,hashlib
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1];B=R/'build/poc_integrated_1014_014'
J=lambda p:json.loads(p.read_bytes())
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,b):
 with p.open('xb') as f:f.write(b)
v=J(B/'verification.json');p=J(B/'expected_writes.json');m=J(B/'manifest.json');assert v['output_sha256']==m['sha256'];delta=p['delta014_writes'];changed=sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in delta)
report=f'''# Integrated development ISO014

PASS_STATIC_DEVELOPMENT_ONLY. Runtime NOT_RUN. Human final approval false. Release eligibility false. Independent final review PENDING. Copyrighted local development image, do not distribute.

Artifact: build/poc_integrated_1014_014/{m['artifact']}
Bytes: {m['bytes']}
SHA256: {m['sha256']}

Exactly four unchanged reviewed authored descriptions selected: LOCK_COMBAT_KILLS, LOCK_COMBAT_MOJO, LOCK_COMBAT_WOODEN_MAN, LOCK_COMBAT_POINTS. Selection1014, held source101, known draft routes1014, unknown18. This is conditional route evidence, not runtime proof or final human wording approval. New additive_route_authority_014.json preserves the original audit018 and catalog017 immutable.

Original-source INF composition revalidates all catalog source lines and individual draft identities, old1010 selection, exact013 two LifeUp overrides, then these four additions. Second serializer, no-op, source inverse, protected prefix/suffix, exact1111 other records and101 held source records pass. Persisted final INF SHA256 {p['inf014']['sha256']}.

INF shrinks120332 to120158 bytes. Both consume59 sectors120832 bytes. Zero padding grows500 to674 bytes under explicit strings.inf ownership. Its logical-size record changes; all58 member positions, other logical sizes, sector fields, archive3934208 bytes, filesystem offsets/extents and final EOF remain identical013. The adopted type0 loader reads the same rounded allocation; type7 uses the updated logical length. Storage/consumer references follow the pinned JAM loader evidence; actual loading/residency remains NOT_RUN.

Only global_en.group differs from013, {changed} actual bytes. Every other399 file is013-identical. Within global, only strings.inf changes: all ABC/font/native data, SIMPLE998/ORNATE612/SYSTEM328, HUD64, two exits, nine film names, original PNG contributions, XBE/signature/code and movies remain exact013.

Full original prefix reconstruction/inverse and complement, every append owner, original and013 JAM inverses, complete013 ISO inverse/complement, persisted400-file comparison, all filesystem entries and exact EOF pass. Separate segment-stream reconstruction matches final ISO hash. Before/after pins agree. Negative controls cover selection/source/control/glyph/approval faults plus inherited ownership/JAM/header/extent/complement faults. Detailed reports are in build folder.

Reproduction: python -B work/integrated_development_image_014/build.py --verify performs read-only graph reconstruction and verification. --emit is create-only and rejects existing outputs. No historical research pipelines are replayed; the pinned adopted source graph is revalidated. No patched ISO is used as construction input; prior ISOs are comparison evidence only.

Independent final review, runtime, complete localization and release gates remain open. No UI, input, xemu, live/original HDD, EEPROM, movies, title artwork or uploads touched.
'''
put(W/'FINAL_REPORT.md',report.encode())
put(W/'RUNTIME_CHECKLIST.md',b'''# ISO014 runtime checks, not performed

- Use only a separately authorized reproducible emulator and disposable cache/HDD baseline, bound to final ISO014 SHA256. Never inherit008 observations as014 passes.
- Reach all four combat modes and each lock description through the real menu state. Establish primary +0x88=0, per-value +0x90 lock and +0x106/session eligibility, correct descriptor +0x94, selector15F290, getter1560C0, subtitle140B50, style3 FONT_SIMPLE scale0.8.
- Check actual Korean glyphs, font residency, complete wording, Wonk/shadow/filter ink, wrapping/clipping, transitions and clearing, locked/unlocked changes and re-entry. Nominal ABC widths are not screen-fit proof.
- Regression: two LifeUp descriptions and shared HUD, exits including unresolved scics_exit consumer, nine biography FILM names including dojo/cache identity, inherited menus/HUD/loading and font families. Preserve every outstanding project-wide gate.
- Human final wording/layout approval, full playthrough and release remain pending.
''')
files={}
for folder in [W,B]:
 for q in sorted(folder.rglob('*')):
  if q.is_file() and q.name!='PACKAGE_FREEZE.json':files[str(q.relative_to(R)).replace('\\','/')]=dict(sha256=fh(q),bytes=q.stat().st_size)
freeze=dict(status='FROZEN_PRODUCER_PASS',classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',human_final_approval=False,release_eligible=False,release_candidate=False,independent_final_review='PENDING',files=files)
put(W/'PACKAGE_FREEZE.json',(json.dumps(freeze,indent=2)+'\n').encode());print('FREEZE',fh(W/'PACKAGE_FREEZE.json'));print('CHANGED_BYTES',changed)
