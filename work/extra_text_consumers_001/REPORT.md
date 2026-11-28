# Extra text consumers 001

## Findings that change the next safe step

The 11 text attributes are **lookup keys with an error fallback**, not clean literal labels. All 11 miss all 1,115 original global_en/strings.inf keys, including the actual 32-bit hash comparison. Their conditional fallback strings are `XXXP1 CharacterXXX`, `XXXP1 DifficultyXXX`, and corresponding P2-P4 forms, `XXXPlayXXX`, `XXXAI TestXXX`, `XXXMain MenuXXX`. This establishes what the text factory supplies if these original screens are consumed with that dictionary, not proof of a visible retail screen.

**UTF-8 Korean pasted into FES would not work on this path.** The fallback sign-extends each byte to a 16-bit word; it does not decode UTF-8. For example, bytes EA B0 80 become FFEA FFB0 FF80, surrounded by U+0058 markers. The keyed success route instead returns the UTF-16 INF body. An ASCII key joined to an authorized UTF-16 INF record is therefore the first data-only candidate to investigate, rather than patching the fallback or embedding UTF-8 prose. No new key or translation was authored here.

The earlier consumer_hints entry for testresults.fes only described the suffix at 0x2E6AD2 inside aitestresults.fes. A second, **exact** NUL-terminated testresults.fes exists at 0x2E6AFC and is used at 0x1681AC. A no-pointer suffix hit was not evidence of no producer.

## Original-byte parser and factory chain

Evidence: evidence.json contains exact XBE SHA256, section-aware file offsets, 31 gap-free bounded instruction regions, raw vtables/jump table, source FES, original source strings and style blocks. Repro script reads the source XBE and exact ISO member slices, then independently parses keys from original UTF-16 INF and compares them to the existing source extraction. No patched XBE or current translation is used.

1. Byte tokenizer 0x174370/0x174400 returns narrow token slices and temporarily terminates them with a byte NUL. Its character operations are byte loads and byte pointer increments. No Unicode conversion occurs there.
2. OPTION dispatch 0x14D2DD..0x14D385 creates via 0x1501F0 -> 0x149690. TOGGLE dispatch 0x14DE90..0x14DF4F creates via 0x150290 -> 0x153BF0. Attribute loops pass names and token descriptors to object vtable +0x0C. Tables bind OPTION +0x0C to 0x149900, TOGGLE +0x0C to 0x154610.
3. Both handlers first delegate to base 0x15D460. On exact text attribute, 0x15D47F pushes 31, copies into object +0x28 through 0x208660, and forces byte +0x47 to NUL at 0x15D48F. This is a **31-byte payload bound**, not 31 Unicode characters. The token itself is not an INF value and its full source attribute is not forwarded past that field when oversized.
4. Initial base creation 0x15CD70 checks the +0x28 key and calls keyed factory 0x137FD0 at 0x15CE17 using style +0x48. TOGGLE initialization 0x1556F9 invokes that base initialization, then selected-state logic and title refresh 0x1555D0. The refresh again uses the same +0x28 and +0x48, and calls 0x137FD0 at 0x155624. Do not confuse label +0x24 with separately serialized value text +0xE8.
5. Factory 0x137FD0 calls dictionary lookup 0x136A20 on manager +0x68. Hash 0x1369E0 is h = (h*129 + signed_byte) modulo 2^32. Lookup binary-searches sorted eight-byte hash/pointer records; a hash equality returns the UTF-16 pointer, without a full-key strcmp. Original INF build region 0x136805..0x13687A independently produces the same hash from the low bytes of UTF-16 key words.
6. Miss 0x136A62..0x136ACA allocates 2*n+14 bytes and emits three X words, each input byte through MOVSX at 0x136AA0, three X words, and word NUL. Hit 0x136ACD..0x136ADF returns table pointer and sets found flag. Factory does not use that flag to omit the error text.
7. Text constructor 0x136AF0 is passed mode1 and final flag0; it retains returned UTF-16 pointer at +0x14, copies style, sets +0x3A=0, then runs prefix parser 0x136E50. Thus any future INF candidate must also respect established control/prefix semantics and glyph supply, not merely encode UTF-16.

## Styles and layout constraints

- OPTION constructor sets style6, STYLE_OPTION, FONT_ORNATE, scale1.0, centered. Completion state can use7, STYLE_OPTION_COMPLETE, also ORNATE/1.0. The three source OPTIONs have 300x60 boxes, x0.5, y0.56/0.65/0.74 and rice-paper textures. Screen optionscalar=0.15 is retained; this audit does not claim the final animated visual scale from that source scalar alone.
- TOGGLE constructor sets title12 and value13. Title state handler uses10 when inactive and relativeverticalposition is false, and12 when active or relative mode is true. Those indices map to STYLE_TOGGLE_TITLE / STYLE_TOGGLE_TITLE_SELECT. Both are ORNATE/0.7, left/middle justified, with different selected color/alpha. Source omits relative-position override; defaults are false. First P1 Character has active=true. Existing title refresh recalculates placement using source width/height. Value style11/13 is a separate route.
- Eight source TOGGLEs use width450, height30, x0.5, y0.2 through0.76, valuehorizontalposition0.73. Preserve property bindings, activation, order, layout, commands, and target filenames.
- A candidate key must fit31 ASCII bytes plus NUL, have an unambiguous dictionary hash, resolve in the actual loaded language dictionary, and supply all target ORNATE glyphs. Retain keyed body controls. Container member growth needs the established archive rebuild/size/alignment checks and full source round trip. This pass did not authorize or prove a candidate build, clipping, layout, runtime residency, or final visual quality.

