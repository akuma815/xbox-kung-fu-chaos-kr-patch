# Independent saved-film alias review 001

## Decision and scope

Fourteen parent-authored proposals reviewed without editing or choosing alternate prose. All remain research candidates outside catalog015 and every build. Terms, human, runtime, release and build approval are **false**. The exact draft SHA256 is `05ff0976b99d94ee467212cfde56cfc916596630e0a363cff50aee10df1e1b97`. `pins.json` fixes source/context/font/review inputs; `report.json` supplies every measured slot and matcher case.

The original 42 EN/FR/DE names, all fourteen current Korean film-title links, source descriptions, corrected context002, compatibility001, design002 and machinecode001 were considered. The installed skill is create-kr-patch 3.4.0; translation and reinsertion guidance governs this review. The requested e9 locator was not in this worker's skill aliases; its available e8 locator resolves that installed skill.

No mechanical discrepancy was identified in candidate identity, stage/mode, separator or English control contract. Semantic acceptability is not mechanically approved. Specific adaptation choices below require human judgment; title reuse is consistency evidence, not permission to lose source tone or wordplay.

## Individual semantic review

All fourteen use 촬영 for English Shoot. This is supported by film-making context and French Tournage, not weapon shooting. German often omits this suffix. No action, player, timestamp or stage enumeration is invented by the suffix.

1. TITANIC MF, 3/0: **타이타닉 촬영**. Exactly matches the current 타이타닉 title plus 촬영. EN Gigantic Crack Shoot and DE Der ganz große Graben emphasize a huge crack/trench; FR Naufrage titanesque emphasizes a titanic shipwreck. The ship/iceberg setting supports the reference, but the English fracture/size joke is lost and the allusion becomes a direct movie name. This is a material inherited adaptation decision for human review, not a literal equivalent.
2. TITANIC DS, 3/2: **작은 빙산의 큰 소동 촬영**. Matches the current deleted-scene title. EN Big Trouble Shoot is a short alias; DE Ärger mit den Eisbergen and the bouncing-iceberg source description support iceberg trouble. FR Les aventures de Jack la Poisse adapts differently. The added small/large contrast is inherited from the title and requires its wording approval; no wrong-stage reading found.
3. DINOSAUR MF, 4/0: **공룡의 습격 촬영**. Matches the current title. EN Enter the Dino Shoot / FR Opération dino / DE Der Saurier establish dinosaur identity; the Jurassic combat description supports it. 습격 is a title adaptation rather than a literal rendering of Enter. Martial-arts movie wordplay remains a human adaptation question.
4. DINOSAUR DS, 4/2: **분노의 물고기 촬영**. Matches current title and closely preserves Fish of Fury / La fureur du poisson. German Todesfische takes a different angle. Fish identity and martial-arts-parody structure survive; no concrete semantic mismatch found.
5. SCIFI MF, 5/0: **복수의 날 촬영**. Matches current title and the Revengeance Day / Vengeance Day identity. The unusual English portmanteau/parody is regularized, an inherited stylistic choice. French's trailing space is historical identity data, not something the Korean proposal should acquire.
6. SCIFI DS, 5/2: **최악의 근접 조우 촬영**. Matches full current title. The short EN alias is Close Encounter Shoot, FR Rencontres du pire type preserves worst-kind wording, and DE Unheimliche Begegnung establishes the encounter reference. 최악의 is source-supported through the full-title/French context; the shorter alias need not omit it. No stage confusion found.
7. ADVENTURE MF, 2/0: **안개 짙은 밤의 결투 촬영**. Matches current title. EN Living Fog and FR Brouillard vivant / DE Lebender Nebel retain living-fog meaning. The Korean title instead foregrounds a foggy-night duel. The haunted-tomb combat setting supports mood, but living/animate fog is not retained literally and 밤/결투 are expanded title framing. Human approval must cover this adaptation, not merely the shared stage key.
8. ADVENTURE DS, 2/2: **죽도록 튀겨라 촬영**. Matches current title. EN Fry Hard is a cooking/action-film pun; DE Schmor in der Hölle supports the burning/frying register while FR Une minute en enfer localizes the parody differently. Korean retains frying and intensity, with an imperative title style. Requires human parody/voice approval; no concrete identity discrepancy found.
9. FOREST MF, 1/0: **못생긴 공주 촬영**. Closely follows Ugly Princess / Horrible princesse / Die hässliche Prinzessin. Deliberately shorter than 좋은 것과 나쁜 것, 그리고 못생긴 공주, exactly as the source SAVE alias is shorter than the full film title. This is coherent; no need to copy every full-title phrase. Human wording approval remains pending.
10. FOREST DS, 1/2: **장대 넷 촬영**. Preserves Four Poles / Quatre mâts / Vier Stangen. Shorter than 장대 넷과 공주 하나 but consistent with source alias scope and the princess-throwing stage. Four is protected semantic information and retained. No concrete discrepancy found.
11. KUNGFU MF, 0/0: **어느 주정뱅이의 전설 촬영**. Matches current title, but EN Drunken Bastards and FR Maîtres ivrognes / DE Trunkenbolde refer to plural drunken people with rougher tone. The Korean title is singular, softened and adds legend framing. This inherited material tone/number adaptation needs human approval. It is not automatically legitimized by title consistency.
12. KUNGFU DS, 0/2: **물소용돌이 촬영**. Matches current title and Waterwhirl / Tourbillon aquatique / Wasserwirbel. The rotating-pole description is compatible with this title reference. No concrete semantic discrepancy found.
13. WAREHOUSE MF, 6/0: **평론가 촬영**. Follows the short English Critic alias; FR Critique is compatible while DE Filmkritik für Jedermann uses the fuller theme. Shorter than 누구나 평론가 without losing the source short-alias identity. The noun refers to the critic/title, not an instruction to critique a recording. Human wording approval pending.
14. WAREHOUSE DS, 6/2: **대단원 촬영**. Preserves Big End as a finale, compatible with DE Ende von Shao Ting and full current 샤오 팅의 대단원. FR La main de fer is a separate localization. Omitting Shao Ting follows the English short alias; the fuller title context identifies the mode. Human approval should cover finale/parody nuance; no wrong-stage finding.

