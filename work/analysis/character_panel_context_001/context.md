# Character panel context 001

**21 undrafted source rows: 3 shared field labels and 18 style/special values, grouped with nine existing full names. No Korean prose drafted.**

File-only context evidence. All outputs are isolated in this directory. Existing translations, source assets, canonical data, README/STATUS and ISO are unchanged. No emulator, UI, windows, focus, input or running-process operations occurred.

## Source and actual consumer

Original XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`. The source JSON includes complete EN/FR/DE records/raw bytes, exact source and existing prose hashes, all nine biography sources and current drafts/reviews, FES object tags, style blocks and bounded disassembly.

- FES CURSOR dispatch calls 0x150840, which allocates 0x1c4 and calls 0x13b810. Constructor writes vtable 0x2ee45c; slot +0x0c resolves to attribute handler 0x13bc80.
- cursorusage is matched at 0x13bdc9; CURSOR_USAGE_SINGLE_CHAR sets cursor+0x88=1 at 0x13c3c3. Selection refresh 0x13d328 calls 0x13e790, which dispatches usage 1 to panel creator 0x13f390.
- OPTION gamevalue passes OPTION+0x184 as the destination to 0x1632c0. Its string mappings establish LAM=0, NINJA=1, CHOP=2, SPANKY=3, LUCY=4, CHIKI=5, CAPTAIN=6, XUITAN=7, ANG_WU=8. Selection stores OPTION at cursor+0x8c (0x13d116).
- Creator reads selected OPTION+0x184, multiplies by 3, then indexes the 9x3 table at 0x3602c8. It appends label then value for three iterations. The table therefore supplies complete name/style/special units.
- Three shared labels use style index 34; full character name index 35; style and special values index 36. Loader stores the templates at manager+0xf4,+0xf8,+0xfc. Text factory 0x137fd0 uses manager+0x6c+4*index, resolves the key and constructs the text.
- All three styles use ORNATE. English scales are 0.55 (label), 0.8 (full name), 0.6 (detail). The prefix parser consumes the first five UTF-16 units of <0.9> and multiplies the current scale by 0.9. Every 18 style/special value has it in EN/FR/DE, giving English effective scale approximately 0.54.
- Creation initializes each text rectangle to [0,0,640,480], calls shared layout, then positions six objects from cursor position with fixed offsets. The CURSOR texture width=512,height=256 is not by itself a confirmed text capacity. Shared layout is not an automatic word wrapper or shrink-to-fit routine.
- Position code uses six X offsets [7,-200,-32,-32,-32,-32], base X=cursor.x*640+270, base Y=cursor.y*480-70, inter-entry Y=18 and extra inter-pair Y=6. It translates using each text object rectangle midpoint. At stored cursor (0.5,0.61), unrounded anchors are X=[597,390,558,558,558,558], Y=[222.8,240.8,264.8,282.8,306.8,324.8]. These are code-derived placement anchors, not visual bounding boxes.
- Locked/unavailable object flags and a separate manager flag can suppress creation (0x13f3b4..0x13f3e0). Runtime routes, lock states, transitions, animation and rendered Hangul are not observed.

## Shared fields

- `IDS_SC_TITLE_NAME`: EN: Name | FR: Nom | DE: Name
- `IDS_SC_TITLE_STYLE`: EN: Martial Art Style | FR: Style d'art martial | DE: Kampfsportstil
- `IDS_SC_TITLE_SPECIAL`: EN: Special Move | FR: Figure spéciale | DE: Spezialbewegung

## Nine whole character units

### 0: LAM / Master Sho-Yu

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_LAM_STYLE`**
- EN: `<0.9>Agile Panda`
- FR: `<0.9>Panda agile`
- DE: `<0.9>Flinker Panda`

Agile Panda is an animal/metaphorical martial-art label. Agile denotes nimbleness; do not reverse it to lazy/clumsy or assert a real martial-arts school. No specific panda allusion is established.

**Special: `IDS_SC_LAM_SPECIAL`**
- EN: `<0.9>Flaming Orbs of Righteousness`
- FR: `<0.9>Balles de vérité enflammées`
- DE: `<0.9>Feuer der Rechtschaffenheit`

