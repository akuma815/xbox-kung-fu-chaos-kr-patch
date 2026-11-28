# Font asset loading 001

Static, file-only analysis of the original XBE. No source assets, previous candidates, reports, UI, focus, input or emulator state were changed. Machine-readable evidence: `work/analysis/font_asset_loading_001.json`; reproduction: `python workspace/scripts/analyze_font_asset_loading.py`.

## Result

The inspected path binds FONT_ORNATE=0 to `fe_font_ornate.abc` and texture key `fe_font_ornate`; FONT_NUMBER=1 to `fe_font_numbers.abc` / `fe_font_numbers`; FONT_SIMPLE=2 to `fe_font_simple.abc` / `fe_font_simple`; FONT_SYSTEM=3 to `fe_font_system.abc` / `fe_font_system`.

These are conditional static asset-name bindings, not proof that English assets are currently resident. The earlier TITLE/ACTION/OPTION routes therefore require ornate assets, and STATIC/SUBTITLE routes require simple assets. A system-only candidate cannot satisfy those font-family routes.

## Serialization to numeric font value

- `global_common/types.txt` declares `CEnumType Enum ()`. CEnumType constructor 0x12AF20 installs vtable 0x2F07F0; its +0x18 method pointer is 0x110A30, the enum-property reader.
- Font property registration 0x106425 uses type string `Enum`, and 0x10643C uses property name `Font`. 0x106439 computes template+0x24; 0x10644A stores that destination in the property descriptor. 0x106463 resolves the type descriptor by name.
- CEnum declaration reader 0x1142B0 copies each token into a list, appending before its sentinel. Lookup 0x1143B0 initializes its index to zero, compares names, increments once per list node, and returns the matching ordinal. This is inspected parser behavior, not an assumption about arbitrary TXT declaration order. The FONT enum in fontstyle.txt lists ORNATE, NUMBER, SIMPLE, SYSTEM in that order.
- Enum property reader 0x110A70 resolves the named enum, stores its object pointer at destination+0, calls the ordinal lookup at 0x110A90, and writes the value at destination+4 (0x110A99). Thus the Font member's numeric value is template+0x28.
- 0x136B12 copies template+0x28 to text object+0x18. That value indexes both tables: 0x136BF9 selects an ABC filename from 0x3608D0 and 0x136C90 selects a texture key from 0x3608C0.

The declaration/type parser dispatch and aliases are supported by source declarations and vtables. Full bootstrap execution and every alternative property writer are not exhaustively traced.

## Resident resource and texture consumers

ABC lookup 0x194A60 hashes the requested name through 0x194A20 (multiply by 129, add next byte) and searches loaded resource lists for the requested type and hash, stepping 0x1C bytes per entry. The caller supplies type 0. It takes resource entry+0x10, increments its reference count, and passes the data pointer in a temporary pair to glyph constructor 0x136150. Constructor 0x136179 loads pair+4 as ABC base, then records count and pointer to 24-byte records starting at +28.

The selected texture key is stored into the sprite setup descriptor's +0x34 field at 0x136C9C. Glyph constructor builds two sprites through 0x387C0. That function passes descriptor+0x34 to 0x38950, which calls 0x19E820. Its callback 0x19E7F0 calls named texture lookup 0x1F00A0 across dictionary entries. This establishes a name-based dictionary lookup boundary, not exact dictionary residency or GPU upload.

The report independently rereads original EN/DE/FR group containers and verifies all twelve ABC files and each language TXD against their actual group-member slices. Each expected texture key exists in that TXD. It records container/member hashes, offsets, ABC headers and texture headers. The assets are TXD textures, not standalone FTC files.

## Language selection boundary

0x174AC0 obtains system values, selects suffixes `en`, `de`, `fr`, or `ja` through a jump table, checks a formatted `%sglobal_%s.group` path, and falls back via 0x382234 when unavailable. The selected suffix is stored at 0x382240. The group loader's formatting range 0x194C10 also reads 0x382240.

This locates the language selector and its use in group-path construction. It does not establish the actual current language, all global-group load calls, whether multiple dictionaries are resident, duplicate-key precedence, or the whole load/relocation/upload/lifetime path. English remains a conditional source branch, not an observed runtime fact.

## ABC height and UV result

The three system header values must not be conflated:

- ABC +4 = 26: glyph metric height. 0x13617C loads it into glyph+0xF4. 0x136279 and 0x13628A convert and multiply it by the supplied font scale; the result becomes quad height. Glyph record+0x12 supplies quad width. Thus changing metric height changes geometry.
- ABC +8 = 512: atlas-width metadata.
- ABC +12 = 256: atlas-height metadata. Neither +8 nor +12 is loaded in the inspected glyph-construction and geometry/UV path.

0x1362AC copies the glyph record's four floating-point UV values and dispatches sprite vtable+0x18, resolved to 0x14E50. Font sprite setup uses flags 0x147. UV writer 0x14E71 tests flag 0x800, which is clear in this setup, so the writer bypasses optional normalization and copies the stored normalized coordinates into quad vertices. The optional branch uses sprite factors derived from actual texture dimensions, not ABC atlas metadata.

Consequently, changing ABC +12 from 256 to 512 alone does not renormalize UVs on this path and does not double the 26-pixel metric height. An expanded atlas needs explicitly regenerated UV values appropriate to the new layout. This supports keeping metric height unchanged while updating atlas metadata and UVs together; it does not approve any existing candidate or prove texture-size limits. Do not state that +12 is globally unused: other consumers or earlier transforms have not been exhaustively excluded.

## Evidence quality and next gates

JSON preserves exact addresses, file offsets, instruction bytes and decoded instructions for 19 bounded ranges, six pointer tables, twelve source font records, and source hashes. Every selected range decodes fully, and report readback and unchanged XBE hash checks pass. No claim is made that arbitrary bounded ranges are complete functions.

Next integration gates: preserve per-family metrics; regenerate UVs with atlas layout; join built group members and texture identities; verify resource lifetime and upload; then, only when UI work is allowed, verify actual language selection, Hangul glyph rendering, spacing, clipping and state changes. No runtime verification was performed.

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635
