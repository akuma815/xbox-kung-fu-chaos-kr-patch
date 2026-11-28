# LIFE UP rule-domain scope 001

## Result

**The zero-only shortcut is rejected. Nonzero UseLongEnergyBar is selected by ordinary Mini-Series content, not confined to a debug menu or unused script. Keep both life-gain and energy-restoration semantics.** This is a positive source-route finding, not an executed-gameplay observation or an exhaustive list of every possible writer/context.

Three of the 27 concrete Mini-Series episode records select active true assignments:

- Ninja, episode 3: **Xui Barfight (EASY)**. NinjaVarietyGame.LevelThree -> NinjaVarietyLevelThree -> KungFuMFScriptOne. MovieSet KUNGFU, MAIN scene, POINTS combat rule, wave index 0.
- Lucy, episode 3: **Ghostly Cage (MEDIUM)**. LucyVarietyGame.LevelThree -> LucyVarietyLevelThree -> BigEndDSScriptThree. MovieSet WAREHOUSE, DELETED scene, TAKES combat rule, wave index 3.
- Chiki, episode 3: **Poison Lair (EASY)**. ChikiVarietyGame.LevelThree -> ChikiVarietyLevelThree -> AdventureMFScriptTwo. MovieSet ADVENTURE, MAIN scene, NINJA_QUOTA combat rule, wave index 1.

These are exact table/configuration joins, not interpretations of the script filenames. The third has the source instruction IDS_INSTRUCT_VAR_CHIKI_3: “Your energy drains fast in the poison air!\nCollect Life Up awards to increase your energy!” The same script sets EnergyGain1 = -150. Together with the already-proved LIFE UP producer this provides a concrete supported context requiring the energy meaning. No new Korean wording or image is proposed.

## Effective selection and write chain

1. CTestMenu instance TestMenu in original objects.txt explicitly initializes UseLongEnergyBar(false). The 0xFBDE0 constructor publishes its instance into global 0x38D9E4; it does not itself explicitly zero +64 in the inspected constructor. The false value is supplied by the actual object data, not assumed allocator initialization.
2. At 0xFC769, the registered field address is EBP+64; its property name is UseLongEnergyBar (0x2F682C), and its type name is Bool (0x2FE38C). types.txt explicitly registers CBoolType Bool(). The CBoolType constructor 0x12B470 selects vtable 0x2F03F8, whose +14 entry is 0x10F140.
3. The Mini-Series constructor 0x149550 installs vtable 0x2EB948 and sets game-state +10 to **2**. Its +8 virtual method is 0x165EC0. That method resolves actor-specific *VarietyGame and selects episode 0/1/2 through LevelOne/Two/Three (+28/+2C/+30), publishing the selected level at state+270. Episode 3 is zero-based index 2, not a fourth/hidden slot.
4. The ScriptName property is registered at level-template+78 (0xF7255..0xF7266). At 0x15DFB3 the load skips set 8 or mode other than 2; these three configurations are KUNGFU/WAREHOUSE/ADVENTURE and the selected Mini-Series state is mode 2. At 0x15DFC4..0x15DFCF the exact selected level's +78 becomes global 0x386644; at 0x15DFFA..0x15E001 the loader receives variety.txt. This is an ordinary mode path, despite the object name TestMenu.
5. CVarietyScript parser vtable 0x2F33E8 +10 -> 0x114090 compares each block name with 0x386644. Only the matching block reaches 0x114149..0x11414A and applies its quoted commands. Unselected later blocks do not overwrite the flag merely because they occur later in the file.
6. Command constructor 0x114920 tokenizes on dot and whitespace/equals, resolves the named object (0x113A40) and property (0x113BA0), then calls the property's type vtable+14 with the registered destination and value. Bool setter 0x10F140 compares with exact “true” and writes **byte 1** at 0x10F171. It retains the old value for restoration in the command object. This is a real write, not merely a script-name occurrence.
7. Existing work/lifeup_branch_design_001 proves the producer's zero/nonzero meanings and shared hud_lifeup binding. That branch proof was reused, not redone. This task establishes why the nonzero case cannot be discarded from the supported content domain.

## Corpus and exclusions

The finite configuration census is **two exact inputs**: complete objects.txt and the complete global_common.group member variety.txt. There are **29 CVarietyScript blocks**, five literal property occurrences: four active true assignments and one commented-out assignment (TitanicMFScriptThree). The selected-route census is all **27 Mini-Series episode records** and their linked character/level configurations. Three select true scripts; the other 24 have no explicit true assignment in their selected script, which is NOT a proof their effective field is always zero.

WarehouseScriptNewOne also contains an active true assignment. None of these 27 selected episode routes references it; its whole-game reachability is **unresolved**, not declared impossible or debug-only. Its “canned” comment is not used as exclusion proof. The commented Titanic assignment is not treated as active. We stop here because an ordinary selected energy route already discriminates the proposed engineering shortcut; a complete all-mode/alias-write census would not change that decision.

## Exact source/current baseline and reproduction

Run from project root:

    python -B work/lifeup_rule_scope_001/analyze.py --verify

Only this analysis directory is written in non-verify mode. No original, XBE, native, JAM, ISO, live HDD, cache, EEPROM, runtime/UI, upload, title or translation edit occurred.

Fresh direct reads from original ISO and current010 use the declared directory extents:

- objects.txt: 298937 bytes, SHA256 8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406, original/current010 identical.
- global_common.group: 7501824 bytes, SHA256 75c5c59bcf813fe13a14670a18700697a752bc336003f11ee248c25c8b088d74, original/current010 identical. Its complete member table bounds and variety.txt/types.txt hashes are retained and the exact extracted members rechecked.
- Original default.xbe: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Current010 default.xbe: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. All 11 bounded setup/parser slices, associated selected vtables, and all 27 menu records are freshly identical to original.

Current image: build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso. Its whole-image hash is inherited from the integration report, not freshly recomputed here. evidence.json contains exact extent offsets/sizes/hashes, full selected object/script blocks, complete 27-route denominator, data bytes, code bytes and disassembly. disassembly.txt is the human-readable code evidence. The prior complete miniseries context is hash-pinned and its relevant source spans/menu records are freshly checked, not accepted solely as prose.

## Remaining uncertainty and decision boundary

Runtime was NOT RUN. This does not prove unlock/save prerequisites were satisfied on a user's console, which cache was mounted, successful allocation in a particular run, an award was actually collected in each listed scene, or every indirect alias/write through all later engine states. The two other selected true scenes establish flag-domain contexts, not independent award-acquisition proofs. Complete event acquisition remains beyond this bounded question. No universal zero claim, universal cap, or lifetime invariant is inferred from a scan.

The positive ordinary-mode selection -> matching script -> registered Bool destination -> true write, combined with Poison Lair's explicit Life Up instruction and the separately established producer, is sufficient to reject an all-supported-routes-zero design assumption. It does not mandate a particular dual-meaning graphic/hook architecture. Parent should retain both semantics and compare bounded implementations, without adding a branch-aware redesign solely because an unused debug string exists.

No permission/tool denial or uncertain external action occurred. No blocker requires user action. The bounded discriminating question is answered; remaining runtime/whole-game completeness limits are stated rather than expanded into general engine analysis.