Flaming Orbs of Righteousness combines plural burning spheres with an elevated moral epithet. The manual poster and p.21 show luminous spheres near Sho-Yu, but neither prints this technique name. Imagery is not proof of projectile count, damage, homing or invulnerability.

Review: Keep the pompous moral epithet and plural orbs; adaptation of the humorous grand name needs human review.

### 1: NINJA / Ninja Fu Hiya

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_NINJA_STYLE`**
- EN: `<0.9>Studied Silence`
- FR: `<0.9>Silence étudié`
- DE: `<0.9>Einstudierte Stille`

Studied Silence means deliberately cultivated or practiced silence, not silence of a student or a requirement to study. DE Einstudierte Stille and FR Silence étudié support the deliberate/practiced sense.

**Special: `IDS_SC_NINJA_SPECIAL`**
- EN: `<0.9>Invincible Star of Destruction`
- FR: `<0.9>Étoile de la destruction`
- DE: `<0.9>Stern endgültiger Zerstörung`

Invincible Star of Destruction is a grandiose named move. The poster shows a throwing star, but this is still imagery rather than a traced animation. Invincible modifies the star in the title; it does not prove that the player becomes invulnerable. FR omits invincible and DE changes it to final/ultimate destruction; neither authorizes omitting the EN modifier.

Review: A weapon/star sense is visually supported; exact runtime effect and any additional joke are unverified.

### 2: CHOP / Chop & Styx

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_CHOP_STYLE`**
- EN: `<0.9>Iron Destiny`
- FR: `<0.9>Destin de fer`
- DE: `<0.9>Eisernes Schicksal`

Iron Destiny is a figurative martial-art style name. Do not substitute a real school, metal weapon name or manual poster title.

**Special: `IDS_SC_CHOP_SPECIAL`**
- EN: `<0.9>Winged Howl of Youth`
- FR: `<0.9>Cri de jeunesse ailé`
- DE: `<0.9>Beflügeltes Heulen der Jugend`

Winged Howl of Youth preserves a flying/winged qualifier, a howl, and youth. The whole actor is Chop & Styx; the bio establishes father and son. This supports considering the child referent but does not prove which participant howls, transforms or flies. FR and DE retain the winged/youth/howl components.

Review: Youth can denote youthfulness or the young person in this paired actor. Do not decide a precise child attack mechanism from the label or poster alone.

### 3: SPANKY / Candi Roll

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_SPANKY_STYLE`**
- EN: `<0.9>Kitten's Cradle of Fortitude`
- FR: `<0.9>Courage du tigre`
- DE: `<0.9>Tapferkeitswiege des Kätzchens`

Kitten's Cradle of Fortitude is intentionally elaborate and mixes a diminutive cat, cradle and courage/fortitude. Cat's cradle (including a string/yo-yo association) is an allusion candidate, not a confirmed referent. The manual shows yo-yos and skates but supplies no equivalent technique name. DE retains kitten/cradle/fortitude; FR Courage du tigre substantially replaces it, so French must not control the EN wording.

**Special: `IDS_SC_SPANKY_SPECIAL`**
- EN: `<0.9>The Pink Tornado`
- FR: `<0.9>Tornade rose`
- DE: `<0.9>Der pinke Tornado`

The Pink Tornado is a colorful metaphorical move name. Candi poster imagery includes circular trails, but this is not proof of a tornado entity, tornado damage, timing, or a spinning animation on this binary.

Review: Preserving kitten/cradle imagery versus adapting a suspected cat's-cradle joke is a human semantic decision; no Korean draft is proposed here.

