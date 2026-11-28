# Remaining frontend findings 001

## Exact scope and outcome

This package accounts for exactly 117 source-table records: 1115 original global_en records minus the mutually disjoint catalog014 753, settings/control 82, remaining rewards 93, and results/statistics 70. This is a partition of one established table, not a complete-game denominator and not a translation percentage.

- 51 other nonempty frontend/system UI records.
- 3 training hints: two proven HUD producers and one consumer hold.
- 15 save-related held records: 14 persisted aliases and IDS_FC_SAVE_NAME.
- 14 protected nonprose records: ten P1/P2/P3/P4/CPU variants, three separators, and 50000+.
- 33 English-empty records and one English TBD placeholder. These are not blanket untranslated exclusions.

No Korean prose has been authored. Existing catalog014 Korean appears only as unchanged surrounding context. No wording, alias migration, source correction, build selection or release exception is adopted. No UI, window, focus, controller, emulator, process, settings or save operation occurred. Only this new work directory was written; source, canonical ledger, frozen catalogs and live README/STATUS are preserved.

## Artifacts and reproduction

- context.json: exact partition; every residual EN/FR/DE line, offset, bytes, hash, controls and canonical state; current surrounding catalog records; full functional FES; bounded literal search; XBE disassembly; original ISO member slices.
- source_reader.md: human-readable complete sources and surrounding units, including full relevant FES, rather than isolated sentences.
- context.md: concise per-record source list.
- warning_trace/report.md and evidence.json: nine disconnect warning selectors, controller index/handle producer, recovery routes and disc inconsistency.
- warning_trace/adjunct_001_report.md and adjunct_001_evidence.json: source cursor/join and generic toggle evidence; an explicitly separate extension to the frozen warning report.
- source_guards.json: all immutable read inputs and original disc extents.
- verify_context.py / verification.json: positive and negative checks and exact reproduction.

Run from project root:

    python -B work/remaining_frontend_context_001/build_context.py --check
    python -B work/remaining_frontend_context_001/verify_context.py
    python -B work/remaining_frontend_context_001/warning_trace/analyze.py check

The main generator is create-only without --check. --check is read-only and requires exact JSON/Markdown reproduction. Original group slices and objects.txt are independently read from the source ISO and joined to extracted INF/FES/TXT bytes. The full ISO is not rehashed here. Source XBE is pinned to ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Catalog014 is pinned to e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4.

## Training hints: actual producer versus hold

### IDS_REDNINJA_HINT_SUB and IDS_BLINDNINJA_HINT_SUB

The entire inspected update ranges are retained: 0x7AB50..0x7AC6D and 0x7AF10..0x7AFE0. They scan the actor list, test actor byte +0x3C0 and actor +0x580 field +0x40 against 11 or 14 respectively, and run a small state/timer sequence. In state 0, finding a matching actor advances to state 1 and zeroes the timer. State 1 accumulates a global float from +0x38, compares against the exact float constant 3.0, and then queues the hint and advances to state 2. Do not label this three seconds without independently establishing the time unit. State 2 with no matching actor clears the HUD queue and advances to state 3.

RED: 0x7AC4B loads the exact key, and 0x7AC50 calls 0x16FFE0 with [0x38DA3C]+0x230 as the receiver. BLIND: the corresponding instructions are 0x7AFC0 and 0x7AFC5. The rechecked training_text_consumers_002 proof joins that receiver to STYLE_HUD_SUBTITLE index4, FONT_SIMPLE scale0.9, and controller/configuration-sensitive action glyphs. The scene update dispatch and every caller/override are not exhaustively reconstructed.

The source objects include MiddleNinjaTemplate with ID11 and BlindNinjaTemplate with ID14. These complete blocks are preserved as corroborating source context. This report does not claim that the actor +0x580 field+0x40 has independently been joined to the ID descriptor. The literal advisory text does not require inventing a new enemy name: the RED source says "this ninja"; BLIND says an enemy who repeatedly counters.

Preserve the exact action sequence:

- RED: a,a,g. The source action table identifies a as Attack and g as Grab/Trip/Throw.
- BLIND: a,f OR a,a,f. f is Fast Attack.

These are semantic actions, not fixed A/X/Y button names. Each source token is one literal backslash plus its letter. French inserts a newline in BLIND that English does not have; do not import French controls into an English-source draft automatically. Korean prose would still need semantic review and actual SIMPLE metrics.

