# Action HUD native development candidate 001

Status: STATIC PASS, independent candidate review PENDING, human artwork approval PENDING, runtime NOT_RUN. Not a release or distribution-eligible artifact. No ISO created. No UI, input, game process, live HDD, EEPROM or cloud transfer used. All writes are confined to this directory.

## Selection and inputs
Selection was recorded before candidate writes. Galmuri is selected for all fourteen exact authored phrases; hud_trip uses Trip24_no_shadow/native.png (24px core, 1px outline, no offset shadow). All other images use the Galmuri *_new.png glyph layer. Wider_canvas masks from the frozen plan are development-adopted. The original plan remains unchanged. Exact source clean-reference RGBA and selected composite hashes are enforced. Wording, punctuation, spacing and control tokens remain as authored. The font, cmap, glyph presence and exact render recipe are checked; recipe PNG rerender is byte-identical.

selection.json binds the input plans, terminal addendum, wording, art, source PNGs, consumer evidence and upstream verification hashes. adopted_spec.json converts the selected mask into the verified codec interface. The immutable source is the independently verified ISO009 working global_en.group/TXD, resolved by member/native name. This stage rehashes the full working group/TXD, not the entire ISO; inherited exact ISO009 named-extent evidence is pinned.

## Native result
Cumulative009 plus14 action HUD assets. All native headers remain92 bytes, Xbox format15 BC3, one mip, original dimensions. 3,792 blocks changed,47,339 bytes. Headers, chunks, archive metadata, other members and padding are byte-exact. All59 other natives are individually hashed and identical, including prior HUD16, locked and font assets. No-op is byte-identical. Reversal of every expected write restores the entire original009 TXD/group exactly. Every final changed byte is explained by a nonoverlapping allowed block write.

TXD SHA256: 999f21d10a5fde4cc90ff35516c21442ff12f256a3119a123ee42fd6062b4dcf
Group SHA256: 088b0d3422e14c39ee401318a89c3e0f1f1be27d0d64fa33a97f3088ad09df10

## Verification and quality
Repeat native encoding is exact. The canonical codec always uses four-color BC3 even when c0<=c1; independent reference/Pillow agreement is <=1 channel value, including three endpoint-order boundary fixtures. All fourteen outputs have exact selected alpha values/support/bounds, zero alpha error, no glyph spill, exact protected RGBA and exact protected encoded blocks. Visible premultiplied RGB mean absolute error ranges0.5874..0.9878 on0..255 scale. Per-image source-to-selected-art and decoded-to-selected-art errors are in review.json; these distinguish replacement distance from compression error.

86 mutation controls reject stale inputs, overlap, wrong native writer, invalid blocks, altered literals/art/font-recipe pin, protected/header edits, all59 sibling edits, truncation and archive metadata. Full-mask hud_double is explicitly exercised with header and sibling protection. A supplemental missing-cmap fixture rejects missing glyphs.

## Review artifacts
candidate_001 contains actual BC3 payloads, BC3-decoded native PNGs, exact clean references, source/art/native background comparisons, persisted TXD/group and expected-write plan. PNGs are diagnostics, not game results.

comparison_native.png shows native pixels. comparison_*_descriptor.png are the preferred consumer-aspect diagnostics: native-width scaling with a32-unit descriptor height, including assets whose source texture is64px high. Earlier comparison_consumer.png, comparison_smallest.png and comparison_consumer75.png are uniform texture-scale diagnostics only, not the consumer descriptor aspect. Smallest and75% views are stress samples, not universal runtime scales. Taunt/counter style applicability remains provisional as in the plan; shared style3 neighbors have separate exact recipes.

composition_Source.png and composition_BC3.png plus compositions/ compare10 exact token recipes at base, trough, terminal.95 and.99. They use actual decoded candidate textures and unchanged decoded KO/KILL and digits; digits come from hash-verified global_common.txd. Token advance is0.8 times descriptor width. All40 views per source/candidate have zero alpha>=32 neighbor collisions. neighbor_recipes.json binds all native identities and geometry. Terminal geometry uses the addendum cubic horizontal growth, linear vertical squash and nominal50%/10% alpha; actual tint, channel/rounding and GPU sampling are unverified. Late fading is not a full-readability gate.

Viewed the smallest uniform-scale board and BC3 neighbor board: selected-art/native appearance closely matches, no new visible collision in these diagnostics. Technical tradeoffs remain crisp square rather than angular-brush Korean, narrower short words, Trip1px side margins, unverified fast motion and runtime tint. No human art decision is implied.

## Reproduction
From this directory: python pipeline.py --output NEW_NOOP_DIRECTORY; python pipeline.py --selection selection.json --output NEW_CANDIDATE_DIRECTORY. Output names must be new. python verify.py verifies the frozen candidate and hashes without writing. verify.py --record is initial evidence creation only. compose.py, descriptor_boards.py and supplement.py are initial diagnostic creators, not game mutators. Python/Pillow/fontTools/FreeType versions are pinned in the selected font verification inputs. All final bundle files are frozen by final_hashes.json (manifest excludes itself).
