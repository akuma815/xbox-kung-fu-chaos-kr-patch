# Saved-film alias compatibility 001

## Exact consequence

**An unrecognized old saved name is assigned stage/mode 0/0. The resulting display uses KUNGFU_MAIN thumbnails, preview and selected stage title. The persisted row title remains its original text.** This extends the earlier context report, which established graphics selection but did not yet join the selected title.

- Constructor 0x153b92/0x153b95 initializes list-record +0x20/+0x24 to zero. The failed recognition path at 0x15af4a goes directly to 0x15af72 without changing them.
- Table index 0 at 0x35dfc8 is fe_level_kungfu_mf; at 0x35e068 it is fe_level_kungfu_mf_icon.
- Selection update 0x15cad7..0x15caf1 also indexes 0x35dbd8 with those fields and creates style-14 text. Entry 0 is IDS_KUNGFU_MAIN_TITLE. Thus the selected stage caption can also be wrong.

## What does not depend on that guessed type in the inspected chain

- Navigation changes record+0x10, and playback eligibility tests selected/live fields +0x10/+0x1c. These checks do not consult recovered stage/mode.
- Playback 0x15c713 passes the enumerated ASCII directory+0x140. 0x19ec90 appends replay.dat and calls 0x185050, which opens that actual path.
- 0x1850b9..0x1850c3 reads 0xcc bytes from replay.dat into game/replay object+0x10 via 0x19ee90. This range includes +0x3c/+0x40. The reader checks byte count and digest; it does not take the guessed list-record stage/mode as file identity.
- Therefore wrong menu graphics/caption is established statically. Replay-load failure, wrong actual replay level, progression effects or corruption are not established. There was no runtime test or complete global alias analysis.

## Additive compatibility option A: preserve recognition

Keep the current localized aliases as the primary recognition population, then add a separate immutable-English fallback only when no primary alias matches. The fallback must contain the original English VALUE strings, not the same IDs passed back through the translated lookup. Each entry returns the original table level/mode pair.

This supports recognition of old English recordings while new Korean saved names use the current Korean aliases. It needs no migration, save rewrite or directory rename. Old row titles still appear in their stored English form; the selected stage caption comes from its separately localized title key. English-only fallback does not cover legacy French/German names.

All 14 exact original-English values and source-line hashes are retained in the JSON. A host-only model checked 14 x 4 slot examples (1, 9, 10, 99): every name uniquely matches its own original English alias within this population. This is neither a hook nor execution of generated code, and proves nothing about future Korean wording.

## Optional option B: Korean display for old names too

If old saved-film rows must also be relocalized, first recognize their identity reliably, then create a separate transient display string from the preserved slot prefix and adopted Korean alias. Pass that string only to the text constructor. Preserve the original Name field and actual directory completely.

**Never replace enumerated record+0x244 in place just to change its visible title.** Delete caller 0x15c878 passes that field to 0x1d7929; 0x1d7991 hashes the stored name to locate its directory and 0x1d79c8 checks its metadata. A display edit to the identity field would change the deletion target calculation. The inspected text constructor already copies the string, allowing an independent display value in principle; actual lifetime/hook design remains open.

Unrecognized/foreign saved names should remain unchanged rather than acquire a fabricated localized title. The choice between original stored row text and relocalized row text is a product decision. No option was implemented or selected.

## Scope and verification

No UI, emulator, process/focus/input operation, actual save, hook, translation, build or original-file edit. All 14 canonical alias rows still have empty translation and untranslated state. All existing reports were preserved. This addendum adds only its generator, JSON and Markdown.

Reproduce without rewriting: `python work/analysis/analyze_level_save_alias_compatibility_001.py --check`.

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

JSON contains 12 fully decoded byte windows, 63 downstream table cells, immutable English fallback population, source/ledger hashes, and all 56 host-model examples. Existing 34 context-report byte windows are independently revalidated.

- Full enumeration/render/selection/play/delete behavior has not run on the target.
- No exhaustive code-wide alias/dataflow proof excludes every extra consumer of list+0x20/+0x24.
- The playback header load is joined, but complete replay content interpretation and gameplay progression are outside this bounded audit.
- A compatibility feature needs emitted-code tests, all14 mapping tests, legacy/current language cases, memory/lifetime checks and permitted runtime tests.
- Alias translations remain unapproved and unselected; preserving source fallback is a design option, not implemented compatibility.