### IDS_TRAIN_WOOD_SUB

English says to press the buttons shown over the wooden man. French describes reproducing the displayed button sequences and German agrees with the overhead cue. No exact ASCII-NUL/UTF-16 key occurrence or exact EN/FR/DE/common extracted FES/TXT reference was found in this bounded source domain. Its producer, placement and timing remain held. The proven dynamic WOOD1/WOOD2 formatter is a different key family, not permission to substitute this generic row.

## English-empty and unfinished source records

English emptiness does not mean every language is empty.19 of33 English-empty rows have German prose;14 are empty in all three languages. German retains substantial text for STINKY free/team, UNBLO/FIGHT instruction rows, MED/FAST/UNBLO/FIGHT failure rows, and WOOD2_SUB16..26. English and French remain empty in those cases. Preserve and flag these language-version differences; do not backfill a Korean English-source patch from German without a separate source/semantics decision.

STINKY instructions still have real pointer-table cells. The settings context shows the STINKY enum and subtitle path but does not establish accepted/reachable gameplay. German describes longest possession of a lucky charm and a ten-point environmental-death penalty. This does not by itself define current English-game rules or authorize a complete new rules explanation.

The other empty combat instruction/failure/success rows have table references, preserved in literal_XBE_evidence and the linked combat/instruction context. Empty values must not be silently filled or called dead. IDS_INSTRUCT_COMBAT_NINJA_TEAM is explicitly TBD in English, with unfinished wording in French and German too; do not fabricate a finished team objective.

The nine IDS_INSTRUCT_VAR_*_4 rows are empty in all three languages. Existing miniseries context establishes three episodes per actor in the inspected tables, but not a global proof that fourth entries can never be requested. Keep them held.

WOOD2_SUB16..26 are English/French empty but German nonempty. The existing dynamic training audit establishes a conditional index domain 0..14 when the inspected mystic fifteen-row spawn arrays are used without replacement. Out-of-domain source rows remain an unresolved population, not safe space or globally unused strings. IDS_SOMETHING is empty in all three sources and has no joined consumer; preserve it.

## Team names, player markers and joining

Four full team names are paired in source order with four formatted short forms. English colors are Crimson, Jade, Cobalt and Golden; German gives red, green, blue and golden, while French mixes ordinary red with mineral/color names. This establishes color identities, not a Korean terminology decision. Keep full and formatted labels distinct and preserve each English <0.8> prefix and newline conservatively. German uses <0.7> and reverses team/color order; it is supporting meaning, not the English layout specification.

The short PLAYER_TEAM_ONE..FOUR identifiers belong to the actual objects.txt CEnum PLAYER_TEAM. Team-character FES bind PLAYER_n_TEAM toggles with SPECIAL_TEAM. Enum membership alone is not a display proof: the adjunct traces the property-name/label route and identifies any remaining specific descriptor join. The four IDS_PLAYER_TEAM_*_FULL keys have no joined producer in this bounded pass. Do not infer that their long form appears in results or construct a dynamic template that the XBE does not contain.

The ten P1/P2/P3/P4/CPU rows are protected identifiers, not prose. The short-key factory 0x15D260 maps indices0..3 and CPU sentinel0x7FFFFFFF to the five short keys, forwarding its caller-supplied style. This is not an independent proof that player number and physical controller port are always identical. Unshortened variants lack a joined exact consumer here. Preserve their scale prefixes and identifiers without introducing translated CPU/player tokens.

ADD_PLAYER and ADD_CPU occur in actual CURSOR deadtext/completetext fields of battle/championship/free-training character selectors. These are not ordinary bottom-screen subtitles merely because the key says SUBTITLE. The separate adjunct proves STYLE_CURSOR_INSTRUCTION9/ORNATE and the relevant numeric draw states. Exact prompts instruct Start to join versus Start to select a CPU player; do not turn the latter into starting a CPU-controlled match or assigning a second human.

IDS_CHAR_ADD_HUMAN_SUB, IDS_CHAR_ADD_CPU_SUB and IDS_CHAR_AUTO_COMP_SUB are bottom-screen subtitle choices at 0x14F7CF..0x14F833, routed through 0x140B50 to SIMPLE style3. Numeric source conditions distinguish screen type3/state1 auto-adding, state1 CPU selection, and human selection otherwise, with earlier locked/completed option branches retained. The entire upstream state machine and physical input mapping are not complete.

