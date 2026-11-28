# Storage warning consumers 001

## Result and boundary

All six warning STATIC records share the proven construction route STYLE_SYSTEM = 31, FONT_SYSTEM = 3, with text-object +0x3A initialized to zero. The existing two-unit newline consumer therefore applies to their initially constructed text. Physical A/B identity is not yet proved. Warning-specific first/last OPTION selection and command dispatch are now independently traced; this is stronger than assuming an OPTION index from its prose.

File-only static inspection. No game, emulator, window, focus, controller, save, dashboard or source-asset operation was performed. No translation or existing report was edited. Evidence and reproduction: work/analysis/storage_warning_consumers_001.json and `python workspace/scripts/analyze_storage_warning_consumers.py report`. Source XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

## Six-record applicability

The report rereads each original warn*.fes and verifies its SHA-256 against storage_warning_context_001.json. Each contains exactly one STATIC with explicit textstyle STYLE_SYSTEM and its exact key:

- warnfinalcutfail.fes: IDS_WARNING_FINAL_CUT_SAVE_FAIL.
- warnfinalcutnoload.fes: IDS_WARNING_FINAL_CUT_NO_LOAD.
- warnfinalcutnoslots.fes: IDS_WARNING_FINAL_CUT_NO_SLOTS.
- warnfinalcutspace.fes: IDS_WARNING_FINAL_CUT_SPACE.
- warngameoptions.fes: IDS_WARNING_OPTION_SPACE.
- warnoptionscorrupt.fes: IDS_WARNING_OPTION_CORRUPT.

Machine-readable entries preserve the actual file names, complete tags, source coordinates and options. Those identities, not this abbreviated list, are the authoritative per-file inventory.

1. STATIC dispatch 0x14D385 calls factory 0x1503D0. Factory invokes base constructor 0x15CCE0, installing vtable 0x2E9740. Its attribute slot +0x0C resolves to 0x15D460; the tag parser invokes that slot at 0x14D425. The default style 18 is overwritten by these explicit attributes.
2. Text attribute handling 0x15D47B..0x15D48F copies the key to base+0x28 with a 31-byte bound and terminates it. All six key lengths fit. STYLE override 0x15D551..0x15D561 calls name conversion 0x138150 and stores its result in base+0x48.
3. STYLE_SYSTEM comparison at 0x1384D8 returns 0x1F at 0x1384EC. Loader 0x137DA3..0x137DB8 resolves that named template and stores it at manager+0xE8, equal to +0x6C + 31*4. Source fontstyle.txt declares FONT_SYSTEM. See font_asset_loading_001.md for the separate template+0x28 enum join to font 3, fe_font_system.abc and texture key fe_font_system. This is a conditional asset-name binding, not current residency proof.
4. Base creation loads base+0x48 at 0x15CE09, passes style 31 and second argument 4 to 0x137FD0. The factory looks up the original INF key and indexes manager+0x6C+4*style. At 0x137FFE..0x138008 it pushes 0, second argument, 1, new object and calls 0x136AF0.
5. Constructor stack accounting: local allocation 0x68 plus three saved registers is 0x74 bytes. Thus [esp+0x84] at 0x136B93 is the fourth original stack argument, the literal zero pushed at 0x137FFE. 0x136BB0 writes that byte to text object+0x3A. The second argument 4 is stored elsewhere; it is not the escape-disable flag.
6. Newline handler 0x1373BB tests text+0x3A. Zero permits comparison with 0x005C and following 0x006E at 0x1373C2..0x1373CD. Combined with inf_escape_policy_001.md, this joins the actual single-backslash n source representation to enabled newline parsing for all six initially constructed warnings.

The inspected remaining base setup applies geometry and calls layout routines, without directly rewriting +0x3A. No FES attribute here requests another escape mode. This does not exclude every later indirect call, alias or writer. All-runtime immutable-flag claims remain out of scope.

## Source OPTION ordering is joined to the list consumer

