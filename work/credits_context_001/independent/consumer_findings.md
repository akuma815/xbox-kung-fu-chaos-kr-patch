# Independent credits consumer check

Source-only inspection. No UI, process management, runtime, emulator, personal saves, translation or game edits. The original XBE SHA-256 is ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. All 26 instruction ranges in work/analysis/character_bio_consumer_001.json were compared back to actual original XBE bytes and match.

## Credits-specific defaults and ordering

- Constructor 0x152561 stores row base 20 at +0x22888; 0x15256B stores zero line spacing at +0x2288C. Left/right margins at +0x22890/+0x22894 are 100/50. Credits FES supplies neither, so nominal rectangle is X=100..590, width490, not biography width425.
- Constructor 0x15258F makes userinput zero. Credits FES does not override it. Default scroll speed is 0.55, but the nonzero timeout overrides it in initialization.
- Handler maps textfile to immediate 0x153080 call (0x1528D1), scrollpos to +0x2287C, timeout to +0x228A4. FES source order is textfile, scrollpos=-380, timeout=185.0. Initialization 0x152865..877 sets speed = maximum_scroll / (timeout * constant at0x30AA04). Actual constant is60. Update 0x152B15..2A multiplies elapsed-time field by60 and this speed. Thus algebraically speed is maximum_scroll/185 per elapsed-time unit; no runtime timing guarantee is made.
- Every update clamps scrollpos between zero and maximum_scroll (0x152AF5..0x152B54). In particular -380 is not evidence of a lasting negative initial scroll position. Do not repair or reinterpret the source based on this static observation alone.
- The COUNTDOWN source names specialfeatures.fes and time185; this check does not audit the separate countdown implementation or entrance/exit scheduling.

## Font and stream behavior

- Direct original pointer table 0x3608C0 names fe_font_ornate; 0x3608D0 names fe_font_ornate.abc. Thus f0 is ORNATE. f2 at table+8 is SIMPLE. Credits {t6} title is f0, unlike biography f2 titles.
- Source row6 style definition T5 has a literal trailing space. It allocates a display row; six other definition rows do not. Physical row373 is {t1} only and allocates none. EN total373 physical rows,366 display slots, maximum59 UTF-16 payload units, cumulative advance7324, maximum scroll6844. Width/coverage and runtime fit remain separate questions.
- Original source-only parser in verify_sources.py retains all rows and controls, source SHA checks, exact byte reconstruction and fixed-source CRLF/BOM checks. It is deliberately independent of the parent's producer and the biography model. It is not a target-language authoring validator.

## Language discrepancies

- Both FR and DE move Jason Evans from English row68 to localized row72, after Laura Kippax; this is a source-order difference, not translated prose.
- Peter G. Kim (Volt), EN row163, is absent in both FR and DE. English remains the preservation baseline.
- Both localized files add localized voice credits. French source includes Captin Won Ton spelling and Candi rather than Candi Roll in those additional lines. These are recorded source differences, not corrections to adopt.
- Localized files translate legal prose and wrap it differently. This does not authorize changes to English legal attribution. Complete differences, not only selected discrepancies, are in independent_sources.json.

## Reproduction and mutation checks

Run python -B work/credits_context_001/independent/verify_sources.py from the project root. On an existing output it compares newly generated deterministic bytes, never overwrites the report. Six tests mutate memory-only copies of BOM, name, legal year, style, significant trailing space and final bytes. All are rejected by the fixed-source identity gate. This establishes source preservation checks, not target translation validity.