Ten proposals equal their current full-title candidates plus 촬영. Four intentionally retain short-alias scope (Ugly Princess, Four Poles, Critic, Big End). None is a new approved term or chosen final wording.

## Storage, recognition and source fidelity

Actual table 0x35DE88 has seven MF/null/DS groups: KUNGFU, FOREST, ADVENTURE, TITANIC, DINOSAUR, SCIFI, WAREHOUSE. Modes are 0 and 2. The verifier rechecks all 40 table cells and the 46 corrected context/compatibility code windows against the original XBE bytes. It checks each of 42 source alias lines directly against the extracted language INF and against remaining_frontend_context_001; separators remain exact dots. No key-suffix guessing is used for stage assignment.

The complete stored name is decimal slot + dot + one hardcoded space + alias. The conservative capacity is 127 UTF-16 units excluding NUL, not 127 alias units and not pixels. The source composition uses unbounded concatenation, so the bound is a required construction check rather than a graceful-truncation claim. No CR/LF, NUL, quote, renderer escape, scale prefix or trailing space is added by the proposals.

Historical French literal backslash+n, inner quotes and the SCIFI MF trailing space remain byte-exact in the registry. They are not normalized. Changing literal backslash+n to an actual newline or removing the trailing space fails recognition. A changed candidate generation must be added beside shipped values, not replace them. These fourteen candidates are **not shipped Korean history**.

## Reproducible technical checks

From the project root: `python -B work/save_alias_candidate_review_001/review.py --check`.

`review.py` uses an independent full-string regular-expression/set oracle. It does not import the author's matcher or execute emitted instructions. Every original42 and candidate14 alias is checked over slots1..99 (5,544 positive cases). All cases must recover the exact pair. Tests also cover malformed prefixes, case changes, extra text, unknown and malformed strings, literal escapes, exact whitespace, same-pair duplicates, conflicting-pair ambiguity, nested phrases, 127/128-unit boundaries, forbidden raw controls and malformed packed tables. Packed table roundtrip is a host data-format check only.

The verifier computes actual SIMPLE005 ABC left/advance metrics for all 1,386 candidate-slot combinations, using style20 scale0.9 and its 23-unit font header height. It fails no glyph silently: missing glyphs are listed and width becomes null. Exact per-slot widths and code-unit counts are in report.json. Source fontstyle bytes and the ABC payload's manifest hash are checked. This is actual candidate-metric arithmetic, not a renderer test or glyph-residency proof; x87 intermediate precision, clipping, alpha/ink support, GPU filtering and safe-area/row interaction are not certified. A source rectangle difference is not used as a fitting-width threshold.

The proposed KRSC1 hash is checked against every parsed source key in all three language INF files using the documented multiplier129 function. Existing hash-collision groups are recorded separately. Final integrated INF keys must be checked again. Full stored-name directory hashes use the source 48-bit modulus model and are compared across this exact 5,544-name population; lack of a collision here would not prove global absence of collisions.

## What remains open

The original recognizer searches current aliases as substrings, so merely inserting these Korean names can leave older names classified as stage/mode0/0 with wrong thumbnails and selected caption. This review's successful oracle does **not** fix that code. Original stored row wording remains visible; playback uses the enumerated path and deletion hashes original Name. Neither should be rewritten for presentation. No save was accessed, renamed, migrated, created or deleted.

Machinecode001 still has no emitted-block execution evidence. Real INF parser/loader acceptance, atomic code/table integration, modified-XBE loader acceptance, complete reference/ISA gates and actual list/play/delete/reset/reload regression remain open. Source and candidate bytes were only read; new outputs are confined to this review directory. No UI, emulator, application window, catalog promotion, source mutation, product artifact or release claim was made.
