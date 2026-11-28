# Expanded data resources 005

Local non-distributable development candidates only. No ISO was created.

- global_en.group selects exactly 995 current catalog015 reviewed-but-unapproved drafts and the accepted three-font005 dictionary. All other 120 primary rows remain source-exact: 22 unknown routes and 98 untranslated. These are open localization work, not release-scope exclusions. All 14 save aliases remain source-exact.
- spacing1/front_end_en.group and spacing2/front_end_en.group each include nine biographies (119 semantic units), 80 translated credits rows, and the corresponding existing unadopted FES line-spacing option. 293 raw credits rows and all 19 legal rows remain unchanged. No preference was chosen.
- Global has 58 original-order members, five changed and 53 preserved. Frontend has 109, eleven changed and 98 preserved. The original prefix sizes are 4096 and 6144 bytes. The only permitted prefix writes are payload length at +8 and each original directory record's sector/size pair at +8/+12. All other prefix metadata remains exact.
- Every archive is packed contiguously in original order with 2048-byte zero alignment. Directory and sequential views agree. Full byte coverage, no-op and inverse source roundtrips, 24 archive negative mutations, and byte-identical replay passed.
- Current preflight009 is reproduced through draft_checkpoint_007.check_text, including its exact six literal-percent and two authored decade contracts. No blanket numeric/percent relaxation or prose transformation is used. Four additional contract mutations are recorded in completion.json.
- Accepted metric graph was freshly recomputed: 1298 profiles, zero missing-glyph rows and zero individual 640x480 overflows. Styles3/4 additionally pass their 640x200 check. These are not full-widget, whole-screen or runtime passes.

## Replay
Run from the project root:

    python -B work/expanded_text_resources_005/build.py --verify

The existing fixed pins.json is the authoritative input closure for this candidate. --verify performs no file writes. build.py without --verify refuses existing output collisions; do not regenerate the frozen pin manifest to bless changed inputs. This directory contains source-derived private development assets and must not be committed or distributed.

## Open acceptance gates
Human wording/design approval, actual game consumer routes, GPU support for 2048-high textures, transient/peak memory and residency, clipping/overlap, scrolling and timing, accepted game states and full-product verification remain unverified. Original media, canonical ledger, ISO004, XBE, saves, title imagery/video, external demo and every prior artifact were left untouched.
