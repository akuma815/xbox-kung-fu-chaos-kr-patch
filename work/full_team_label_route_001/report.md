# Full team label route 001: MULTIRESULT bounded negative

## Result

Four IDS_PLAYER_TEAM_{ONE,TWO,THREE,FOUR}_FULL entries remain unresolved. No selection, style/font allocation, translated wording, build or product change is proposed. Audit018 and catalog017 were read and hashed. Existing short PLAYER_TEAM_* enum/toggle routes are not repeated as evidence for full names.

The new discriminating result is that the obvious MULTIRESULT score-text slot and its neighboring team/state-transition pointer tables are different kinds of consumers. Assigning their styles to the four full names would be incorrect.

## Concrete trace and constraints

- English battleresults.fes has MULTIRESULT without type; champresultsmain.fes sets RESULT_TYPE_CHAMPIONSHIP. Factory 0x14D595 calls allocator 0x1504D0, constructor 0x140C20. Its vtable at 0x2EC450 binds initialize 0x140EE0, draw 0x141E50, parser 0x140D90 and state update 0x1420E0. Type defaults to 0; 0x140EA0 maps championship to 1 and battle to 0.
- Row builder 0x141C50 allocates 0x70-byte rows. It initializes text slot +0x50 to zero, copies group identity from session+[player offset]+0x3C into row+0x14, obtains row+0x18 from session+0xA8+0x50*group, sorts/group-counts rows and records count in +0x1C. This is an index/value route, not a full-name key lookup.
- In 0x1411C0, type 0 builds marker resources. The nonzero-type branch 0x1413F1..0x14143F passes row+0x18, a stack buffer and radix 10 to 0x208A37. The complete helper chain 0x208A37 -> 0x20C6D4 -> 0x20C696 emits integer digits (optional minus), then 0x20C655 widens bytes to UTF-16. This establishes a concrete alphabet constraint: this producer does not construct an IDS key or localized team name.
- 0x141435 sets style 19 and 0x14143A calls the raw UTF-16 factory 0x138060, storing the object into row+0x50. Layout 0x1415F0 passes that object to 0x1376F0 at 0x141679. Draw 0x141E50 reads the same slot and calls 0x136F60, including 0x141F5C, 0x141FCF and 0x142079. This is a score-text chain only, not a new full-name style/font join. No assertion about actual Korean layout or residency follows.
- State update 0x1420E0 selects group status paths at 0x36021C using row+0x14 if row+0x1C > 1; otherwise character status paths at 0x3601F8. Its special session branch selects battle/championship team paths 0x2EC7EC/0x2EC7C4 or character paths from tables 0x36022C/0x360250. At 0x142261..0x142268 those paths feed 0xB4C70 with manager [0x38D9B4]. The returned object's virtual +0x30 provides a float stored at widget+0x118. These are concrete front_end\\director resource paths, not four IDS_* key pointers passed to INF lookup. Downstream resource contents/callbacks are not exhaustively traced, so this is not proof that director assets can never expose text.

## Scope and stopping condition

This pass adds factory/row/table ownership and the numeric formatter constraint. It does not simply rerun the previous missing-full-literal scan. probe.py is exploratory candidate discovery/disassembly only; only evidence.json's gap-free, source-hashed ranges support the conclusions. Call paths inside shared helpers, dynamically supplied text, other widgets, later modifications and resource-internal content are not exhausted. Four full names must stay unresolved, not unused.

The likely direct result-text hypothesis is now rejected for row+0x50 under the captured initialization. Further identical literal or team-table scans would not discriminate the remaining explanations, so this pass stops without promoting a route.

## Specific next observation

With separate permission for a nonintrusive runtime session, observe a team battle result and championship main-result transition on an identified unchanged artifact. Capture both INF lookup/factory requests (0x137FD0 and its underlying lookup) and raw text factory 0x138060, with callsite, ASCII key or UTF-16 payload, style and returned object. Follow the object through layout/draw. Record MULTIRESULT state +0x7C and row +0x14/+0x1C/+0x50 so a numeric result is not mistaken for a team-name request. A full-name lookup elsewhere would identify the missing caller; no request during those exact paths only narrows those tested paths. If runtime remains disallowed, the next distinct static question is whether the resources selected by 0x142268 have embedded text/callback metadata that can invoke localization, rather than repeating enum or pointer scans.

## Reproduction and preservation

Run from project root:

    python -B work/full_team_label_route_001/analyze.py

It recomputes evidence.json, verifies original XBE SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635, input hashes, full-name unresolved status, vtable slots and exact numeric-producer opcodes. Twelve contiguous instruction ranges, three pointer tables with targets, original two FES files and source/catalog/audit hashes are retained. The numeric style mutation fixture rejects 20 in place of actual 19. This is a static local assertion, not execution or independent review.

Only work/full_team_label_route_001 was written. No UI, input, emulator, live HDD, EEPROM, title movie, external upload, Korean prose, font, ISO, catalog or source modification occurred.