IDS_ATTRACT_CONTROLLER and IDS_CHAR_SUBTITLE_INSERT retain clear insert/connect-controller meaning but no exact joined direct consumer in this package. The real attract FES use the already-cataloged IDS_ATTRACT_BUTTON. Do not create IDS_PRESS_START as an alias: that requested spelling is absent from the source table.

## Level class labels, Final Cut intro and unlock progress

At 0x159A98..0x159AB5, the inspected level widget branch chooses IDS_LEVEL_DESC_FULL when selected-entry field+4 is zero, otherwise IDS_LEVEL_DESC_MINI. Both use style15, STYLE_LEVEL_RANK / FONT_ORNATE. These labels mean Main Feature and Short Film, not arbitrary full/mini difficulty or a complete/partial download. The branch is gated by widget field+0x134==2. This local zero/nonzero choice does not authorize relabeling every level mode.

finalcutintro.fes is a complete source unit: title IDS_INTRO_FINAL_CUT_TITLE; STATIC IDS_INTRO_FINAL_CUT with STYLE_INSTRUCTION_LEVEL (SIMPLE); LOAD with SHELL_MODE_REPLAY and replay=true; Start/Back navigation labels. The teasing English "how rubbish you were" concerns the player's recorded performance, corroborated by French/German, not file corruption or trash deletion. Keep the Final Cut feature name aligned with current surrounding drafts, without treating those drafts as human adoption.

IDS_UNLOCKED is appended after completion progress, not a standalone generic unlock notification: one route produces integer + IDS_PERCENTAGE + space + IDS_UNLOCKED using STYLE_UNLOCK_PROGRESS_BAR42/ORNATE; another uses the literal backslash-n delimiter and STYLE_UNLOCK_PROGRESS41/ORNATE. The latter only creates text under its >1 comparison. Exact bytes and numeric-source limits are in the existing value-trace adjunct. Do not add format placeholders or replace the dynamic percentage.

## Special features, demo/online residue and retired character labels

specialfeatures.fes contains six complete options: trailer, Final Cuts, bios, epilogues, credits and Future Presentations. Trailer opens specialtrailer.fes. Credits opens specialcredits.fes, which references credits.inf as separate long text. Future Presentations selects SHELL_MODE_DEMO and is gated by LOCK_PREVIEWS; it is not proof of a new Korean movie feature or Xbox network service. specialdemos.fes is a two-time-unit cul-de-sac/countdown screen returning to specialfeatures. It is not the actual locked option's declared nextscreen.

The credit subtitle jokingly blames the game's makers. "Coming attraction" means trailer/preview; "competitor games" means other games, not rival combatants. Preserve these distinctions for voice review. SCALE prefixes for Future Presentations differ across source languages and must not be normalized automatically.

LOCK_DEMO, LOCK_INCOMPLETE, LOCK_PREVIEWS and LOCK_ONLINE are real registered lock descriptors with key at object+0x0C and flag pointers to state+0x8B, +0x8C, +0x8D and +0xA5 respectively. The existing OPTION lock getter can return that key to the SIMPLE subtitle factory. Complete flag writers, runtime defaults and feature availability are not established here. LOCK_DEMO and LOCK_INCOMPLETE appear even in ordinary, non-demo-named FES, so suffix-based exclusion is unsound.

The two ONLINE menu texts have no direct FES or XBE key join in the declared scan, although LOCK_ONLINE has a real descriptor. Source meaning is Downloads/Get Extra New Stuff; this is not evidence that an online service remains available, a request to connect, or permission to discard the strings as dead. Producer/feature reachability remains held.

Retire Character/Fire This Actor And Find Another describes dismissing/replacing a fighter, not deleting a saved film or permanently erasing a character unlock. No joined menu/producer is found in this bounded domain. The source purpose is clear but actual action/state/reset consequences remain held; do not invent a working pause option.

confirmdemoquit.fes contains Yes with SHELL_MODE_FRONT_END and command EXIT_DEMO; No has backbutton=true and active=true. No is therefore the declared source default, not an observed runtime selection. mainmenu_demo and three demo pause FES link the Quit Demo option to this screen. The positive label asks to leave the demo, and the joke says to buy the full game. The complete EXIT_DEMO command implementation and return destination are not proven; absence of its exact XBE literal does not prove an ignored command because data-driven registration remains possible. This is neither ordinary Quit Level nor save deletion.

