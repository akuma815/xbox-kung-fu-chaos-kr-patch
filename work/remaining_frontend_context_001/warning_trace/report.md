# Controller and disc warning source trace

## Result and exact scope

Nine controller-disconnect keys are joined to nine source FES filenames and two machine-code selectors. Controller identity is the four-slot device index, not inferred character/player order. Front-end warnings recover on reconnection of the selected slot, or any connected slot for ALL. Four GAME variants have a different option/recovery route. Physical button labels and the complete GAME acceptance predicate remain bounded unknowns; do not claim that START is the only accepted input.

The disc text IDS_WARNING_LOAD has a real source STATIC consumer in warnload.fes, but its producer/reachability is unresolved. All three source language copies declare thisscreen="warncontrollerall.fes" inside warnload.fes. This mismatch must not be silently corrected or treated as proof that the disc message is unused.

Source-only work: no emulator, UI, focus, controller, save, process-management, settings, or source edits. No translation drafted. All new files reside in this warning_trace directory. Source XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

Reproduce and check: `python -B work/remaining_frontend_context_001/warning_trace/analyze.py`, then the same command with `check`. The checker compares regenerated JSON exactly and rereads the unchanged XBE. Evidence includes 30 warning source records, 30 FES files, 28 completely decoded instruction ranges, two raw jump tables, literal filename references, and 66 related prompt source tags. Every instruction retains address, original bytes and file offset. INF raw UTF-16LE line bytes, source line and file hashes are retained without normalization. Raw source lines, not this report, govern exact wording.

## Selection and controller producer

### Front-end numbered and ALL warnings

0x148B30 first bypasses this handling for global state +0x10 == 5, or active screen +0x6C != 0. It walks controller slots 0..3 at [0x38DA74]+4+i*0x118. A zero handle is a disconnected slot. Selection is conditional on active participation/ownership, not every empty socket: the route scans four state records of size 0x18 for matching index and non-0x11 state; checks +0x25F, selected controller +0x7C, and screen slot records at +0xA0+i*0x14. Those state fields are preserved as numeric predicates, not given unproved mode names.

Upon eligible slot i, 0x148BAA sets manager+0x78 = 1<<i. Jump table 0x148C3C contains four branch targets in order: 0x148BD6, 0x148BDF, 0x148BE8, 0x148BF1. Their literals select warncontroller1.fes through warncontroller4.fes. The FES files select IDS_CONTROL_DISCONNECT_1 through _4 exactly. All three languages share this file/key relation.

If the scan has not seen a connected slot, there is no active warning (+0xCC == 0), and screen type is neither 2 nor 3, 0x148C23 selects warncontrollerall.fes and sets accepted mask +0x78 = 0xFF. Because numbered selection exits the scan early, the local flag is not an exhaustive independent four-port snapshot on every path; the active-warning gate prevents overriding the newly selected numbered warning. ALL therefore must not be summarized as an unconditional 'zero controllers' check divorced from these gates.

0x148AA0 passes the filename and screen object to 0x14E640. That enters parser 0x14D120, which passes the filename to 0x1742C0. Subsequent screen setup starts the overlay, sets manager+0xCC = 1, and stores its second argument in +0xCE. Front-end selectors pass 1; the GAME dispatcher passes 0. This is a real filename-to-parser join, not a direct-key xref assumption.

### In-game variants

0x1A1EB0 bypasses state +0x10 == 5, then walks the same four controller handle fields. It additionally tests current state +0x0C, global +0x25F and owner index +0x7C, or helper 0x15ED80. These predicates establish context filtering but do not establish every semantic mode label.

An eligible zero-handle slot calls 0x1489C0 with that slot. 0x148A03 saves the index at manager+0x7C; 0x148A1C/1F set masks +0x74 and +0x78 to 1<<index. State transition is set to 0x20 when prior state is 2, otherwise 0x40. Jump table 0x1A1F9C targets 0x1A1F3D, 0x1A1F54, 0x1A1F6B, 0x1A1F82, storing warncontroller1game.fes through warncontroller4game.fes into state+0x18. Dispatcher 0x1A1ABB takes that stored filename into 0x148AA0 with second argument zero and clears the pointer afterward. Each FES uses its corresponding IDS_CONTROL_DISCONNECT_n_GAME key and has one OPTION with nextscreen="dummy", no command. Plain numbered and ALL files have no OPTION.

### Producer of slot handles and input masks

0x173670 obtains device-change bitmasks. Its four-slot loop forms 1<<index. Removal calls 0x2CDA58 and clears the controller record; insertion pushes index 0..3, slot 0, and device type 0x2CCB48 into 0x2CDA02 and writes its returned handle at slot+4. The wrapper uses the second original argument as the device index and passes it to 0x2CE703. This joins warning numbers to the opened device's index. A complete named SDK/API identity or physical socket label mapping is not asserted from unsymbolized code alone.

0x1737A0 obtains state through 0x2CDC42 into handle-relative +4. This wrapper copies a packet counter followed by device payload bytes. Normalization starts from the low digital byte at handle-relative +8, then examines eight analog bytes at +0xA..+0x11. For indexes 0..5 the threshold is 30; for 6..7 it is 200. Passing thresholds ORs 1<<(8+index) into the mask. Current mask goes to controller-base+0x84; newly pressed bits (new XOR old) AND new go to +0x88, and released bits go to +0x8C. Thus the prior warning helper's +0x88 input is an edge-triggered normalized mask, not an arbitrary raw integer.