Screen constructor 0x14B830..0x14B839 initializes count +0x2C to zero and the sentinel at +0x24 with tail +0x28. OPTION tag dispatch 0x14D2DD calls 0x1501F0 as tags are parsed. At 0x150219 it reads the current tail, and 0x15023A..0x15024B links the new node after it, updates the sentinel's previous pointer and increments count. Therefore source OPTION0 becomes first, and OPTION1 becomes last in the two-option warning. This is an actual append mechanism, not an assumption that file declaration order always implies numeric indexes.

nextscreen is copied into OPTION+0x7C at 0x149983..0x149992. command is copied into OPTION+0xBC via 0x149A41..0x149A49. 0x14AC40 checks that command field and invokes 0x14ACC0 when nonempty; the dispatcher adds +0xBC before comparing command names.

SCREEN_TYPE_START_WARN is explicitly converted to 0x11 at 0x14FB34.

## Warning-specific dispatch and consequential command boundary

The positive handler 0x1510C0, in the normal no-special-option branch at 0x15116F, checks type 0x11 and nonzero input, requires a nonempty OPTION list, then reads the first node from screen+0x24 and calls 0x14AC40 (0x151183..0x151189).

The secondary handler 0x1519A0 checks type 0x11 at 0x1519CD, requires intersection between the input-controller mask and its accepted-controller mask, then requires exactly two OPTIONs. It reads the last node at screen+0x28 and calls 0x14AC40 (0x1519DB..0x1519EB). One-option warnings do not execute their command through this branch. Both successful branches initiate the screen exit routine 0x14C6B0.

- warnfinalcutspace: first OPTION has nextscreen mainmenu.fes and no command. Last OPTION has nextscreen dummy and GO_TO_DASHBOARD_CUTS. That command comparison is at 0x14B078; its branch calls 0x1A7A80 then 0x176CF0 with argument 0x37. These functions were only disassembled, never invoked.
- Corrupt-options warning: the sole first OPTION has nextscreen mainmenu.fes and SAVE_PROGRESS. Matching command at 0x14B0D2 calls 0x19EBE0 with [0x38D6DC]. The secondary two-option branch cannot select it when the source list is unchanged. This is a potentially consequential save call, not an action taken.
- Option-space warning: sole first OPTION has GO_TO_DASHBOARD_OPTIONS; the named branch at 0x14B0A5 calls 0x1A7A80 and 0x176CF0 with argument 1. Secondary branch again requires two options.

This establishes command dispatch from the selected source option. The source nextscreen field is preserved, but its complete later transition/load path is not joined here. Do not claim observed main-menu navigation or dashboard/save results.

## Physical A/B remains an explicit unresolved edge

Input helper 0x146710 tests internal mask 0x10; 0x1467D0 tests 0x100. Call sites 0x147831..0x147861 route both to 0x1510C0 (with different auxiliary flags). 0x146950 tests internal mask 0x220 and is routed to secondary handler 0x1519A0 at 0x147868..0x14787B. The helpers collect per-controller bits using state [0x38DA74]+0x88, +0x1A0, +0x2B8 and +0x3D0, with time gating.

The missing edge is the raw controller input producer and its normalization into those internal masks. Neither source prose saying A/B nor familiar-looking mask numbers proves physical mapping. Specifically, 0x220 is a combined mask; calling it only B would hide a possible alternate input. Trace the writer of these controller-state words and any remapping before declaring literal physical A/B behavior verified.

## Verification and limits

26 bounded instruction ranges decode completely and retain instruction bytes, addresses and original file offsets. Six FES hashes, source XBE hash, key-length bounds, STYLE_SYSTEM declaration and report readback pass. Source XBE is reread unchanged. These are static construction/dispatch proofs, not whole-program control-flow coverage.

Remaining: controller producer and physical buttons; complete nextscreen transition; exhaustive dynamic overrides/option mutations; actual language/font residency; Korean glyph coverage, metrics, clipping and runtime interaction. No build or release eligibility is asserted.

