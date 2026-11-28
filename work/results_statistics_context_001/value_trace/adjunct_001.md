# Value trace adjunct 001

This is a separate addition. value_context.json, report.json and report.md remain unchanged. All evidence is static source-only, on the same XBE revision. No runtime work.

## MULTISTAT font separation

At 0x144C49 the selected stat key comes from table 0x346698. The label is created at 0x144C5F using style 29, passed at 0x144C5B. For each inspected player result, 0x144CFB supplies style 27 to 0x1C12B0 at 0x144D01. The formatter forwards that style to the raw UTF-16 factory 0x138060. This factory indexes manager+0x6C+4*style.

The style loader resolves STYLE_STAT_RESULT into manager+0xD8 (27), STYLE_MULTI_STAT_HEADER into manager+0xE0 (29). English fontstyle.txt binds them to FONT_SIMPLE at scales 1.0 and 0.85 respectively. Both labels and values therefore have conditional SIMPLE joins for this MULTISTAT route, but are independently created and do not share an inferred style. This differs from SINGLESTAT's style28/30 ORNATE pairing. FONT_NUMBER from STYLE_STATISTIC must not be substituted merely because this is numeric text.

## IDS_PERCENTAGE consumers

Both requested references consume completion progress from 0x15F0C0 with global profile pointer [0x38D6EC], not a STAT_* numerator/denominator record.

1. 0x1457C0..0x14589F: truncate returned float32, format UTF-16 %d, append localized IDS_PERCENTAGE (lookup at0x145814), append a literal space, append IDS_UNLOCKED. Create one text object using style42, at0x145884..0x145889. Loader binds42 to STYLE_UNLOCK_PROGRESS_BAR, source FONT_ORNATE scale0.8.
2. 0x1522A0..0x1523BC: call the same getter; discard any old object; create a new one only when returned progress is greater than1 according to the x87 comparison. Format truncated float32 as %d, append IDS_PERCENTAGE at0x152334, then two UTF-16 literal strings backslash and n, then IDS_UNLOCKED. Factory style41 at0x1523B2..0x1523B7 maps to STYLE_UNLOCK_PROGRESS, source FONT_ORNATE scale0.6. The built text includes the backslash-n escape sequence; actual line-break interpretation is outside this adjunct.

Thus these two IDS_PERCENTAGE references do not establish a percent suffix for STAT_STUNTMEN_ACCURACY or other type2 generic statistic values. The complete text containing the localized suffix uses the stated ORNATE style, independently of MULTISTAT numeric SIMPLE.

## Nasty Deaths increment evidence

STAT_SUICIDE_DEATHS is index27: N=[stats+0x3D4+4*player], active byte stats+0x3D0. It uses the ordinary integer formatter. Its English label is Nasty Deaths; no inference about player intention is justified by the internal key.

The fully captured function0x196B20..0x196E3E is a life-loss handler with multiple gameplay gates and side effects. Near its end, at0x196D8D, it tests victim+0x7C4, then pointer victim+0x7BC, then calls that object's vtable+8. When the flag is zero, the pointer is null, or the callback returns null, it takes0x196DF4 and increments the victim's Nasty Deaths counter by1 at0x196E19. When all three attribution steps succeed, it instead obtains the returned actor's player ID and increments STAT_LIVES_TAKEN (index31,N+0x464) for that actor at0x196DCF. Freeze byte stats+0x67C suppresses these writes. Therefore one exact route is a death lacking a resolved credited actor, not an explicit test of intentional self-killing.

The code pointer0x196B20 is stored at0x2E6620. Callback class naming, every event sender, the origin of +0x7C4/+0x7BC, and all causes that lack attribution remain unresolved. Other candidate increments were located around0x1974E8,0x197EF9 and0x199490, but this adjunct does not generalize their entry conditions from the first function. A separately inspected survival callback contains a surprising register-dependent branch; it was not used to strengthen the claim. Falls, hazards, knock-outs, deliberate self-kills and loss of killer attribution cannot be collapsed without tracing those event routes.

## Verification and limits

adjunct_001.json contains exact bytes and gap-free decoded ranges, UTF-16 delimiter bytes, source font-style blocks and hashes. build_adjunct_001.py creates it only if absent with --write; without the flag it recomputes and compares. It asserts the original value_context.json digest before and after, verifies all three original source guards, tests changed-style and wrong-font assertions, and confirms the raw stat index/offset arithmetic. No Korean wording is drafted. Static bindings do not prove current selection, visual appearance, clipping or execution.
