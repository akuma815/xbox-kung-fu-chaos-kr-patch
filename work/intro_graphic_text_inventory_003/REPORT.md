# intro_en geometry and external caption-band investigation 003

## Supported result
The selected VIDEO consumer actually computes the movie's logical destination as (0,60,640,420). Center anchoring and the 640x480 logical coordinate system are now supported by code, not merely guessed from FES values. Therefore a logical lower strip y420..480 exists outside the movie rectangle and is a credible native-overlay investigation target. It is not yet proved blank, black, physically visible or safe for captions.

Crucial limitation: VIDEO clips to its movie rectangle while drawing the movie and its effects. An external-band caption inserted at the formerly discussed after-movie/before-effects seam would still be clipped. The candidate architecture must draw after restoring clipping, or in the parent screen after VIDEO returns, and deliberately manage fades/exit/cleanup. Burning captions into the unchanged movie geometry cannot address a region outside that movie.

No layout composition, caption, source/media edit or code patch was made. 001 and002 remain unchanged.

## Selected-code identity and proof scope
Actual017's selection record pins PACKAGE_FREEZE, which pins candidate.expected_writes. That graph directly selects work/inf_count_xbe_candidate_001/default.development.xbe, SHA-256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. The source extracted/disc/default.xbe is ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Applying the four declared XBE writes to source bytes in memory reproduces the entire selected input exactly. No ISO was opened or rewritten.

Nine newly captured parser/init/draw ranges, all 26 earlier VIDEO-trace ranges, and the downstream worker's 16 ranges / 3 data ranges / 7 constants match this selected input byte-for-byte. Exact VA, file offsets, bytes, hashes and instruction lists are in code_evidence.json and draw/evidence.json. Counts overlap between packages and are not presented as a unique-code denominator. This establishes the selected input code behavior, not current running process memory or GPU execution.

002 already proved specialtrailer.fes occurs exactly in the selected front_end_en.group input, with VIDEO width 640, height 360, positions 0.5/0.5 and FILM_EFFECT_ATTRACT. This pass preserves and pins that evidence; paused title assets were not used.

## Attribute parsing to logical rectangle
- VIDEO attributes at 0x13A140 delegate to countdown 0x139BF0, which delegates to base-widget parser 0x15D460.
- Exact literals verticalposition and horizontalposition are compared; float parsing stores them at widget+8 and widget+4 respectively. width goes to+0x14; height uses helper 0x743F0 to parse into+0x18.
- VIDEO initialization 0x139EB3..0x139F0E reads those fields and constants 640 at 0x30AAA0, 480 at 0x30AA9C and 0.5 at 0x30A988. The float-to-integer helper 0x17A630 uses truncation via cvttss2si.
- Logical equations: left=trunc(horizontalposition*640-width/2); top=trunc(verticalposition*480-height/2); right=left+trunc(width); bottom=top+trunc(height).
- The selected values give exactly left 0, top 60, right 640, bottom 420, stored at movie+0x14/+0x18/+0x1C/+0x20. The movie is center-anchored, not top-left-anchored at 0.5.

These steps remove the earlier anchoring uncertainty at the logical-rectangle layer.

## Full source picture, draw transform and clipping
Source dimensions remain 640x368. Movie init 0x1D0549..0x1D0577 sets source coordinates from (0,0) to decoder width/height. Movie draw 0x1D0704..0x1D07AF passes that full source rectangle to the quad's UV setter, takes the destination width/height from the computed movie rectangle, and sets its top-left position. No CPU source crop from 368 to 360 rows or aspect-fit branch appears in this captured path. CPU intent is full-source sampling into a 360-unit-high destination.

The screen quad uses unit-square vertices and shader constants containing 2/640 and -2/480. The shader code and declaration are pinned, but the raw shader was not fully interpreted/executed in this bounded pass. Hence exact GPU clip-space math, pixel footprint, filtering and overscan remain outside the proof.

VIDEO also constructs a clipping rectangle at widget+0x100..+0x10C by scaling logical x/y with reciprocals 640/480 and graphics-query globals at 0x3821C4/0x3821C0. Their live values were not read. For target dimensions W,H, the derived rectangle corresponds to (0,H/8,W,7H/8), subject to conversion/device state. Do not substitute 640x480 as observed physical output.

