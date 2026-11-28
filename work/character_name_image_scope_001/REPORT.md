# Character name image scope 001

## Result

The nine name images have a concrete static consumer in the cast biography FILM introduction, not the scrolling profile page. They must not be labeled unused merely because their container is named dojo_deleted_scene. No runtime screen was inspected in this task; actual residency and visible timing remain unverified. The distinct nine autograph images are not shared payloads and a separate static multipayoff signature consumer is established below; its visible runtime presentation remains unverified.

All work is restricted to this new directory. No source ISO, game build, TXD, JAM, XBE, translation, existing documentation, emulator state, UI or settings was changed. No upload occurred.

## Fresh baseline proof

- Original full-file SHA-256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
- Current011 full-file SHA-256: 5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56.
- baseline_proof.json records fresh hashes, source/current XBE hashes, unchanged relevant code/table ranges, and exact current appended global strings containment.
- All 18 relevant native structs were freshly read from both images at inventory offsets, SHA checked against prior extraction, compared equal and freshly decoded from those bytes. Native inventory and files preserve the complete structs, not reconstructed textures.
- All eleven EN FES members (specialfeatures, menu and nine profile pages) were re-read from original and current011 groups. Current011 relocated member offsets were parsed from its own JAM header. All eleven bytes match source.

## Exact name mapping and authority

The following strings are copied verbatim from current 1010 wording_bindings, not generated or transliterated here. The exact strings.inf bytes were found in current011. The full names also match the printed manual evidence in docs/deferred_character_names_001.md. Source IDs and complete approval fields are preserved in selected_name_authority.json.

Texture | Source full name | Current selected Korean | Key
---|---|---|---
bio_name_cap | Captain Won Ton | 캡틴 원톤 | PLAYER_CAPTAIN
bio_name_spa | Candi Roll | 캔디 롤 | PLAYER_SPANKY
bio_name_nin | Ninja Fu Hiya | 닌자 푸 히야 | PLAYER_NINJA
bio_name_lam | Master Sho-Yu | 마스터 쇼-유 | PLAYER_LAM
bio_name_cho | Chop & Styx | 촙 & 스틱스 | PLAYER_CHOP
bio_name_chi | Monkey | 손오공 | PLAYER_CHIKI
bio_name_xui | Xui Tan Sour | 쉬탄 사우어 | PLAYER_XUITAN
bio_name_sha | Shao Ting | 샤오 팅 | PLAYER_ANG_WU
bio_name_luc | Lucy Cannon | 루시 캐논 | PLAYER_LUCY