Internal 0x10 remains a digital input bit. Internal 0x100 is thresholded analog index 0. The secondary mask 0x220 combines digital 0x20 with analog index 1. Familiar Xbox constants are a plausible ABI match but not independent evidence naming these bits; physical START/A/B/Back labels are not promoted here.

## Recovery and button boundaries

While warning overlay +0xCC is active, 0x147520 calls helper 0x146710 (mask 0x10), then 0x1467D0 (0x100), or secondary 0x146950 (0x220), dispatching to 0x1510C0 or 0x1519A0. The first two routes differ in an auxiliary argument. The accepted controller mask is loaded from manager+0x78.

For front-end warnings, +0xCE == 1 causes a subsequent call to 0x14BF70. If the screen has no options, this function chooses the first bit in the accepted mask unless bit 0x10 is set. A numbered mask checks that exact slot's handle. The ALL mask 0xFF contains 0x10 and scans all four handles. Finding a nonzero handle calls the screen exit routine 0x14C6B0. The no-options front-end texts therefore do not require a button in this inspected recovery route.

GAME warnings set +0xCE == 0, so they do not use this automatic-reconnect call. They instead have one OPTION. The input dispatcher above can feed both 0x10 and 0x100 to the positive handler; the full final acceptance predicate, reconnection timing, special-screen flags and auxiliary-argument behavior have not been exhaustively joined. Source EN/FR/DE text explicitly instructs reconnect and START, but source wording is not proof that other buttons are rejected. Do not replace this with a claim of 'any button' either.

## Rendering and structural constraints

All 30 controller/disc FES copies contain exactly one STATIC with explicit STYLE_SYSTEM at verticalposition 0.42 and horizontalposition 0.5. This is a system-warning text path, not an assumption that ordinary ORNATE/SIMPLE styling applies.

The analyzer independently rereads construction instruction ranges already identified by storage_warning_consumers_001: STATIC factory 0x1503D0, base constructor 0x15CCE0, attribute slot 0x15D460, key copy bounded to 31 bytes, style override at 0x15D551, STYLE_SYSTEM => 31, manager style slot +0xE8, and text factory 0x137FD0. All these warning keys fit the key bound. The source style template specifies FONT_SYSTEM; the established project font mapping is enum 3. Constructor flag text+0x3A starts at zero, enabling the two-unit backslash/n newline consumer at 0x1373BB. This proves initial construction, not immunity to all later aliases/writers or actual runtime font residency.

Preserve controller numbers, the reconnect instruction, the GAME continuation instruction, and ALL's any-port meaning. Keep source newline controls under the established consumer policy. Do not substitute ordinary menu fonts, invent A/B icons from source text, or normalize the malformed disc thisscreen identity during context research.

## Disc warning and related prompts

IDS_WARNING_LOAD at source line 923 says the disc has a problem and may be dirty or damaged in EN, with matching FR/DE source records preserved. Its direct FES consumer is warnload.fes. All three copies name warncontrollerall.fes in their SCREEN thisscreen attribute. The declared scan of extracted/jam INF/FES and both ASCII/UTF-16LE searches of the source XBE are recorded. No warnload literal/producer has been established in XBE. Dynamic filename construction, data-based dispatch, alternate load paths and revision residue remain possible. This is a producer/reachability gap, not an unused verdict; wording context is disc-read failure, while exact triggering conditions/recovery actions are unproved.

IDS_PRESS_START is absent from the declared source INF/FES population and source XBE literal searches. It must not be silently aliased. Real neighboring keys are IDS_ATTRACT_BUTTON (Press START To Begin), IDS_ATTRACT_CONTROLLER (Insert A Controller To Begin), IDS_CHAR_SUBTITLE_ADD_PLAYER (join), IDS_CHAR_SUBTITLE_INSERT (insert controller), and IDS_CHAR_SUBTITLE_ADD_CPU (select CPU player). The evidence preserves EN/FR/DE records and 66 referring frontend tags. Attract demo/movie FES use STATIC for IDS_ATTRACT_BUTTON; character-selection FES use deadtext=ADD_PLAYER and completetext=ADD_CPU. Their complete state-dependent text producers and style/render lifetimes are outside this warning proof. Lack of a direct FES reference for an individual key is not evidence of non-use.

## Meaning-dependent questions still open

1. Does GAME continuation accept only the instructed START, or also A/another mapped input on the selected device? Prove the complete option-acceptance predicate and SDK button binding before adding exclusivity or alternative-button wording.
2. Which actual failure selects the disc warning, how is its filename obtained, and does the mismatched thisscreen field affect lookup, state or only bookkeeping? Do not approve behavior-dependent recovery text until resolved.
3. Are 'controller 1..4' strictly physical socket labels under the target SDK/device configuration? Device index linkage is proved; external ABI naming remains to be verified.
4. What selects the insert-controller vs join vs CPU prompt across each character-selection mode? Source attribute roles alone do not prove complete state semantics.

No runtime visibility, Korean glyph supply, clipping, final layout, exhaustive control flow or release eligibility is asserted.