At0x13A0DF..0x13A0EA, VIDEO calls 0x2BA300 with count 1 and this rectangle. That function writes horizontal/vertical GPU clipping commands. Movie draw and both fade/film-effect passes occur before 0x13A12C..0x13A131 calls the same routine with count 0, which substitutes the current viewport bounds. FILM_EFFECT_ATTRACT maps to effect enum 3 and the AttractFilmEffect loader path. No effect asset or title artwork was opened; its CPU draw occurs inside the rectangle-clipped interval. Unknown driver/effect state is not promoted to observed pixels.

## Why the lower strip is only a candidate
- A logical movie-external region is established. Its physical visibility and emptiness are not.
- specialtrailer declares negativebutton B and negativebuttontext IDS_BUTTON_BACK. That back prompt is a concrete possible consumer of outer-screen space. Its bounds and drawing order were not traced here.
- Screen background, other persistent widgets, aspect/display mode, active viewport, overscan, filtering and effect behavior remain unobserved.
- An overlay outside the movie needs a separate native text draw. No existing external-caption consumer, selected font residency, safe hook ABI, fade synchronization or cleanup implementation is established.
- Using the post-clipping-restore seam avoids the specific clipping problem but does not automatically preserve intended fade order, skip/exit behavior, timing or renderer state. The parent-screen approach similarly needs ownership/lifecycle checks.

Thus this result favors evaluating a native external-band overlay before covering character artwork. It does not select or authorize a patch architecture, and it does not make the in-picture candidate boxes in002 approved.

## Exact already-selected Korean character names
These are unchanged development-selected names from the hash-pinned group/INF checked in002, not new transliterations or movie-caption approvals.

- MASTER SHO-YU: 마스터 쇼-유
- CANDI ROLL: 캔디 롤
- XUI TAN SOUR: 쉬탄 사우어
- NINJA FU HIYA: 닌자 푸 히야
- CHOP & STYX: 촙 & 스틱스
- MONKEY THE MONKEY GOD: name identity only 손오공
- CAPTAIN WON TON: 캡틴 원톤
- LUCY CANNON: 루시 캐논

Menu PLAYER_CHIKI is Monkey, so THE MONKEY GOD remains additional unresolved video wording. STARRING, the production credit and PRESENTS A SHAO TING FILM are also not resolved by these eight name strings. See selected_names.json and the preserved002 mapping for IDs and full provenance.

## Actionable preview and verification plan
1. A static review may show a clearly labeled code-derived 640x480 schematic with movie rectangle y60..420 and a tentative one-line caption region, for example x40..600/y430..465. Put an unscaled 640x368 original adjacent. If the schematic resamples source into 640x360, disclose that transformation. Label unknown back-prompt/background occupancy rather than presenting the strip as confirmed empty. This would be an explanatory preview, not an in-game screenshot or approved geometry.
2. Before native overlay implementation, separately authorized observation of the unmodified specialtrailer route should capture active output mode, full screen bounds, B/back prompt, card periods and film effects. Confirm the entire lower strip and any crop/overscan, not just one favorable still. No new runtime work is authorized by this report.
3. Only if the outer region remains suitable, design one tightly scoped native overlay test using an already-selected short name and a controlled draw after clipping restore or in the parent screen. Validate glyph residency, renderer state, actual cue clock, fade/skip/natural end/reentry cleanup and no stale caption. Preserve original media bytes. Do not use the pre-restore after-movie seam for an external-band test.
4. Choose placement/reading windows and unresolved wording after that evidence. The short card durations in002 remain unchanged; static geometry does not solve reading time or authorize abbreviation.

## Preservation
All 83 manifested files in001 and all 722 in002 rechecked unchanged. Original and selected XBE inputs hash unchanged. Only003 scripts/evidence/reports were written; no binary output was saved from the in-memory comparison. No UI/runtime, media edit, ASR/audio playback, title asset, ISO change, XBE change, HDD/EEPROM/settings, installation or upload. Failed text decoding of one JSON was retried with its declared UTF-8 encoding; no external action was denied or left uncertain.
