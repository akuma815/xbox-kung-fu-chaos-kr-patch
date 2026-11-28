# LOCKED and bonus graphics: bounded source context

## Result

LOCKED has a conditional cursor/menu consumer, rather than merely an English filename. The four bonus graphics remain unresolved. Nothing here establishes normal-play reachability, current-language dictionary residency, or replacement eligibility.

Only this new work directory was written. No game/source/build edits, GUI, emulator, playback, input, save manipulation, or process inspection occurred.

## Fixed source and identities

Original extracted/disc/default.xbe: SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Original extracted/jam/global_en/global_en.txd: SHA-256 07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194.

The five asset entries in evidence.json preserve the prior visual-review transcription, physical native struct offset/size/hash, and source asset identity from hud_graphics_consumer_context_001. Each native struct was freshly checked against original TXD bytes. No pixel transcription was newly guessed from a name.

## LOCKED route

- fe_locked is at XBE VA 2EE710, file offset 2DFA90. Construction 13C3F0..13CA32 initializes EBX=1; the 13C58F branch creates this sprite only when owner+88 equals 1 or 2. It passes the name through descriptor/factory 387C0 and stores the resulting sprite at owner+DC (13C5C6). Requested dimensions are 128 by 32.
- Parser 13C390..13C3EE establishes the meaning of owner+88 from exact source strings: CURSOR_USAGE_CONTROLLER=0, CURSOR_USAGE_SINGLE_CHAR=1, CURSOR_USAGE_MULTI_CHAR=2. Thus the construction restriction is single/multiple character cursor usage, not controller cursor usage.
- Draw function starts 13CA40. The LOCKED branches are reached with owner+80==1 (13CC83). Both inspect owner+8C, require it to be non-null, and call predicate 13B7F0. That predicate returns true precisely when selected-object byte +18E OR +194 is nonzero. Only then is owner+DC drawn.
- For MULTI_CHAR, 13CCCD..13CCE5 draws through 15D1F0 with 0.65 alpha multiplier. Other applicable usage draws virtual slot +8 directly at 13CD33. Sprite factory vtable 3098D0 maps +8 to 38A70; that entry performs render-state setup. 15D1F0 temporarily scales alpha, calls the same virtual draw slot, then restores color. This is a draw invocation, not a runtime screenshot or final GPU-output proof.
- The two byte fields have discriminating semantic producer evidence: parser branches 149C2F..149CC8 recognize literal attributes lock and altlock, resolve their argument through 113BA0 against global 38D724, and copy the byte at resolved-record+4's target into +18E and +194, respectively. Missing records clear the corresponding byte. The related predicate 14B1E0 returns selectable/true only when BOTH bytes are zero. These attributes support a lock-state interpretation; this is stronger than inferring meaning solely from the graphic.
- Factory/binder and dictionary lookup are reproduced as complete byte-bound regions. 19E820 supplies the requested name to the dictionary walker and resolves returned handles using resident base 393670. This package does not trace the dictionary's language load or lifetime.

Remaining meaning-changing gap: owner+80==1 is retained as a numeric state, and the actual screen/resource instances, selected-object linkage to a particular character or other entry, concrete lock/altlock arguments, and progression/unlock producers were not joined. Do not claim that every LOCKED appearance concerns an unlockable fighter, a particular achievement, or a universal game-wide lock condition. The immediate next discriminating trace is the concrete cursor resource plus selected item's lock/altlock argument and its record producer, not another artwork inspection.

## One bounded bonus dynamic-lookup probe

Scope: printable ASCII runs of at least four bytes in the same original XBE only, selecting strings that contain hud_ together with a percent-format marker, extra, or bonus, plus exact fragments bonus, _extra_lives, hud_. The exact-name NUL checks are preserved as source identity checks, not treated as a new global search result.

Only hud_no_extra_lives (VA 2E4F70), hud_1extra_life (2E4F84), and hud_2_extra_lives (2E4F94) matched. There was no literal HUD format-string candidate in this probe, and the four target exact NUL names remain absent. Generic lookup 19E820 accepts a caller-supplied name, so dynamic construction or resource-provided names remain possible. The probe does NOT exclude concatenation of other fragments, aliases, hashed identifiers, resource-driven names, other executables, or external files. It therefore does not prove unused/dead assets and does not establish normal-game display or a life-award rule for BONUS or 3/4/5 EXTRA LIVES.

The existing 27-banner table covers only no/+1/+2 and negative-life events. Its finite membership must not be extended to these four assets by artwork similarity.

## Reproduction

From project root run:

python work/locked_bonus_graphics_context_001/check_context.py

Default operation is read-only and compares the entire reproduced evidence JSON. It verifies source hashes, five native structs, gap-free instruction decoding of every recorded region, exact string bytes, sprite vtable bytes, and the bounded name probe. Requires the already installed Python capstone package. --build is an explicit evidence regeneration option writing only adjacent evidence.json. Verification passed after generation.
