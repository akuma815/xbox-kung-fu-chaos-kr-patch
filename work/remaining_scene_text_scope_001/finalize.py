import json,hashlib
from pathlib import Path
W=Path(__file__).parent;R=W.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((W/'assets.json').read_bytes()); rs=json.loads((W/'bounded_reference_scan.json').read_bytes())
exitrows=[x for x in a if x['identity']['name'] in ['sci_exit','scics_exit']]
eq=[{'level':i,'encoded_equal':exitrows[0]['mips_fresh'][i]['encoded_sha256']==exitrows[1]['mips_fresh'][i]['encoded_sha256'],'rgba_equal':exitrows[0]['mips_fresh'][i]['rgba_sha256']==exitrows[1]['mips_fresh'][i]['rgba_sha256']} for i in range(7)]
(W/'exit_variant_equivalence.json').write_text(json.dumps(eq,indent=2)+'\n')
trans={'fe_level_locked_icon':'LOCKED FOR E3!','fe_level_locked':'LOCKED FOR E3!','isl_theend':'THE END.','sci_exit':'EXIT','scics_exit':'EXIT'}
body='''# Remaining scene text scope 001

## Result and next batch

Five unchanged English/common native textures remain candidates in this finite set. Three HUD locale counterparts were checked to prevent confusing them with the island artwork: English hud_the_end is already Korean in current011. Nothing here is declared excluded or release-ready. Runtime NOT_RUN.

Recommended next development batch: one meaning and two physical door textures, sci_exit and scics_exit, conditional on selecting the existing environmental wording and accepting the still-unobserved consumer routes. Start with source-preserving mask/clean-background planning, then same-slot BC3/mip replacement only after that approval. sci_exit has strong static scene-material evidence; scics_exit is a paired original-pixel variant whose own material consumer is not established. Keep it separately tracked rather than claiming one observation covers both. If reachability must be proven before any development edit, do the sci_exit scene route first and hold scics_exit.

Do not combine island THE END. or E3 artwork with that batch. Island activation and end-label meaning remain unresolved; E3 artwork has no confirmed selector, and its wording must not be generalized to ordinary retail LOCKED. No source translation, game-asset edit, repack, installation, runtime, title-movie inspection or title-mockup work was performed.

## Exact bounded population

All native textures below are platform 5, Xbox format 15 (BC3/DXT5), depth 32, alpha flag 1. One-mip natives have RW format 0x0500; EXIT natives have RW format 0x8500 and seven mips. All eight original native hashes and parent TXD hashes were verified from direct immutable ISO reads. Current011 reads were taken from actual locations, including relocated global_en.group discovered through its verified append and member metadata, not the obsolete original group slot.

| Asset/ordinal | Native | Container / TXD | Dimensions; mips | Fresh visible text | Current011 |
|---|---|---|---|---|---|
'''
for row in a:
 t=row['identity'];sa=row['source_asset'];name=t['name'];tx=trans.get(name,{57:'ENDE',58:'THE END',59:'FIN'}.get(t['asset_index']))
 body+=f"| {t['asset_index']}/{t['texture_ordinal']} | {name} | {sa['container']} / {sa['member']} | {t['width']}x{t['height']}; {t['mip_levels']} | {tx} | {'Original byte-identical' if row['current011']['equal_original'] else 'Changed; directly viewed Korean 끝'} |\n"