## Controller and disc warnings

Use warning_trace/report.md for the exact predicates and raw evidence. All nine controller warning FES and the disc warning use explicit STYLE_SYSTEM31/FONT_SYSTEM, not ORNATE or SIMPLE. Numbers identify device indices from the opened four-slot controller structures. Source physical port/button naming remains bounded by the unsymbolized input ABI.

The plain numbered and ALL warnings have no OPTION. The frontend recovery route dismisses when the selected numbered handle reconnects, or any handle reconnects for ALL. Do not add a button press to those instructions. GAME variants have a dummy option and do not use that automatic-reconnect helper. Their source expressly says reconnect and START; preserve this, but do not claim START is exclusive or substitute "any button" without proving the final predicate.

warnload.fes directly consumes IDS_WARNING_LOAD. Every source language incorrectly or unexpectedly declares thisscreen="warncontrollerall.fes" in that file. The disc warning's producer and effect of this mismatch remain unproved. It says the disc MAY be dirty or damaged, not that damage is certain; it does not supply repair, eject, reboot or save-recovery instructions. Do not add those or silently fix the source identity.

## Save aliases and nonprose contract

The existing docs/level_save_alias_context_002.md and docs/level_save_alias_compatibility_001.md are authoritative bounded source evidence and are linked unchanged. Fourteen aliases are components of persisted Final Cut Name metadata and name-derived directory hashing. Changing their translation affects recognition of older recorded names: unmatched records fall back to KUNGFU_MAIN artwork and selected-stage caption. Playback using the enumerated actual path was traced; replay corruption/load failure was not established.

No fallback hook, display rewrite, metadata migration or new alias is implemented/adopted here. Keep all fourteen held until wording and compatibility choice are explicitly coordinated. Never rewrite stored Name simply to translate the visible label: deletion hashes that original name. IDS_FC_SAVE_NAME is separate, contains a trailing U+0020, and is not used in the proved numeric-slot + separator + space + stage-alias construction.

Preserve IDS_FINAL_CUT_SEPERATOR '.'; it is part of the persisted-name construction, not just decoration. Preserve IDS_FRACTION_SEPERATOR '/' and IDS_TIME_SEPERATOR ':' from their dynamic formatter references. Preserve IDS_FC_BLOCKS_TOP_OUT '50000+': the existing source trace selects it at or above50000 sixteen-KiB blocks. These are accounted-for nonprose rows, not missing Korean sentences. The persistence bound of127 UTF-16 units is not a visual line-width guarantee.

## Remaining population limits and release implications

All117 records now have explicit evidence/disposition, but several remain semantically or behaviorally unresolved. A complete classification is not a claim of zero unresolved consumers, a completed translation or a releasable patch.

The established1115 denominator covers only global_en/strings.inf. Separate frontend long text includes nine biographies and credits.inf, with different paragraph/control consumers. Historical extraction enumerated10 files,807 physical rows and565 text-bearing rows; those are physical counts, not semantic translation units. Later biography work has its own nine-file/119-paragraph catalog, which is not incorporated by subtracting primary-table counts. Credits remain a distinct population and cannot be presumed untranslated/nontranslatable solely because the menu label is ready.

The whole-disc metadata survey enumerated176 root .group/.level containers and6777 members, with595 candidate entries across FES/INF/TXT/ABC and one WAV candidate. It explicitly excluded cdx demos and other root extensions from that survey only. Candidates are not proven text or exclusions. Level/entity scripts, embedded literals, graphic text, title/menu video, other archives, speech/subtitle relationships, persistent old saved names, and user-provided soundtrack names have separate unresolved scope/consumer constraints. A requested Hangul title graphic is a separate asset workflow, not covered by a team-name or music-title string.

Release remains blocked by unresolved in-scope consumers/semantics, adopted wording and scope decisions, complete font/encoding and action-token contracts, reinsertion/build integration, preserved alias compatibility, and permitted runtime full-path text/interaction review. Source contradictions, demo/developer branches and missing producer evidence require a factual resolution or explicit human scope decision; they are never automatically declared unused by this package.