### 4: LUCY / Lucy Cannon

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_LUCY_STYLE`**
- EN: `<0.9>Busta Chop`
- FR: `<0.9>Busta Chop`
- DE: `<0.9>Busta Chop`

Busta Chop is unchanged in FR/DE. Bust a chop and a hip-hop/name construction are candidates, not established etymologies. A specific Busta Rhymes reference is unconfirmed. Chop here must not silently become the other actor Chop & Styx.

**Special: `IDS_SC_LUCY_SPECIAL`**
- EN: `<0.9>The Mowdown Sound`
- FR: `<0.9>Glas du massacre`
- DE: `<0.9>Der Klang des Niedermähens`

The Mowdown Sound joins mowing/cutting down enemies with sound and rhyme. A Motown Sound allusion is plausible from wording, but not verified. FR Glas du massacre and DE Der Klang des Niedermähens preserve violent/sound readings with different adaptations. Poster gun imagery supports a gun-associated persona, not exact shot count or a verified sound-based attack.

Review: Both stylistic wordplay and possible music references can change Korean adaptation. Keep the hypotheses separate from confirmed label meaning.

### 5: CHIKI / Monkey

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_MONKEY_STYLE`**
- EN: `<0.9>Mad Monkey Kung Fu`
- FR: `<0.9>Kung Fu du Monkey fou`
- DE: `<0.9>Verrücktes Monkey-Kung Fu`

Mad Monkey Kung Fu names a deliberately wild/mad Monkey style. The source actor is Monkey, with existing manual-based Korean name draft 손오공. That naming draft does not license importing real mythological martial arts or backstory.

**Special: `IDS_SC_MONKEY_SPECIAL`**
- EN: `<0.9>Thunderbolt of Immortality`
- FR: `<0.9>Éclair d'immortalité`
- DE: `<0.9>Donner der Unsterblichkeit`

Thunderbolt of Immortality combines lightning/thunderbolt with immortality. The bio makes Monkey immortal as punishment. This is character context, not a claim that the move grants immortality. Poster lightning is static documentary imagery, not runtime verification.

Review: Keep immortality attached to the named move without inventing a gameplay buff or mythology.

### 6: CAPTAIN / Captain Won Ton

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_CAPTAIN_STYLE`**
- EN: `<0.9>Los Carnes Muertos`
- FR: `<0.9>Caramba`
- DE: `<0.9>Los Carnes Muertos`

Los Carnes Muertos is the exact EN and DE string. It resembles Spanish dead meat/flesh but is grammatically nonstandard (carne is feminine and the article/adjective are masculine). FR substitutes Caramba. Preserve the source anomaly; do not silently correct Spanish or assert an established real wrestling style. Food, wrestling and dead-meat threat wordplay are candidates.

**Special: `IDS_SC_CAPTAIIN_SPECIAL`**
- EN: `<0.9>Shadow of the Shaking Rump`
- FR: `<0.9>Ombre de la croupe tremblante`
- DE: `<0.9>Zitternder Hinterteilschatten`

Shadow of the Shaking Rump uses rump/buttocks, shaking and shadow in a pompous title. FR croupe and DE Hinterteil support the body-part sense. The poster shows a leaping wrestler, but not a proven landing, butt attack, shadow entity or camera effect.

Review: Decide treatment of deliberately/non-deliberately broken Spanish and dead-meat joke through human review. The exact key typo CAPTAIIN is structural and must remain.

### 7: XUITAN / Xui Tan Sour

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_XUI_STYLE`**
- EN: `<0.9>Vengeful Charity`
- FR: `<0.9>Charité vengeresse`
- DE: `<0.9>Rachsüchtige Barmherzigkeit`

Vengeful Charity deliberately juxtaposes revenge with charity/mercy. FR Charité vengeresse and DE Rachsüchtige Barmherzigkeit preserve this contrast. Do not turn Charity into a named woman or replace the contradiction with pure revenge.

**Special: `IDS_SC_XUI_SPECIAL`**
- EN: `<0.9>Blades of Fanatical Vengeance`
- FR: `<0.9>Lames de vengeance fanatique`
- DE: `<0.9>Klingen der fanatischen Rache`

Blades of Fanatical Vengeance fits the blade-edged hand fans pictured in the manual and the bio revenge motive. Fanatical may carry fan wordplay, but its exact intent is unconfirmed. Existing bio Her fans remains a separate admirers/weapon ambiguity. The poster is not a technique-name list or proof of throw count.

