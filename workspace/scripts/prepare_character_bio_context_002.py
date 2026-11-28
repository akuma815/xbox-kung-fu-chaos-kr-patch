"""Seven remaining biographies: protected source and translator context, never prose.

Create-only outputs. --check performs read-only reproduction and mutation tests.
No UI, emulator, input, process control, asset modification, or translation writes.
"""
import copy
import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import prepare_character_bio_context as prior

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = 'work/analysis/character_bio_context_002.json'
DOC = 'docs/character_bio_context_002.md'
CODES = ('lam', 'nin', 'cho', 'luc', 'chi', 'cap', 'xui')
EXPECTED = {
    'lam': (47, 44, 31, 13, 13), 'nin': (47, 44, 31, 13, 13),
    'cho': (44, 41, 28, 13, 13), 'luc': (47, 44, 31, 13, 13),
    'chi': (56, 53, 38, 15, 15), 'cap': (47, 44, 31, 13, 13),
    'xui': (49, 46, 32, 14, 13),
}
NAME_KEYS = dict(lam='LAM', nin='NINJA', cho='CHOP', luc='LUCY',
                 chi='CHIKI', cap='CAPTAIN', xui='XUITAN')
PINNED = {
    'workspace/text/source/frontend_en_longtext_001.json': prior.BASELINE_SHA,
    'workspace/scripts/prepare_character_bio_context.py': '5afc457db52a7eeb59b4588e842107825c172157e8c6751b0162d9389c452f3e',
    'work/analysis/character_bio_consumer_001.json': 'e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c',
    'workspace/text/translation/character_names_draft_002.json': '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764',
    'workspace/text/translation/character_manual_candidates_001.json': '763c518de1d43df2d97b9745a70e5d563511dc150b0be750c3ea50891410c106',
    'work/analysis/character_manual_candidates_001_review.json': 'd7c463cd59d8515e17248edcdbdabc88f0aad003e1f85071fafbcfe6af58a8e5',
}
READ_ONLY_OLD = (
    'work/analysis/character_bio_context_001.json',
    'workspace/text/translation/bio_shao_draft_001.json',
    'workspace/text/translation/bio_candi_draft_001.json',
)
LABEL_KEYS = {
    'Age:': 'age', 'Born:': 'born', 'Sign:': 'sign', 'Hobbies:': 'hobbies',
    'Most Valuable Worldly Possession:': 'possession',
    'Life History:': 'life_history', 'Film History:': 'film_history',
}