body+='''
The original eight mip0 images and all fourteen EXIT mip images were freshly decoded from exact per-mip length-prefixed BC3 segments, whose sizes and complete native extent were checked. source_contact.png was directly viewed at native sizes; exit_mips_contact.png was directly viewed with nearest-neighbor enlargement. Lower EXIT mips become tiny/unreadable, not separate text. All seven mip payloads and decoded RGBA pixels are identical between sci_exit and scics_exit, despite different native names/hashes. PNGs and raw/native/mip/RGBA hashes are in assets.json. current011/hud_the_end.png was directly viewed; it reads 끝.

## Consumer evidence and semantic distinctions

### EXIT is a physical scene door label

The source bitmap includes the whole dirty metal door: handle, seams, rust/weathering and a small EXIT plate. It is not a menu quit command or a HUD instruction. Exact NUL-terminated sci_exit names were freshly found in sci_scene.dff at offsets 175378, 257730, 326166, 456152 and sci_ent_area_2.dff at 9896, with matching member SHA256s. Existing pinned graphics_text_population_003/dff_texture_refs.json establishes the corresponding RenderWare texture/material ancestry. This links stored name to scene materials, not to an observed gameplay door, traversability, or ordinary-play camera route.

No sci_exit or scics_exit name hit was found in the bounded scifi_closing_scene DFF set. scics_exit thus has source presence and exact seven-mip pixel equivalence, not an independently confirmed draw consumer. Do not call it unreachable; aliases, other container selection or unused duplication remain possible explanations.

### isl_theend is a separately rendered ending graphic, not the EXIT prop or hud_the_end

Inherited, pinned disassembly evidence in graphics_text_consumer_routes_001 connects island controller initialization 0x68FCD–0x68FF6 to constructor 0x17340 and manager registration. Constructor resolves exact isl_theend at 0x1752D/0x17532 through 0x19E820, retaining texture handles at +F0/+F4. Render 0x178B0 conditionally binds these handles and reaches indexed draw at 0x17CB6. This is a custom vertex-grid draw object, not evidence of text painted onto a door/scene material. The object starts with +D0=0, which skips rendering; no activating write to that field was established. Registry lookup/residency and the actual screen remain unobserved. Thus filename plus THE END. does not establish successful full-game completion, end credits, or even an activated frame. Exact source XBE name offset 3127260 was rechecked in this pass; prior route disassembly was pinned, not re-executed in an emulator.

By contrast English hud_the_end is the existing event-14 HUD graphic. Its inherited outcome route can arise within failure state S=4/16 through +10C; it is not proof of game completion. Current011 contains its Korean replacement. DE ENDE and FR FIN remain original separate locale natives. They are comparison controls, not authorization to change additional language branches.

### LOCKED FOR E3! remains source-visible, not established retail UI

Both front_end_common textures directly read LOCKED FOR E3!: one 512x256 red bordered stamp, one 256x128 black borderless lettering. They are distinct artwork/state candidates, not ordinary fe_locked. The common container contains TXD, sound and animation members, not a FES selector. A finite exact-name search additionally covered FES/INF/DFF/BSP members of front_end_en/de/fr, island_common/island, scifi/scifi_closing_scene and default.xbe. Neither E3 texture name occurred outside the source TXD in this set. That negative result cannot prove an unreachable demo/debug route: generated names, hashes, numeric references and other resources were not solved. E3 wording suggests an event-specific restriction but is not enough to exclude it or reinterpret it as normal locked content. No Korean E3 wording was generated.

## Existing terminology matches only

- Selected development match: hud_the_end uses existing 끝, verified from the source-pinned outcome plan and directly decoded current011. This is a related neutral-ending meaning, not an adopted selection for isl_theend; its period and island-specific semantics remain unselected.
- EXIT has an existing exact environmental draft match 출구, entry graphics-env-001:scifi_exit, reviewed in environment_graphics_review_001. Its source artifact explicitly says selected_for_build=false and human_approval=false. Therefore there is **no selected environmental EXIT term established by these records**; this is an available reviewed match, not permission or new prose. Do not substitute the selected menu-exit terminology.
- No exact selected LOCKED FOR E3! match was found in the bounded relevant authored/plan records. Existing ordinary LOCKED does not cover the E3 qualifier.

## Protected regions and pre-edit requirements

No editable mask or clean reference is adopted by this report. Every source pixel and byte remains protected now.

- EXIT development proposal: restrict text removal/lettering to the interior of the small sign plate, approximately x=15..48, y=28..39 in the 64x128 mip0 image. This is a planning estimate, not an approved mask. The border, door handle, rust, seams, lighting and all non-letter background are protected. Freeze an exact per-pixel editable mask and deterministic text-free plate first. BC3 4x4 shared blocks mean a containing rectangle is insufficient to promise outside-pixel identity: require decoded equality outside the adopted mask and encoded equality outside touched blocks, or document an explicit unavoidable boundary issue before selection. Protect native header, name, filter/addressing, sizes and per-mip prefix words. Establish a source roundtrip and independently derived masks/clean references for all seven mips; do not automatically rerender the whole door or regenerate unaffected mip pixels.
- isl_theend: transparent surround and existing shadow/letter treatment must be considered separately; there is no plate or background to repaint. Preserve period semantics pending an explicit wording/layout decision, all metadata and native dimensions. First resolve activation and meaning before selecting a translation; do not reuse the HUD mask/style merely because both say THE END.
- E3 stamp: protect the red stamp border, rotation, transparent field and non-letter effects. The black variant has no border and requires its own mask/placement. Preserve the E3 identifier/exclamation as source information until a wording decision says otherwise. No ordinary-lock substitution, deletion or scope exclusion is authorized here.

## Evidence limits and reproducibility

Immutable source ISO SHA256 inherited: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
Current011 SHA256 inherited: 5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56.
No whole-ISO rehash was performed; direct relevant member/native reads and current relocated-group hashes were checked. 012 was not read. No source upload or live HDD/EEPROM access occurred.

inspect.py reproduces scoped decode, byte comparisons and exact-name scans; contact.py renders source-only nearest-neighbor mip contact sheets. Input files, prior route evidence and wording records are pinned in input_pins.json. bounded_reference_scan.json records every scanned member/hash and positive exact-name occurrence. assets.json contains all precise offsets/sizes/formats/native and pixel hashes. baseline.json records fixed ISO identities and claim limits. exit_variant_equivalence.json records all seven pairwise mip comparisons. output_hashes.json binds this deliverable. No artifact here changes original assets, catalog decisions, terminology, or a build.

## Exact native SHA256 bindings

'''
for row in a:
 t=row['identity'];body+=f"- {t['asset_index']}/{t['texture_ordinal']} {t['name']}: original {t['struct_sha256']}; current011 {row['current011']['native_sha256']}.\n"
(W/'REPORT.md').write_text(body,encoding='utf8')
(W/'output_hashes.json').write_text(json.dumps({str(p.relative_to(W)):H(p.read_bytes()) for p in sorted(W.rglob('*')) if p.is_file() and p.name!='output_hashes.json'},indent=2)+'\n')
print('REPORT',H((W/'REPORT.md').read_bytes()));print('OUTPUTS',H((W/'output_hashes.json').read_bytes()));print('EXIT_EQ',eq)