## Entry predicates: what is and is not established

The test screen is not a globally dead string. Actual producer 0x1681A0 is vtable 0x2E6730 slot+0x1C. Session constructor0x1676A0 binds that table, initializes +0x268=0, sets type+0x10=5 and resolves TestGameTemplate into +0x26C. A separate initializer0x167C30 copies template+0x24 into remaining iterations+0x268. The source objects.txt declaration is CTestGameTemplate TestGameTemplate { TestIterations (50) }; that authored field's serialized offset is not independently bound in this pass.

The result-selector predicates are exact unsigned conditions:
- +0x268==0 -> testresults.fes at0x2E6AFC.
- +0x268==1 -> aitestfinalresults.fes at0x2E6AE4, then decrements remaining count.
- +0x268>1 -> aitestresults.fes at0x2E6AD0, then decrements remaining count.
For positive count it also queries session global0x38DA68 vtable+0x9C and increments returned object+8 if present. It clears own+0x1E0 before return.

Concrete construction predicate: function0x185720 checks global0x38D9F8; when null, dispatches EDI+0x30 through six-entry jump table0x18585C. Index5 ->0x1857C7 ->0x1676A0. Other indices select other constructors. When an existing session is present it takes update0x163D40 instead. Direct callers are0x15C724 and0x18C5FD; the latter belongs to a loading/setup routine and supplies EDI=[ESI+4]. This does **not** establish a normal player-facing means of selecting index5. Full callers, state writers, returned-name sink, and debug-menu enable predicates have not been exhaustively traced. No debug option was enabled.

Source-authored screen links remain: testresults -> testload or aitestdetails; aitestdetails -> aitestcharacters -> testload; aitestfinalresults -> testresults. global_en.group/testload.fes is retained as an exact source slice in evidence.json. The source GameTypeMenu lists TestGameTemplate alongside other templates, but menu membership alone does not prove retail accessibility. No assertion of normal retail visibility or global nonuse follows.

## Separate error/video investigation

See secondary/REPORT.md and its reproducible original-byte evidence. Loadfail image, selected-language validation and movie retries are separate from INF warning text. In particular, existence of front_end_ja.group alone is not proof that this source disc selects it. The worker report records missing global_ja.group and the ordinary fallback branch.

## Prioritized safe next work

1. Preserve these11 as key-bearing source attributes, not translated literal prose. If the user includes their test routes, design a data-only ASCII-key/UTF-16-INF candidate with31-byte bound, collision checks, ORNATE demand, source offsets and container verification. Do not silently add it to canonical translation scope.
2. Complete the mode5 state producer, returned-screen sink and debug/normal reachability boundaries before proposing any runtime observation; no debug activation is authorized here.
3. Treat disc-error image as a distinct graphics-text candidate with the secondary loader dimensions and language branch, not as IDS_WARNING_LOAD coverage.
4. Resolve any alternate front_end_ja selection explicitly before changing the Japanese warning movie. Keep its actual Japanese source; _en is only a fallback filename.
5. Bundled CDX demo executables remain separate unresolved scope; none were disassembled here.

## Reproduce and limits

python -B work/extra_text_consumers_001/build_evidence.py

`--write` only creates a missing evidence.json and refuses overwrite. The checker re-reads source bytes, verifies all ranges and exact table slots, checks11 source offsets and11 hash misses against1,115 independently parsed original keys, verifies selected original ISO slices and final XBE identity. SHA of whole multi-gigabyte disc is inherited from prior survey, not rehashed. Original XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

No assets, translation, source/canonical catalog, old artifacts, docs, build outputs or user processes were changed. No UI, emulator, input, personal-save, upload, installation or security actions. The evidence is bounded static code/source proof, not whole-program CFG coverage or runtime display proof. probe_xbe.py is a scratch read-only explorer; arbitrary disassembly starts from it were not adopted unless replaced by explicit bounded evidence regions. Data jump tables are stored as data.

## Return-route supplement

A further bounded trace narrows the returned-name sink uncertainty above. At0x1A1680 a state machine dispatches [ESI+8]; exact switch tables map value1 to0x1A16AA. With [ESI+0x0C]==2, it calls current session vtable+0x1C at0x1A16C4 and saves returned filename in EDI. For the test session this dispatch resolves to0x1681A0. It then saves session+0x1E0 (cleared to0 by that getter), performs teardown/update, and chooses transition flow. When session+0x24D==0 and global[0x38D6D0]+5!=1, types6/7 take special paths; type5 passes saved filename and transition value into0x146CD0 at0x1A1793. In the alternate flag branch, types other than1/2 also pass the saved filename. Thus there is a concrete transition request consuming the test-result getter's result, not only a vtable reference.

0x146CD0 sets its owner+8=2, reads the filename argument at0x146D92, compares special screen names and, on the demonstrated ordinary path, stores the filename in owner+0x28 at0x146DF2. This supplement does not finish all screen-resource loading or the external/state-input events that reach state1/substate2. Those predicates and the original mode5 selection remain unresolved. Runtime accessibility is still not claimed.

return_route_evidence.json and `python -B work/extra_text_consumers_001/check_return_route.py` verify two additional complete instruction regions, original state dispatch tables and an independent rel32 call check. No change to the fixed source occurred. Secondary default verification also passed19 regions,7 independent call checks and pinned disc membership.