# Analysis in English only. These are source facts and review cautions, not target prose.
NOTES = {
 'lam': {
  'relationships': [
   'The biography describes actor Master Sho-Yu. Sho-Yu and Master in the film-history paragraph refer to this actor.',
   'Limping Spider and Something Exciting 2 are supporting roles. The other three titles are stated as starring roles. No named fictional role is supplied.',
  ],
  'chronology': [
   'Something Exciting 2: Revenge of Something Exciting is a sequel compared with an original; twice as many severed limbs, decapitations AND sprained ankles are claimed.',
   'Staring Contest Battle failed commercially, yet still attracts some interest at experimental film festivals. The list does not establish production dates or strict order for all five films.',
   'In Staring Contest Battle he stares into the camera for 74 minutes before blinking. Viewers able to out-stare him received BOTH free buttered popcorn and eye drops.',
  ],
  'jokes_and_cautions': [
   'Meditation/spirituality/meaning of life and Nothingness as most valuable possession establish an ascetic joke. Nothingness is the written answer, not a missing value.',
   'Sprained ankles are deliberately placed beside severed limbs and decapitations: preserve the anticlimax rather than making all injuries equally severe.',
   'The audience contest, exact 74 minutes, popcorn AND eye drops form one connected punchline. The blinking event is not an intermission or an off-camera action.',
   'The name Sho-Yu can evoke soy sauce; the supplied Korean manual name remains the actor-name reference. Film titles have no verified one-to-one real-film mapping in this package.',
  ],
  'roles_and_titles': [
   {'text': 'Limping Spider', 'kind': 'film', 'role': 'supporting, unnamed'},
   {'text': 'Something Exciting 2: Revenge of Something Exciting', 'kind': 'film', 'role': 'supporting, unnamed'},
   {'text': 'Where Am I, Are You?', 'kind': 'film', 'role': 'starring, unnamed'},
   {'text': 'Thoughtful Fists', 'kind': 'film', 'role': 'starring, unnamed'},
   {'text': 'Staring Contest Battle', 'kind': 'film', 'role': 'starring; camera-staring performance'},
  ],
  'pending_decisions': ['Korean title wording and any allusive adaptation require human review; no specific real-film allusion has been established.'],
 },
 'nin': {
  'relationships': [
   'Ninja Fu Hiya and Ninja refer to the actor/hero across the fictional film summaries. The biography is not a first-person account.',
   'The renegade nun in The Nun and the Ninja tries to steal the Great Sceptre of Saltama for charity; Ninja opposes her. Do not reverse thief and opponent or replace the stated charitable purpose.',
   'Ninja-in-Law concerns marriage into a family of ninjas. The spouse, spouse gender and exact in-law relation are not identified.',
  ],
  'chronology': [
   'Ninja Cry Too is explicitly his debut and the start of his claimed redefinition of ninjas in Western civilization.',
   'The remaining titles are listed without dates or a strict production chronology.',
  ],
  'jokes_and_cautions': [
   'All things ninja and practising moves in a mirror characterize an enthusiast. The possessions are a kung-fu movie collection AND a signed Bruce Lee poster.',
   'Pettiness describes the nun despite her charitable goal. Preserve this satirical mismatch; do not silently make her selfish or turn Ninja into her helper.',
   'Tax evaders, jaywalkers AND mattress tag rippers are all targets. Mattress tag ripping is the precise low-stakes offence, not mattress destruction or theft.',
   'The mattress-tag joke evokes prohibitory labels; its real-world legal scope is not asserted by the game. Do not add legal explanation to the biography.',
   'Ninja-in-Law joins ninja action to domestic work/family balance and a heartwarming holiday-film formula.',
   'The exact source spelling is Saltama, not Saitama. No correction is authorized. Ninja Cry Too retains its source grammar.',
  ],
  'roles_and_titles': [
   {'text': 'Ninja Cry Too', 'kind': 'film', 'role': 'debut'},
   {'text': 'The Nun and the Ninja', 'kind': 'film', 'role': 'Ninja opposes a charitable theft'},
   {'text': 'Great Sceptre of Saltama', 'kind': 'in-film object', 'role': 'target of the nun\'s theft'},
   {'text': 'Did Someone Order a Ninja', 'kind': 'film', 'role': 'opposes the three listed classes of offenders'},
   {'text': 'Ninja-in-Law', 'kind': 'film', 'role': 'marries into a ninja family'},
   {'text': 'Bruce Lee', 'kind': 'real person', 'role': 'poster subject/signature association; not a newly named film character'},
  ],
  'pending_decisions': ['Title/wordplay adaptation remains review work. No particular real film is verified as the source of a parody.'],
 },
 'cho': {
  'relationships': [
   'Chop & Styx is a paired name, not one actor with a compound surname. The paired profile gives ages 50 and 2, the same Rabbit birth-year animal and Capricorn sign, and reciprocal possessions His son, his dad.',
   'Read the pair in the supplied order: Chop is the father, Styx his son. The acting-career paragraph explicitly discusses Chop, not a jointly documented acting career for the baby.',
   'In Angry Respect, Chop plays a film critic. The grammatical object of dismembering is the work of directors he dislikes, not explicitly the directors\' bodies.',
  ],
  'chronology': [
   'Four Japanese film titles precede a discussion of commercial work undertaken to pay the bills. No dates or exact ordering among those films/commercials are supplied.',
   'The source gives 50 and 2 years: their 48-year age gap is compatible with the same zodiac animal. Do not replace either age to reconcile an imagined inconsistency.',
  ],
  'jokes_and_cautions': [
   'Bloodless Limb Removal is the named ancient art in their hobbies. It is not proof that the biography describes a real medical technique.',
   'Dismembering directors\' work blends criticism with the samurai/bodily imagery. FR and DE keep the work as object. Do not invent actual murders of directors.',
   'His son, his dad is reciprocal affection in the most-valuable-possession field, not two possessions of Chop alone.',
   'Sugar High Energy Drink (Drink it!) and Yokai Bowl of Noodles (Slurp it!) are commercial products with distinct imperatives. The actor did commercials to pay bills; the source does not say bankruptcy.',
   'Chop & Styx evokes chopsticks; no River Styx mythology is established. A specific Lone Wolf and Cub or other cinema allusion is not proved by this bounded text alone.',
  ],
  'roles_and_titles': [
   {'text': 'Your Funerals', 'kind': 'film', 'role': 'Chop stars'},
   {'text': 'Dying by Death', 'kind': 'film', 'role': 'Chop stars'},
   {'text': 'Bleeding Wound Makes Happy', 'kind': 'film', 'role': 'Chop stars'},
   {'text': 'Angry Respect', 'kind': 'film', 'role': 'Chop plays an unnamed film critic; critical acclaim'},
   {'text': 'Sugar High Energy Drink', 'kind': 'advertised product', 'role': 'Drink it!'},
   {'text': 'Yokai Bowl of Noodles', 'kind': 'advertised product', 'role': 'Slurp it!'},
  ],
  'pending_decisions': ['Preserve the criticism/dismemberment double sense without adding a literal victim. Title and slogan wording are unapproved.'],
 },
 'luc': {
  'relationships': [
   'Lucy Cannon and Cannon are the actor. Babydoll is her shotgun, not a child, companion or film role.',
   'The inmates, staged production and escape occur inside Bustin\' Outta Everything; they are not asserted as the actor\'s real incarceration.',
   'Lieutenant Anita Stack is the role Lucy plays in Stacked and Stacked 2: Double-Stacked. Never substitute Lucy Cannon for the role name.',
   'EN calls Anita an officer concerned with law and justice. FR explicitly says un policier, supporting a police role. DE says Offizierin. Exact national rank equivalence is not established: police lieutenant is supported, a particular Korean rank remains a wording decision.',
  ],
  'chronology': [
   'Three earlier action classics are listed. Bustin\' Outta Everything is the women\'s-prison movie, and the production Everybody Escape during the Second Act is nested inside it.',
   'Cannon organizes inmates to put on that production and escapes in the process. Do not change the staged-work title into the prison-film title.',
   'She finally hits it big with the recent Stacked and Stacked 2: Double-Stacked. Both are connected to the Anita Stack role; no release years are supplied.',
  ],
  'jokes_and_cautions': [
   'Kicking butt / taking names / sorting names for later butt-kicking turns a tough-person idiom into a record-keeping system.',
   'Stacked / Double-Stacked / Anita Stack are one linked title/sequel/role wordplay set. Stacked has a body/sexual double sense, corroborated by FR Bien roulée / une sacrée paire / Anita Lapair. This does not require adding an explicit anatomical description absent from EN.',
   'Anita can sound like I need a in some accents, but this phonetic layer is only a candidate, not a source-confirmed authorial explanation.',
   'This Town Ain\'t Big Enough for the Both of These changes the expected Western phrase; these must not silently become us. A body-related reading is plausible but should not be added as a source fact.',
   'Bustin\' Outta Everything carries escape and possible body/clothing associations. The literal narrative is a prison escape.',
   'The officer must rewrite the law to make justice legible to the illiterate. Keep rewrite/law/legible/illiterate as a connected literacy-and-justice absurdity, not a sincere policy summary.',
  ],
  'roles_and_titles': [
   {'text': "This Town Ain't Big Enough for the Both of These", 'kind': 'film', 'role': 'Lucy appears'},
   {'text': "Nice I Ain't", 'kind': 'film', 'role': 'Lucy appears'},
   {'text': "Bustin' Outta Everything", 'kind': 'film', 'role': 'organizes fellow inmates and escapes'},
   {'text': 'Everybody Escape during the Second Act', 'kind': 'stage production inside a film', 'role': 'inmates put it on as the escape occurs'},
   {'text': 'Stacked', 'kind': 'film', 'role': 'Lieutenant Anita Stack'},
   {'text': 'Stacked 2: Double-Stacked', 'kind': 'film sequel', 'role': 'Lieutenant Anita Stack'},
   {'text': 'Lieutenant Anita Stack', 'kind': 'fictional police role', 'role': 'played by Lucy; exact Korean rank unsettled'},
   {'text': 'Babydoll', 'kind': 'named object', 'role': 'Lucy\'s shotgun'},
  ],
  'pending_decisions': [
   'Choose the linked Stacked/Double-Stacked/Anita Stack wording as one set; source context supplies no approved Korean adaptation.',
   'Confirm the desired Korean rank rendering separately from the established police-job interpretation.',
   'Exact real-film referents are unverified. Do not replace the fictional titles with guessed real Korean film titles.',
  ],
 },
 'chi': {
  'relationships': [
   'The actor/character is Monkey, whose supplied Korean manual name is 손오공. That name does not authorize importing Journey to the West events, deities, weapon names or dialogue.',
   'The life-history deity is the Mountain God, not a named Buddha or Jade Emperor. The god rewards the attendees, then punishes Monkey.',
   'Ting in the film history is Shao Ting, the filmmaker already profiled in context001 and identified in manual director credits. Monkey becomes a recurrent part of Ting\'s cinematic symbology.',
  ],
  'chronology': [
   'An infinity ago, the Mountain God invites every creature to a feast. Only 11 animals AND Monkey attend: twelve total. A year is named for each attendee.',
   'Monkey gets drunk and urinates on the god\'s favourite tablecloth. The angry god makes him immortal to give him plenty of time to think about his conduct. Immortality is the punishment, not an earlier condition or a benevolent reward for attending.',
   'Much later in the narrative, Monkey appears on the set of Ting\'s early experimental short. At that point Ting had used no live actors; early cuts consisted entirely of muddy puddles drying to dust in sunlight.',
   'Ting regards Monkey\'s arrival as an omen and writes him into the script. Since then Monkey has become integral to Ting\'s cinematic symbology. No exact calendar dates are supplied.',
  ],
  'jokes_and_cautions': [
   'The supplied age is 1,000+ years; do not turn it into exactly 1,000. Born is Year of Himself and Sign is Monkey, deliberately unlike the Western signs in the other profiles.',
   'Trickery, magic and picking bugs off nether regions pair lofty abilities with a crude grooming anticlimax. Nether regions means intimate/lower body areas, not an underworld location.',
   'The god\'s parental time-to-think rebuke is literalized as immortality. Preserve favourite tablecloth and the drunken urination as the cause.',
   'Un Singe Andalusia resembles the title Un Chien Andalou, with singe meaning monkey. This is a strong allusion candidate from wording/experimental-film context, not a primary-source confirmation or an approved Korean title.',
   'No live actors whatsoever is distinct from dead actors; the parenthetical explains that the only filmed subject was drying puddles.',
  ],
  'roles_and_titles': [
   {'text': 'Mountain God', 'kind': 'life-history deity', 'role': 'hosts feast, names years, punishes Monkey'},
   {'text': 'Magical staff', 'kind': 'possession', 'role': 'unnamed staff; no canonical weapon name supplied'},
   {'text': 'Un Singe Andalusia', 'kind': 'experimental short film', 'role': 'Ting adds Monkey to script after his arrival'},
   {'text': 'Ting', 'kind': 'filmmaker', 'role': 'Shao Ting, not a second actor or the biography narrator'},
  ],
  'pending_decisions': ['Allusive title adaptation needs review. Preserve this game\'s parody origin story rather than correcting it to a traditional myth.'],
 },
 'cap': {
  'relationships': [
   'Captain Won Ton, Ton and himself refer to the actor/persona. In his one feature-film role he explicitly stars as himself.',
   'Langosta-Hombre is the in-film rival, not the actor\'s surname. The endless pinching is a threatened consequence within that film.',
   'Cadaver is a credited television role in Mortifo, not evidence that Captain Won Ton has died. He also appears as a special guest on the Bambino show and as an advertising spokesman.',
  ],
  'chronology': [
   'Only ONE feature-film role to date is claimed; this is not only one performance in all media. The film was shot in the snowy mountains of Spain.',
   'Television guest/acting appearances and commercials are additional work. No exact chronology among them is given.',
  ],
  'jokes_and_cautions': [
   'Eating, babysitting, watching TV and wrestling are four hobbies. Cape is the most valuable possession, not a geographic cape.',
   'Do not turn the filming location Spain into the actor\'s birthplace, nationality or the confirmed fictional setting.',
   'Langosta-Hombre suggests a Spanish lobster-man construction; langosta can also mean locust, but the threatened pinching supports lobster. The passage does not provide a visual design or biological description.',
   'Mortifo is called a popular true-crime show. The source spelling must not be silently replaced with a real show title.',
   'Mosta-Costa Ultra Detergent uses the superhero/justice line Bringing dirt to justice! Commercial success contrasts with his tiny feature-film career.',
   'Won Ton and Mosta-Costa have possible food/cost wordplay. A specific real wrestler, film or advertisement is not verified as the model.',
  ],
  'roles_and_titles': [
   {'text': 'Captain Won Ton Versus Langosta-Hombre', 'kind': 'feature film', 'role': 'Captain plays himself'},
   {'text': 'Langosta-Hombre', 'kind': 'fictional rival', 'role': 'must be defeated to avoid eternal pinching'},
   {'text': 'The Euphoria Emporium Bambino Hour', 'kind': 'television show', 'role': 'special guest'},
   {'text': 'Mortifo', 'kind': 'true-crime television show', 'role': 'cadaver'},
   {'text': 'Mosta-Costa Ultra Detergent', 'kind': 'advertised product', 'role': 'spokesman; Bringing dirt to justice!'},
  ],
  'pending_decisions': ['Fictional titles/product names and Langosta-Hombre wording need human review; no real-title substitution is licensed.'],
 },
 'xui': {
  'relationships': [
   'Xui Tan Sour is the full actor name; Xui Tan and Xui refer to that actor. The supplied manual joins Xui Tan as 쉬탄. The shorter 쉬 is only an inferred short-UI candidate in names002.',
   'Her father is patriarch of the touring Circus of Sharp and Steel. Xui develops as an acrobat, fighting expert and contortionist; she attracts large audiences.',
   'I-Fu Yu is a teenage BOY played by Xui Tan in Food Big Fight. Do not replace this role name with the actor name or infer that the role is the actor\'s autobiographical identity.',
  ],
  'chronology': [
   'Her father raises her in the touring circus; she becomes highly respected and draws massive crowds.',
   'A miniature elephant of rival company Fun Tent Wonderful tramples her entire family AND pets to death, ending her circus life. The source does not say every circus employee dies.',
   'She enters film acting purely to finance revenge on those who killed her family. Do not turn this into a primary wish for fame, or reduce the intended targets solely to the elephant without evidence.',
   'In the critically acclaimed gender-bender Food Big Fight, the role I-Fu Yu single-handedly saves the family restaurant while coping with his/her own puberty. This restaurant belongs to the film story, not necessarily the actor\'s murdered family.',
  ],
  'jokes_and_cautions': [
   'The hobby Plotting revenge connects to the backstory and must not be weakened into generic ambition.',
   'Her fans can mean admirers or hand-held fans/weapons in English. FR Ses Fans and DE Ihre Fans select admirers, but cannot prove that EN excludes an intended weapon double meaning. The text alone does not resolve the full intent.',
   'The absurdly miniature elephant causes a deadly family tragedy; preserve the contrast without changing the stated deaths or inserting a rescue.',
   'Gender-bender and his/her deliberately connect a female actor, a teenage-boy role and puberty. DE preserves seiner/ihrer. They do not establish a transgender identity, a disguise plot, or the exact mechanism of the film\'s gender joke.',
   'I-Fu Yu may have phonetic wordplay, but no specific English expansion is established. Do not invent one or identify it with a real person.',
  ],
  'roles_and_titles': [
   {'text': 'Circus of Sharp and Steel', 'kind': 'touring circus', 'role': 'led by Xui\'s father'},
   {'text': 'Fun Tent Wonderful', 'kind': 'rival circus company', 'role': 'its miniature elephant kills Xui\'s family and pets'},
   {'text': 'Food Big Fight', 'kind': 'film', 'role': 'critically acclaimed gender-bender'},
   {'text': 'I-Fu Yu', 'kind': 'fictional role', 'role': 'teenage boy; saves family restaurant while coping with puberty'},
  ],
  'pending_decisions': [
   'Her fans remains an affected-field semantic uncertainty. Prefer further source/visual/manual evidence before choosing a single sense or an invented Korean double meaning.',
   'Role-name and title adaptation, and handling the his/her joke without invented identity facts, require human review.',
  ],
 },
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def make_unit(code, key, kind, rows, partner=None):
    raw = b''.join(bytes.fromhex(r['raw_hex']) for r in rows)
    parts = []
    for i, row in enumerate(rows):
        text = row['source_text']
        if i == 0:
            check(re.match(r'^\{t[012]\}', text) is not None, 'Missing style prefix')
            text = text[4:]
        check(not text.startswith('{'), 'Unexpected nested control in run')
        parts.append(text)
    return {
        'context_unit_id': f'{code}_bio_context_002/{key}', 'kind': kind,
        'related_context_unit_id': f'{code}_bio_context_002/{partner}' if partner else None,
        'original_row_orders': [r['order'] for r in rows],
        'original_row_ids': [r['id'] for r in rows],
        'source_offset': rows[0]['offset'], 'source_size': len(raw),
        'raw_hex': raw.hex(), 'raw_sha256': prior.sha(raw),
        'source_with_controls_and_exact_crlf': raw.decode('utf-16le'),
        'exact_body_row_texts': parts,
        'reading_text': ' '.join(part.strip() for part in parts),
        'reading_text_policy': 'Derived reading-only join with boundary whitespace trimmed and single spaces inserted; never source or insertion text. Exact row texts/raw bytes above are authoritative.',
        'boundary_status': 'Semantic source grouping only; not a runtime row or reinsertion unit.',
        'selected_for_build': False, 'distribution_eligible': False,
    }


def group_asset(code, asset, consumer):
    runs = []
    current = []
    for row in asset['rows'][3:]:
        text = row['source_text']
        if not text:
            if current:
                runs.append(current)
                current = []
        elif re.match(r'^\{t[012]\}', text):
            if current:
                runs.append(current)
            current = [row]
        else:
            check(bool(current), 'Unattached continuation row')
            current.append(row)
    if current:
        runs.append(current)
    check(runs[0][0]['source_text'].startswith('{t0}'), 'Missing heading')
    units = [make_unit(code, 'display_name', 'heading', runs[0])]
    fields = []
    for n in range(1, len(runs), 2):
        label, value = runs[n:n+2]
        check(len(label) == 1 and label[0]['source_text'].startswith('{t1}'), 'Label shape')
        check(value[0]['source_text'].startswith('{t2}'), 'Value shape')
        label_text = label[0]['source_text'][4:]
        key = LABEL_KEYS[label_text]
        u_label = make_unit(code, key + '_label', 'label', label, key + '_value')
        u_value = make_unit(code, key + '_value', 'paragraph' if key.endswith('history') else 'value', value, key + '_label')
        units.extend([u_label, u_value])
        fields.append({'field': key, 'label_unit_id': u_label['context_unit_id'],
                       'value_unit_id': u_value['context_unit_id'], 'source_label': label_text,
                       'source_reading_value': u_value['reading_text']})
    covered = [order for unit in units for order in unit['original_row_orders']]
    check(len(covered) == len(set(covered)), 'Duplicate source-row assignment')
    nonempty = [r['order'] for r in asset['rows'][3:] if r['source_text']]
    check(covered == nonempty, 'Logical grouping has missing or reordered nonempty rows')
    structural = [{'original_row_id': r['id'], 'original_row_order': r['order'],
                   'kind': 'style_definition' if r['order'] < 3 else 'blank_spacer',
                   'raw_hex': r['raw_hex']} for r in asset['rows'] if r['order'] not in covered]
    count = (len(asset['rows']), len(asset['rows']) - 3, len(covered),
             sum(not r['source_text'] for r in asset['rows']), len(units))
    check(count == EXPECTED[code], 'Unexpected denominator: ' + code)
    check(count[:4] == tuple(consumer[k] for k in ('physical_rows', 'runtime_display_slots', 'nonempty_display_slots', 'blank_spacer_slots')), 'Consumer count mismatch')
    for row in consumer['rows']:
        r = asset['rows'][row['source_row_1based'] - 1]
        check(row['source_row_id'] == r['id'] and row['source_raw_hex'] == r['raw_hex'], 'Consumer/source-row identity mismatch')
        check(row['text'] == re.sub(r'^\{t[012]\}', '', r['source_text']), 'Consumer/source payload mismatch')
    return units, fields, structural, {
        'physical_rows': count[0], 'style_definition_rows': 3, 'display_slots': count[1],
        'nonempty_display_slots': count[2], 'blank_display_slots': count[3],
        'style_run_context_units': count[4], 'complete_label_value_pairs': len(fields),
        'headings': 1,
    }


def comparison(verified, lang, code, first, last, question, finding):
    name = f'specialcasttext{code}.inf'
    raw, ref = prior.verify_member(verified, lang, name)
    rows = raw[2:].decode('utf-16le').splitlines(keepends=True)
    excerpt = ''.join(rows[first:last+1])
    start = 2 + len(''.join(rows[:first]).encode('utf-16le'))
    data = excerpt.encode('utf-16le')
    check(raw[start:start+len(data)] == data, 'Comparison raw slice mismatch')
    return {'language': lang, 'source_file': ref, 'row_orders_0based': [first, last],
            'source_offset': start, 'source_size': len(data), 'raw_hex': data.hex(),
            'source_text_exact': excerpt, 'question': question, 'finding': finding,
            'authority': 'Secondary meaning evidence only. EN remains source authority; no foreign wording is selected.'}


def build():
    for path, expected in PINNED.items():
        check(prior.sha((ROOT/path).read_bytes()) == expected, 'Pinned input changed: ' + path)
    baseline, verified = prior.load_inputs()
    consumer = prior.readj('work/analysis/character_bio_consumer_001.json')
    names = prior.readj('workspace/text/translation/character_names_draft_002.json')
    manual = prior.readj('workspace/text/translation/character_manual_candidates_001.json')
    profiles = []
    for code in CODES:
        name = f'specialcasttext{code}.inf'
        snap = prior.copied_asset(baseline, verified, name)
        asset = snap['protected_asset_snapshot']
        stats = next(a for a in consumer['source_biographies'] if a['name'] == name)
        check(stats['sha256'] == asset['sha256'], 'Consumer asset hash mismatch')
        units, fields, structural, counts = group_asset(code, asset, stats)
        key = 'global_en:PLAYER_' + NAME_KEYS[code]
        term = next(e for e in names['entries'] if e['id'] == key)
        term_source = next(e for e in manual['entries'] if e['id'] == key)
        check(term['draft_text'] == term_source['candidate_text'], 'Manual name differs from names002')
        fes = next(f for f in consumer['fes_references'] if f['textfile'] == name)
        fes_raw, fes_ref = prior.verify_member(verified, 'en', fes['member'])
        check(fes_ref['sha256'] == fes['sha256'], 'FES hash mismatch')
        a = fes['textfile_attribute_offset']
        payload = bytes.fromhex(fes['attribute_raw_hex'])
        check(fes_raw[a:a+len(payload)] == payload, 'FES attribute mismatch')
        notes = copy.deepcopy(NOTES[code])
        # Give every semantic observation the complete appropriate source unit, not free-floating assertions.
        notes['source_context_unit_ids'] = [u['context_unit_id'] for u in units]
        profiles.append({
            'profile_id': code + '_bio_context_002', 'code': code, 'source_asset': name,
            'source_snapshot': snap, 'denominator': counts,
            'logical_units': units, 'labeled_fields': fields, 'structural_rows': structural,
            'actor_name_reference': {'source_id': key, 'source_name': units[0]['reading_text'],
                'korean_manual_name': term['draft_text'], 'current_draft_entry': copy.deepcopy(term),
                'manual_printed_pages': term_source['manual_printed_pages'],
                'manual_url': term_source['source_url'],
                'authority_limit': 'Current manual-backed name draft, not new approval and not permission to rename fictional roles or insert text into a build.'},
            'narrator': {'person': 'third-person editorial biography',
                'named_speaker': None, 'confidence': 'The text is third-person; no narrator credit or voiced-speaker identity is established.',
                'voice_candidate': 'Mock publicity/profile prose with absurd fictional credits. This is an interpretation for review, not approved Korean voice.'},
            'semantic_context': notes,
            'consumer_evidence': {'source_report': 'work/analysis/character_bio_consumer_001.json',
                'source_counts_and_metrics': {k: copy.deepcopy(v) for k, v in stats.items() if k != 'rows'},
                'fes_reference': copy.deepcopy(fes), 'fes_source_file': fes_ref},
            'translation_created': False, 'selected_for_build': False,
            'distribution_eligible': False, 'runtime_verified': False,
        })
    comparisons = [
        comparison(verified, 'fr', 'luc', 37, 44,
            'Is the connected Stacked/name joke bodily, and is Anita a police officer?',
            'Bien roulée / une sacrée paire / Anita Lapair corroborate body wordplay. The phrase un policier explicitly supports a police role; it does not establish a Korean rank. Do not import the French invented name or add explicit anatomy to EN.'),
        comparison(verified, 'de', 'luc', 40, 46,
            'Does German settle the precise job/rank?',
            'German retains Lieutenant Anita Stack and calls her Offizierin. Its generic/military-sounding term is less decisive than French policier for police context, and does not override EN law/justice.'),
        comparison(verified, 'fr', 'xui', 21, 22,
            'Does Her fans mean supporters or hand-held fans?',
            'Ses Fans chooses the supporters sense. It cannot prove the English excludes a weapon/supporter double meaning; uncertainty remains in this field.'),
        comparison(verified, 'de', 'xui', 21, 22,
            'Does a second localization resolve fans?',
            'Ihre Fans also means supporters rather than Fächer. Two localized choices support a reading but do not establish the full intended English wordplay.'),
        comparison(verified, 'de', 'xui', 42, 47,
            'Is I-Fu Yu a teenage-boy role, and is the EN his/her ambiguity retained?',
            'German identifies I-Fu Yu as a teenage boy and preserves seiner/ihrer. This confirms actor/role separation and retained pronoun play, not a transgender identity or a specific disguise plot.'),
        comparison(verified, 'fr', 'cho', 32, 36,
            'What does the critic dismember: directors or their work?',
            'French explicitly keeps les oeuvres des réalisateurs as the object. The EN criticism/dismemberment joke must not become a new claim of killing directors.'),
        comparison(verified, 'de', 'nin', 31, 45,
            'Are the charity reversal, Saltama spelling and mattress-tag offence intended source facts?',
            'German retains Saltama, charitable purpose versus Kleinlichkeit, and Matratzenetikettenabreißern (mattress-tag rippers). The exact EN offence is tag removal, not damaging whole mattresses.'),
    ]
    totals = {k: sum(p['denominator'][k] for p in profiles) for k in profiles[0]['denominator']}
    check(totals == dict(physical_rows=337, style_definition_rows=21, display_slots=316,
          nonempty_display_slots=222, blank_display_slots=94, style_run_context_units=93,
          complete_label_value_pairs=43, headings=7), 'Unexpected total denominator')
    refs = [prior.file_ref(p) for p in (*PINNED, *READ_ONLY_OLD)]
    result = {
        'schema_version': 1, 'package_id': 'character-bio-context-002', 'date': '2026-11-07',
        'artifact_kind': 'Source/context-only companion to context001, not translation or build input',
        'scope': list(CODES), 'excluded_existing_scope': ['ang (Shao Ting)', 'spa (Candi Roll)'],
        'supersedes_prior_artifacts': False,
        'source_authority': 'English original. FR/DE excerpts answer specified semantic questions only.',
        'baseline': prior.file_ref(prior.BASELINE),
        'source_provenance': {k: baseline[k] for k in ('baseline_id', 'source_sha256', 'container', 'container_sha256')},
        'source_copy_contract': 'Protected asset snapshots equal extraction-baseline assets exactly; never merge these copied fields back over the baseline. Derived reading joins and notes are non-authoritative views.',
        'denominator': totals, 'profiles': profiles, 'cross_language_comparisons': comparisons,
        'consumer_contract': {
            'report': prior.file_ref('work/analysis/character_bio_consumer_001.json'),
            'status': 'Static EN consumer established; runtime and Korean layout unverified.',
            'physical_rows_not_semantic_groups': True, 'soft_wrap': False,
            'font': 'SIMPLE (f2), not SYSTEM', 'maximum_payload_utf16_units_per_display_row': 79,
            'terminator_additional_utf16_units': 1, 'maximum_display_rows_including_blanks': 512,
            'nominal_width': 425, 'width_unit': 'original renderer coordinate units, not Korean glyph count',
            'control_policy': copy.deepcopy(consumer['authoring_control_contract']),
            'authoring_boundary': 'This package does not authorize reflow. Preserve physical rows/style associations until a separately reviewed target layout exists.',
        },
        'context_links': refs,
        'unresolved_global': [
            'Korean film titles, wordplay adaptations, rank mapping and narrative voice are not approved by this package.',
            'Xui possession Her fans is the explicit unresolved meaning choice; some broader allusion/phonetic readings remain candidates.',
            'No external-film reference has been verified against an external primary source here. Lexical resemblance alone is not a licensed title replacement.',
            'Korean glyph coverage, measured width, row wrapping, scroll reachability and runtime display remain untested.',
        ],
        'verification': {
            'source_files_match_pinned_inputs': True, 'protected_snapshots_equal_baseline': True,
            'all_337_rows_covered_once': True, 'all_source_rows_raw_roundtrip': True,
            'source_and_comparison_members_match_container_slices': True,
            'consumer_rows_and_fes_links_match_sources': True,
            'previous_context_and_drafts_referenced_not_regenerated': True,
            'translation_created': False, 'source_or_game_asset_written': False,
            'runtime_verified': False,
        },
    }
    for ref in refs:
        check(prior.file_ref(ref['path']) == ref, 'Input changed during analysis')
    return result


def document(data):
    lines = [
        '# Remaining seven actor biographies: source/context 002', '',
        'Context only. No Korean prose, title adaptation, row reflow, source change, game build or runtime test was performed.',
        'This is a companion to context001. Shao Ting (ang) and Candi Roll (spa) were not regenerated.', '',
        '## Lucy: read the whole connected passage first', '',
    ]
    luc = next(p for p in data['profiles'] if p['code'] == 'luc')
    lines += [next(f['source_reading_value'] for f in luc['labeled_fields'] if f['field'] == 'film_history'), '',
        'Stacked / Double-Stacked / Anita Stack must be considered together. FR supports body wordplay and explicitly calls the role a police officer (un policier). No particular Korean rank or new explicit anatomical description is approved.', '',
        '## Bounded denominator and source contract', '',
        '337 physical rows = 21 style definitions + 316 display slots (222 nonempty, 94 blank). The reading view has 93 style runs, or 7 headings and 43 complete label/value pairs. Monkey alone has an additional Life History field.', '',
        '| Code | Physical rows | Display slots | Nonempty | Blank | Reading runs | Field pairs |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for p in data['profiles']:
        d = p['denominator']
        lines.append('| ' + ' | '.join(str(x) for x in [p['code'], d['physical_rows'], d['display_slots'], d['nonempty_display_slots'], d['blank_display_slots'], d['style_run_context_units'], d['complete_label_value_pairs']]) + ' |')
    lines += ['',
        'JSON contains unchanged protected asset snapshots, full raw bytes, stable row IDs, offsets, exact CRLF, trailing spaces and source controls. The source below is a reading-only join: row boundaries are joined with spaces and edge whitespace is trimmed for reading, never for insertion.', '',
        'SCROLLY stores physical rows, does not soft-wrap, uses SIMPLE (f2), and allows at most 79 UTF-16 payload units plus NUL per row and 512 display rows including blanks. The nominal 425-unit width is not a Hangul character budget. Source definitions and blanks are preserved. Target wrapping/font/width/runtime checks remain separate.', '',
        '## Source profiles and context', '',
    ]
    for p in data['profiles']:
        ref = p['actor_name_reference']
        lines += [f"### {p['code']}: {ref['source_name']} / {ref['korean_manual_name']}", '',
                  f"Source: `{p['source_asset']}`. Name source: existing names002 plus Korean manual printed pages {', '.join(map(str, ref['manual_printed_pages']))}. This is an actor label, not permission to rename a fictional role.", '',
                  'Narrator: third-person editorial biography; a named narrator or spoken performance is not established.', '',
                  '#### Complete labeled source values', '']
        for field in p['labeled_fields']:
            lines += [f"**{field['source_label']}** {field['source_reading_value']}", '']
        for k, title in [('relationships','People, roles and referents'), ('chronology','Chronology and protected facts'),
                         ('jokes_and_cautions','Jokes and interpretation cautions'), ('pending_decisions','Still requiring judgment')]:
            lines += ['#### ' + title, '']
            lines += ['- ' + note for note in p['semantic_context'][k]]
            lines.append('')
        lines += ['#### Source-unit map (zero-based physical row orders)', '',
                  '| Unit | Source rows | First stable row ID |', '|---|---|---|']
        for unit in p['logical_units']:
            orders = unit['original_row_orders']
            span = str(orders[0]) if len(orders) == 1 else f'{orders[0]}–{orders[-1]}'
            lines.append(f"| {unit['context_unit_id']} | {span} | {unit['original_row_ids'][0]} |")
        lines.append('')
    lines += ['## Targeted FR/DE checks', '', 'EN remains authoritative. Each exact excerpt below has a matching source-file hash, container slice and byte extent in JSON.', '']
    for e in data['cross_language_comparisons']:
        lines += [f"### {e['language'].upper()} {Path(e['source_file']['path']).name}, rows {e['row_orders_0based'][0]}–{e['row_orders_0based'][1]}", '',
                  e['question'], '', '```text', e['source_text_exact'].rstrip('\r\n'), '```', '', e['finding'], '']
    lines += ['## Verification and use limits', '',
        f'- JSON: `{OUTPUT}`.', f'- Generator: `workspace/scripts/prepare_character_bio_context_002.py`.',
        '- Read-only recheck and negative checks: `python -B workspace/scripts/prepare_character_bio_context_002.py --check`.',
        '- Every source/comparison member was verified against its existing container slice. All seven FES joins and consumer row maps match.',
        '- Mutation checks reject changed IDs, changed raw bytes, altered denominator, lost semantic-unit rows and changed actor/role context.',
        '- This package is not a translation asset or a distribution-eligible input. Existing source and context001/drafts are unchanged.',
        '- No UI, emulator, window, input, process-control or game-asset writes were performed.', '',
    ]
    return '\n'.join(lines)


def validate(data, expected):
    check(data == expected, 'Context package differs from current protected inputs or documented analysis')
    check(json.loads(json.dumps(data, ensure_ascii=False)) == data, 'JSON roundtrip mismatch')
    for p in data['profiles']:
        snap = p['source_snapshot']
        raw = bytes.fromhex(snap['full_raw_hex'])
        for u in p['logical_units']:
            a, n = u['source_offset'], u['source_size']
            check(raw[a:a+n] == bytes.fromhex(u['raw_hex']) == u['source_with_controls_and_exact_crlf'].encode('utf-16le'), 'Unit slice mismatch')


def negative_checks(expected):
    mutations = [
        lambda x: x['profiles'][0]['source_snapshot']['protected_asset_snapshot']['rows'][7].update(id='corrupt'),
        lambda x: x['profiles'][0]['logical_units'][0].update(raw_hex='0000'),
        lambda x: x['denominator'].update(physical_rows=338),
        lambda x: x['profiles'][1]['logical_units'][-1]['original_row_ids'].pop(),
        lambda x: x['profiles'][3]['semantic_context']['relationships'].append('Actor replaced role'),
    ]
    for mutation in mutations:
        broken = copy.deepcopy(expected)
        mutation(broken)
        try:
            validate(broken, expected)
        except ValueError:
            pass
        else:
            raise ValueError('Deliberate corruption was not rejected')
    return len(mutations)


def main():
    data = build()
    validate(data, data)
    count = negative_checks(data)
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    doc = document(data).encode('utf-8')
    if '--check' in sys.argv:
        validate(prior.readj(OUTPUT), data)
        check((ROOT/DOC).read_bytes() == doc, 'Document differs from current derivation')
        print(json.dumps({'status': 'PASS_READ_ONLY', 'denominator': data['denominator'], 'negative_checks': count}))
        return
    for path in (OUTPUT, DOC):
        check(not (ROOT/path).exists(), 'Refusing to overwrite: ' + path)
    for path, payload in ((OUTPUT, encoded), (DOC, doc)):
        with (ROOT/path).open('xb') as stream:
            stream.write(payload)
        check((ROOT/path).read_bytes() == payload, 'Final-write readback mismatch: ' + path)
    validate(prior.readj(OUTPUT), data)
    print(json.dumps({'status': 'CREATED_CONTEXT_ONLY', 'output': OUTPUT,
        'sha256': prior.sha(encoded), 'document': DOC, 'denominator': data['denominator'],
        'negative_checks': count}))


if __name__ == '__main__':
    main()
