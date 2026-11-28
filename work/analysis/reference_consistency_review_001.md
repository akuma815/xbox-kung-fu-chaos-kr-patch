# Reference consistency candidate review001

**Four individually authored full candidates reviewed. No new source/context error found. Mechanical and reference checks pass; all four remain unselected and unapproved.**

The current catalog remains426 records. These are four alternative wordings for existing IDs, not four new translated IDs. This review does not alter selection.

## Per-record review

### global_en:LOCK_GAME_CHAMPIONSHIP

- Source: `Get 3 Stars On Close Encounters Of The Worst Kind To Unlock`
- Previous: `‘최악과의 조우’에서 별 3개를 획득하면 해제`
- Candidate: `‘최악의 근접 조우’에서 별 3개를 획득하면 해제`
- Previous wording ID: `ui-title-menu-draft-001:global_en:LOCK_GAME_CHAMPIONSHIP`
- New wording ID: `reference-consistency-candidates-001:global_en:LOCK_GAME_CHAMPIONSHIP`
- The full candidate retains Get3 Stars and unlock condition and names the same SCIFI_DELETED level as the current title pair and Lucy lock. It does not inherit the Lucy lock five-star requirement. Close Encounters versus Close Encounter remains an original source difference, not an edit to the baseline.
- Remaining: The shared Korean title adaptation and presentation remain unapproved. A match to current candidates is not official-title or runtime-threshold approval.

### global_en:IDS_POWER_UP_TITLE

- Source: `Power-up With Taunting`
- Previous: `도발로 파워업`
- Candidate: `조롱으로 파워업`
- Previous wording ID: `ui-battle-flow-draft-001:global_en:IDS_POWER_UP_TITLE`
- New wording ID: `reference-consistency-candidates-001:global_en:IDS_POWER_UP_TITLE`
- 조롱 identifies the same Taunt action; 으로 preserves the means relationship expressed by With. 파워업 retains the source power-up concept without adding an activation count, immediate Super Attack, guaranteed damage bonus or physical button. The wording fits the battle/championship option consumers and the manual action context.
- Remaining: Human terminology preference and actual menu fit remain unapproved. Manual 조롱하기 supports the action stem, not this exact complete UI label as a printed official translation.

### global_en:IDS_NC_TRAIN_2_TITLE

- Source: `<0.9>The Way of the\nTerrible\nTaunt`
- Previous: `<0.9>수련의 길:\n지독한\n도발`
- Candidate: `<0.9>수련의 길:\n지독한\n조롱`
- Previous wording ID: `character-training-names-draft-001:global_en:IDS_NC_TRAIN_2_TITLE`
- New wording ID: `reference-consistency-candidates-001:global_en:IDS_NC_TRAIN_2_TITLE`
- The complete candidate retains the training-title construction and Terrible emphasis while identifying Taunt consistently as 조롱. The paired formatted/plain candidates agree. The formatted version retains the exact0.9 scale and both literal newline tokens in the same order and functional slots; no control was relocated across content categories.
- Remaining: 지독한 as title voice and the inherited 수련의 길 adaptation still need human wording judgment. Exact line/width/font presentation is not established by preserving controls; equal syllable count does not prove equal rendered width.

### global_en:TIT_NC_TRAIN_2_TITLE

- Source: `The Way of the Terrible Taunt`
- Previous: `수련의 길: 지독한 도발`
- Candidate: `수련의 길: 지독한 조롱`
- Previous wording ID: `character-training-names-draft-001:global_en:TIT_NC_TRAIN_2_TITLE`
- New wording ID: `reference-consistency-candidates-001:global_en:TIT_NC_TRAIN_2_TITLE`
- The complete candidate retains the training-title construction and Terrible emphasis while identifying Taunt consistently as 조롱. The paired formatted/plain candidates agree. The formatted version retains the exact0.9 scale and both literal newline tokens in the same order and functional slots; no control was relocated across content categories.
- Remaining: 지독한 as title voice and the inherited 수련의 길 adaptation still need human wording judgment. Exact line/width/font presentation is not established by preserving controls; equal syllable count does not prove equal rendered width.

## Evidence and structural checks

- Independently reparsed all1,115 source and simulated records. Four exact rows change only in memory;1,111 source rows remain byte-identical. IDs/order/framing, UTF-16LE, numbers, quotes, trailing spaces, blank segments and protected-token sequences pass.
- Formatted training title retains `<0.9>` and two literal `\n` controls. Its text agrees with the plain title after the identified formatting is removed.
- Candidate simulation SHA-256: `5d06bebf687dde1d3dd45b62124549462fc01ccb55380790550df98a064caaf5`, independently matching the producer context. No INF was saved.
- Championship candidate preserves three stars; it does not borrow Lucy’s five-star condition. Source Close Encounters/Close Encounter distinction remains intact.
- Re-inspected the existing rendered Korean manual spreads printed14–15 and20–21, rechecking PDF/image hashes. They directly show 조롱하기 and the power-up relationship, but do not approve the complete new UI labels.
- FES option bindings and static XBE title records were reread. Their evidence does not prove an executed unlock predicate, glyph/layout fit or gameplay.

## Historical UI63 versus current wording

- Catalog010 currently matches all63 historical selected wordings. Its426 records remain unchanged.
- Existing ISO003 still contains the old Championship and power-up texts. Both training titles remain English in that artifact. **None of the four candidates is in ISO003.**
- If a future catalog explicitly supersedes all four, it still has426 unique IDs; historical UI63 still has63 selected IDs, but only61 exact current wording matches. The two mismatches would be LOCK_GAME_CHAMPIONSHIP and IDS_POWER_UP_TITLE.
- Verified the63 wording bindings by constructing their expected full INF in memory, finding that exact INF in the hashed resource group, and comparing the group to the corresponding existing ISO003 region. This is fresh static byte evidence, not runtime verification or a full ISO rehash.

## Remaining gates

Shared title wording, Taunt terminology scope and title voice still need human judgment. Font supply, exact geometry/layout and runtime evidence remain separate. Do not generalize these four individual choices into a batch replacement rule or an approved glossary.

All 26 guarded project inputs remain byte-identical. Only the new review JSON/Markdown files were created. Current catalog, prior drafts, canonical ledger, source and ISO remain untouched.

[Exact machine-readable findings and guards](reference_consistency_review_001.json)