Authority limit: records still say draft_independently_reviewed_not_approved / human_approval not_received and distribution_eligible false. Actual selected 1010 membership and current bytes supersede historical selected:false flags for BUILD MEMBERSHIP ONLY. This is existing development wording, not human approval of a new pixel rendition. No full-name ambiguity was found. Short-name inferred forms are separate: Sho-Yu, Ninja, Xui, Ting. Do not replace full-name art with those short UI strings or extend actor names to movie roles (e.g. Wu T'ing).

## Native format and sharing

- Name source: dojo_deleted_scene_en.group, member dojo_deleted_scene_en.txd, TXD absolute ISO offset 145541120, size 148648. Nine native structs, each 16476 bytes = 92-byte header + 16384-byte BC3/DXT5 payload, 256×64, one mip. Platform 5, rw_format 1280, has_alpha 1, depth32, type4, Xbox format15.
- Signature source: multipayoff_en.group, member multipayoff_en.txd, TXD offset 352630784, size591016. Nine native structs, each65628 bytes =92-byte header +65536-byte BC3/DXT5 payload, 256×256, one mip, same format fields.
- Names and signatures are separate native identities, shapes and containers. There is no shared payload or demonstrated name consumer selecting an autograph. Signature marks contain personal strokes/decorations (e.g. Candi heart, Chop figure); they cannot be treated as interchangeable plain name labels.
- EN/DE/FR source TXDs for each of these groups have identical prior inventory hashes. This task freshly validated EN; it did not change or freshly validate all sibling-language variants.
- native_inventory.json gives all 18 absolute native offsets, original hashes, dimensions and alpha bounds. decoded contains individual original/current native-size PNGs. names_native_size_comparison.png and signatures_native_size_comparison.png are lossless, native-scale side-by-side technical comparisons, not runtime screenshots or proposed replacements. Both were visually inspected.

## Consumer proof and display states

1. specialfeatures.fes selects specialcastmenu.fes with command START_GAME_BIO. XBE 0x14af03..0x14af44 recognizes the command and calls 0x1495a0, which writes mode +0x10 =6. The menu has nine cast identities and outfit/lock variants.
2. All nine specialcasttext*.fes pages display a portrait with bioimage=true, fe_cb_* and a separate SCROLLY specialcasttext*.inf. Their active A action is IDS_BUTTON_PLAY_FILM and nextscreen=bioload.fes. None references bio_name_* or autograph texture names. The INF heading is distinct font-rendered content; changing these images would not translate biography prose.
3. bioload.fes is a synthetic screen name recognized at 0x147ae4. Its transition takes the 0x147bde branch, sets two state flags and calls0x14cf10. No physical bioload.fes was found among extracted FES, which is consistent with this code path. This does not by itself establish every intermediate loader state.
4. The dojo level factory branch call0x72561 constructs the name-owning object via0x5c880. In mode6, it uses selected player index from game-state +0x30 and exact suffix table0x36cb38: lam,nin,cho,spa,luc,chi,cap,xui,sha. It formats bio_name_%s into object+0x340 and dojo_deleted_scene_%s into object+0x23c. These nine suffixes cover exactly the nine EN native names.
5. 0x16b340 in mode6 gets that object+0x340 name, passes it into0x387c0, and stores the drawable in global render state+0x2c. 0x387c0 ->0x38950 ->0x19e820 enumerates texture dictionaries through0x1efeb0/0x19e7f0 and obtains native texture/raster resource references. This is a real name lookup chain, not a raw string coincidence. Load/residency across actual execution is still unobserved.
6. Class update0x5cad0 ->0x5cdd0 ->0x5cfd0 submits that same drawable to render queue [0x38da10] only while elapsed field[0x38da84]+0x30 < float2.2. It initializes position320,96,z1 and dimensions256×64; phases use thresholds0.4 and1.8 with sine animation, so stored pixels are rescaled/animated. These are program time units, not measured wall-clock seconds. No separate selected/unselected/disabled bio_name texture variant is used on this path.
7. The profile selection, locked cards and alternate outfits are separate FES portrait assets. Static code supplies one full-name overlay per selected character to the biography film introduction. A runtime screenshot of the scrolling text page alone cannot establish this overlay rendered or failed.

Disassembly artifacts include constructor/update code, finite render gate, texture lookup chain, command and entry handler. Some initial xref contexts begin at arbitrary byte positions and are discovery aids only; rely on named function-aligned disassembly and explicit instruction addresses above for conclusions.

## Signature boundary

The whole-disc case-insensitive scan found all nine Title_Case strings in default.xbe and lowercase native names in EN/DE/FR TXDs (signature_disc_string_refs.json). The additional monkey/chop/captain substring hits inside *_signature.cpp debug paths are NOT texture consumers. Multipayoff factory0x721e9 calls class constructor0x74830. Setup0x75150 selects Master/Ninja/Chop/Candi/Lucy/Monkey/Captain/Xui/Shao_Sign from actor index0..8 via jump table0x752cc, creates a256x256 drawable at position240,300, and stores it at class+0x178. Constructor0x24c50 passes the chosen name to0x19e820. Lookup0x1f00a0 calls comparator0x1efd20, which explicitly folds ASCII a-z to uppercase, so Title_Case strings resolve to these lowercase natives. Class update0x750f2..0x7511e schedules the stored object via0x1e100 after elapsed>~3.84 program units, then clears its pending pointer. A preceding event threshold is~3.04 and sequence exit threshold6.0. See signature_consumer_disasm.txt and lookup disassembly. This is a separate finite autograph event, not the scrolling profile nor the early biography film name. Full entry from a particular game mode, complete scheduled-effect draw lifetime, residency and runtime appearance remain unverified. No signature localization or consumer equivalence is authorized; signatures stay fully protected in the name-only plan.

## Finite protected-pixel/native proposal

All nine source name textures contain only name glyphs/outline, with nonzero alpha within y19..48 and x0..256. proposed_native_plan.json proposes one text rectangle [0,16,256,48), block aligned. All pixels and compressed blocks outside remain original byte-for-byte, including RGB hidden under zero alpha. Header92 bytes, mip count, size, format, names, TXD/JAM structure and all other assets are protected.

For each native, at most512 BC3 blocks/8192 payload bytes may change: native-relative [4188,12380). This is an engineering proposal, not adopted typography or artwork. No clean background or no-op encode roundtrip has been approved or executed. The eventual text-free transparent reference must be explicitly frozen; do not infer permission to erase alpha-bearing artistic detail in signatures.

## Next discriminating step

Use these existing full Korean strings only after the parent confirms the existing wording/presentation scope. Prepare name-only artwork within the proposed native region, preserve untouched source BC3 blocks, demonstrate unchanged roundtrip and protected RGBA equality, then independently review all nine native-size results. Before calling the film route verified, run an authorized exact-build test from before biography/film loading and capture the first2.2 program-time-unit overlay plus return/re-entry. This task deliberately performed no runtime operations. Signature runtime/draw-lifetime verification is separate and remains unresolved; it must not silently broaden the name-only change.

Recheck: python -B work/character_name_image_scope_001/audit.py (read-only game inputs; refreshes this investigation directory only). It freshly hashes both full ISOs, decodes18 natives, binds11 FES members and current strings. Additional code-range proof is in baseline_proof.json.