Review: Preserve fanaticism/revenge and consider the fan pun without importing an unapproved invented Korean double meaning.

### 8: ANG_WU / Shao Ting

Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.

**Style: `IDS_SC_SHAO_STYLE`**
- EN: `<0.9>Mouth Frothing, Arms Flailing`
- FR: `<0.9>Bouche frivole, bras agités`
- DE: `<0.9>Arme rudernd und wutschäumend`

Mouth Frothing, Arms Flailing is a comic physical description rather than a conventional formal martial-art school. The director is Shao Ting, not a separate Ang Wu. DE anger-foaming supports a furious reading; FR Bouche frivole changes the mouth image and is not controlling. No medical diagnosis is implied.

**Special: `IDS_SC_SHAO_SPECIAL`**
- EN: `<0.9>Ego Blast`
- FR: `<0.9>Explosion d'ego`
- DE: `<0.9>Ego-Sprengung`

Ego Blast refers to self-importance/ego in a bombastic move name. Do not equate it to a soul, psychic mechanism or a proven radial attack. The bio eccentric-director persona is context, not a gameplay trace.

Review: The character comedy should remain without turning a label into a mechanics instruction.

## Actual FES paths

- `extracted/jam/front_end_en/payoffcharacter.fes` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.
- `extracted/jam/front_end_en/specialcastmenu.fes` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.
- `extracted/jam/front_end_en/storycharacter.fes` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.
- `extracted/jam/front_end_en/trainingcharacter.fes` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.
- `extracted/jam/front_end_en/varietycharacter.fes` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.

These five English screens and their FR/DE counterparts are statically joined. Multi-character CURSOR_USAGE paths are different and are not silently included.

## Manual evidence and its limits

[Korean manual reproduction](https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR), part X09-42043; PDF SHA-256 `828a0cacca6eccb1fb07a803481f11ebd86516d102b70ddac52165821825307a`.

Printed pp.20-21 attest the generic heading **필살기** and the statement “각 캐릭터는 저마다 특유한 필살기가 있습니다.” This is relevant generic terminology, not proof that the exact UI heading Special Move was officially rendered that way, and not any named-technique translation.

No individual style/special label is printed in the inspected character posters (pp.4-11), main-menu spread (pp.12-13), or taunt/special explanation (pp.20-21). No exact EN technique label found in the incomplete PDF text layer. This does not prove absence from every Korean edition/source.

All eight cast pages are film-poster material. Their slogans and large poster titles must not be promoted to translations of IDS_SC_* style/special labels. Shao Ting is named in the script/director material, not given a technique glossary.

Third-party archival reproduction of Korean Microsoft manual; byte-exact correspondence to target executable/revision is unproven.

The poster imagery can corroborate props or a character motif. It does not prove the move’s exact animation, mechanical effect, or how a wordplay title must be translated. No new web search was used.

## Constraints and remaining decisions

- Preserve every `<0.9>` prefix exactly. The key `IDS_SC_CAPTAIIN_SPECIAL` must retain the original double I.
- Do not treat measured source width or the 512×256 cursor texture as a Korean capacity limit. Initial text rectangles and positioning are proven; visible safe width/overlap still needs later layout/runtime verification.
- The large technique names are comic labels, not promises of gameplay mechanics. Literal text, imagery and actual animation evidence remain distinct.
- Busta Chop / The Mowdown Sound, Kitten’s Cradle, malformed Spanish Los Carnes Muertos, Winged Howl’s youth referent, and possible fan wordplay are flagged for human adaptation judgment.
- Source mappings are resolved. Korean wording selection, human review, layout approval, glyph coverage, runtime appearance and distribution eligibility remain open.

## Reproduction

Run `python -B work/analysis/character_panel_context_001/build_context.py --verify` from the project root. It re-reads source files and original container slices, regenerates the JSON/Markdown in memory, checks exact existing artifact equality and rejects mutations to denominator, source identity/bytes, prefix controls and actor grouping. Verify mode writes no files.

Created artifacts: `context.json`, `context.md`, `verification.json`, and this `build_context.py`. No translation asset or build input is produced.
