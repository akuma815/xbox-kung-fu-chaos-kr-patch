"""Immutable-source, file-only preparation of complete miniseries context units.

Writes only new versioned analysis files. Does not draft, build, or run the game.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
NAME = 'miniseries_context_001'
ACTORS = [('LAM', 'Lam', 'LAM'), ('NINJA', 'Ninja', 'NINJA'),
          ('CHOP', 'Chop', 'CHOP'), ('SPANKY', 'Spanky', 'SPANKY'),
          ('LUCY', 'Lucy', 'LUCY'), ('CHIKI', 'Chiki', 'CHIKI'),
          ('CAPTAIN', 'Captain', 'CAPTAIN'), ('XUI', 'Xui', 'XUITAN'),
          ('SHAO', 'Wu', 'WU')]
RANGES = [
    ('miniseries_list_copy', 0x156820, 0x156998),
    ('level_list_mode_dispatch', 0x1569D0, 0x156A0F),
    ('selected_title_factory', 0x159920, 0x1599A3),
    ('miniseries_instruction_index', 0x140605, 0x14061A),
    ('instruction_factory_call', 0x140625, 0x140630),
    ('game_template_name_and_episode_selection', 0x165EC0, 0x166010),
    ('variety_script_file_loader', 0x15DFF2, 0x15E006),
    ('objects_filename_reference', 0x177066, 0x1770AE),
]
CONTEXT = {
    'LAM_1': ('drunken_rescue', 'The player rescues fellow drinkers after a bar fight with cows. This is rescue play with blurred vision, not defeating the drunken brawlers.'),
    'LAM_2': ('ice_ninja_enemies', 'Ninjas interrupt iceberg meditation. Break ice walls and knock ninjas off the iceberg.'),
    'LAM_3': ('actor_reference_with_chop_polysemy', 'The opponent is a squatting Samurai and the named opponent config is PLAYER_CHOP. Chop is supported as the Chop & Styx actor reference, while an additional chop/strike pun is not disproved. German renders Karateschlag; that localization is conflicting evidence, not authority to erase the actor reference.'),
    'NINJA_1': ('nightmare_shadow_ninjas', 'A nightmare gang of shadows must be defeated to wake up. MysticScriptTwo makes ninja templates invisible with the shadow effect.'),
    'NINJA_2': ('moon_ninjas_and_lucy', 'Moon Ninjas resemble ordinary Ninjas. The instruction explicitly names Lucy as their boss and warns of low gravity.'),
    'NINJA_3': ('xui_actor_opponent', 'The girl in the bar accuses Ninja of possibly killing her family; config explicitly selects PLAYER_XUITAN. Xui is the opponent, not the owner of this Ninja episode.'),
    'CHOP_1': ('alien_rescue_archive', 'Roswell archive footage shows an angry man chasing five aliens after being probed. Collect and throw all five into the basket; it is not an ordinary fight against fast alien opponents.'),
    'CHOP_2': ('half_brother_team_story', 'The instruction explicitly calls the teammate the player\'s half-brother. The config has two PLAYER_LAM tomb robbers on team two and another PLAYER_CHOP on team one. Preserve the family/team premise; do not invent an independently named brother or claim the tomb belongs to the brother.'),
    'CHOP_3': ('two_sisters_wooden_man_contest', 'Two sisters challenge the player to a wooden-man duel; the instruction names Xui and her sister, and the config uses two PLAYER_XUITAN opponents. Poison on the player\'s sword makes trip attacks instantly kill them.'),
    'SPANKY_1': ('community_service_rescue', 'Community refers to a sentence of community service. Bounce 85 drunken brawlers into a police boat, with very fast action.'),
    'SPANKY_2': ('captain_actor_opponent', 'The instruction explicitly names super villain Captain Won Ton. The player and her sister fight him together. Config has a PLAYER_SPANKY teammate and PLAYER_CAPTAIN opponent.'),
    'SPANKY_3': ('taunting_captain_and_chop', 'The instruction names Captain and Chop as the two men on a cruise. Win by taunting 20 times rather than by interpreting shouting as a training lesson.'),
    'LUCY_1': ('cannon_ninjas_and_ninja_boss', 'Ninja challenges Lucy after losing hopscotch. His game is DODGE THE CANNON NINJAS AND DEFEAT ME TO WIN. Cannons are the challenge mechanism, not a character name. The wave file names nin as the boss.'),
    'LUCY_2': ('plural_monkeys_using_chiki', 'The story explicitly describes plural deadly-kissing monkeys; Candi is the teammate who will not hurt them. Config uses two PLAYER_CHIKI enemies and a PLAYER_SPANKY teammate. Their actor/template origin does not make the plural noun a personal name.'),
    'LUCY_3': ('wizard_and_invincible_smoke_spirits', 'Defeat a wizard while avoiding two invincible smoke spirits. Config uses two PLAYER_XUITAN and PLAYER_LAM; the prose does not identify those characters by their ordinary actor names.'),
    'CHIKI_1': ('gold_theft_disguise', 'The player poses as a human archaeologist and steals tomb gold before being found out. Description easy money is intentionally indirect.'),
    'CHIKI_2': ('football_hooligan_brawl', 'The instruction identifies a gang of football fans demanding beer, then calls them hooligans and thugs. This is a fight with football supporters, not a football match or a survival ball game. All attack together.'),
    'CHIKI_3': ('poisoned_lair_wizard', 'Ghosts and their wizard occupy a poisonous lair. The paired description\'s Monkey refers to the player context; it is not evidence that every occurrence of monkey in other episodes names the same actor.'),
    'CAPTAIN_1': ('plural_candi_actor_opponents', 'The instruction describes a pair of girls attacking Captain\'s mountain lair; config uses two PLAYER_SPANKY opponents. English Candis is plural actor wording; French/German singular Candi do not erase the English plural pair.'),
    'CAPTAIN_2': ('rabbit_bunny_misunderstanding', 'Captain is hunting rabbits and tells two ladies he wants two cute bunnies to take home and play with; they attack with shotguns. Config uses two PLAYER_LUCY opponents. Hare is not a new named actor, and reducing this to actual shotgun-carrying rabbits would lose the misunderstanding. The precise intended English idiom/pun remains an adaptation decision.'),
    'CAPTAIN_3': ('ghost_squashing', 'Captain Won Ton rescues a town from five ghosts. Only his Super Attack squash damages them, explaining the description\'s reference to his bottom.'),
    'XUI_1': ('fever_fishing', 'Yellow fever makes the player hungry during a jungle holiday. Hit the giant fish ten times with scarce turtles. Preserve the source story without presenting it as a real medical claim.'),
    'XUI_2': ('single_monkey_chiki_opponent', 'A naughty Monkey boasts he can jump higher than any girl. The config selects one PLAYER_CHIKI opponent; a spinning-pole jumping contest follows. The opponent identity is supported, but Monkey remains the source epithet/noun. Do not automatically replace the title word with a proper name.'),
    'XUI_3': ('invisible_ninja_threat', 'Invisible ninjas and their Invisible Ninja boss threaten the forest. English description says what cannot be seen CAN hurt; German incorrectly supplies the opposite negation. Do not let the supporting translation reverse the target English meaning.'),
    'SHAO_1': ('pole_standing_record', 'The story is a pole-standing record attempt with three rivals; beat them off their poles while judges are at lunch. The title Pole Vault is a playful label, not proof of conventional athletics.'),
    'SHAO_2': ('bunny_ninja_party', 'The instruction recounts Shao\'s 1950 Playboy-penthouse party that actually had Bunny Ninjas. Captain is a teammate. Preserve HARD-space-close-parenthesis in the original identity; do not normalize it.'),
    'SHAO_3': ('plural_clown_monkeys', 'Shao Ting\'s nightmare explicitly consists of evil Clown Monkeys in a dark jungle with Ninja spectres. The selected wave file repeatedly specifies chi2, documented in that file as an alternate outfit. The plural nightmare creatures should not be flattened into the ordinary actor name.'),
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify', action='store_true')
    args = ap.parse_args()
    snapshots = {}
    def read(path):
        if path not in snapshots:
            snapshots[path] = (ROOT / path).read_bytes()
        return snapshots[path]
    def jread(path):
        return json.loads(read(path).decode('utf-8-sig'))
    profile = jread('workspace/config/source_profile.json')
    inventory = jread('work/analysis/disc_inventory.json')
    old = jread('work/analysis/remaining_name_context_001.json')
    prior = jread('work/analysis/formatted_training_title_consumers_001.json')
    source = jread('workspace/text/source/global_en_strings.json')
    local = jread('workspace/config/paths.local.json')
    image_path = ROOT / local['source_image']
    assert inventory['source_sha256'] == profile['source']['sha256']
    with image_path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
        assert digest == profile['source']['sha256']
        objects_entry = next(e for e in inventory['entries'] if e['path'] == 'objects.txt')
        f.seek(objects_entry['offset'])
        objects_raw = f.read(objects_entry['size'])
        assert len(objects_raw) == objects_entry['size']
    objects_id = 'source-disc:objects.txt'
    input_hashes = {objects_id: sha(objects_raw)}
    text_sources = {objects_id: objects_raw}
    b = read('extracted/disc/default.xbe')
    assert sha(b) == 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    u32 = lambda at: struct.unpack_from('<I', b, at)[0]
    sections = [struct.unpack_from('<9I', b, u32(0x120)-u32(0x104)+n*56)
                for n in range(u32(0x11c))]
    def off(va, n=1):
        candidates = [s for s in sections if s[1] <= va and va+n <= s[1]+s[4]]
        assert len(candidates) == 1
        s = candidates[0]
        return s[3]+va-s[1]
    def blob(va, n):
        o = off(va, n)
        return b[o:o+n]
    def cstring(va):
        o = off(va)
        z = b.index(0, o)
        raw = b[o:z+1]
        assert off(va, len(raw)) == o
        return dict(va=hex(va), file_offset=o, raw_hex=raw.hex(), text=raw[:-1].decode('ascii'))
    def pointer(va):
        raw = blob(va, 4)
        return dict(va=hex(va), file_offset=off(va), raw_hex=raw.hex(),
                    target=cstring(struct.unpack('<I', raw)[0]))
    def rawspan(path, raw, start, end):
        bb = raw[start:end]
        return dict(source=path, byte_offset=start, byte_size=end-start,
                    sha256=sha(bb), raw_hex=bb.hex(), text=bb.decode('cp1252'))
    def blocks(path, raw, pattern):
        t = raw.decode('cp1252')
        result = {}
        for m in re.finditer(pattern, t):
            assert m['name'] not in result
            r = rawspan(path, raw, m.start(), m.end())
            r['name'] = m['name']
            active = []
            for line in m[0].splitlines():
                line = line.split('//', 1)[0]
                f = re.fullmatch(r'\s*(\w+)\s*\(([^()]*)\)\s*', line)
                if f:
                    active.append(dict(field=f[1], value=f[2].strip()))
            r['active_fields_in_source_order'] = active
            result[m['name']] = r
        return result
    objblocks = blocks(objects_id, objects_raw,
                       r'CVariety\w+\s+(?P<name>\w+)\s*\{[^{}]*\}')
    scriptpath = 'extracted/jam/global_common/variety.txt'
    scriptblocks = blocks(scriptpath, read(scriptpath),
                          r'CVarietyScript\s+(?P<name>\w+)\s*\{[^{}]*\}')
    levelpath = 'extracted/jam/global_common/levels.txt'
    levelblocks = blocks(levelpath, read(levelpath),
                         r'Level\s*\(\s*(?P<name>\w+)\s*\)\s*\{[^{}]*\}')
    def fields(block):
        return {x['field']: x['value'] for x in block['active_fields_in_source_order']}
    languages = {}
    for lang in ('en', 'fr', 'de'):
        path = f'extracted/jam/global_{lang}/strings.inf'
        raw = read(path)
        t = raw[2:].decode('utf-16le')
        pos = 2
        rows = {}
        for line in t.splitlines(keepends=True):
            lr = line.encode('utf-16le')
            m = re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', line, re.S)
            if m:
                r = dict(id=f'global_{lang}:'+m['key'], key=m['key'],
                         line_offset=pos, line_size=len(lr), raw_line_hex=lr.hex(),
                         raw_value=m['value'], prefix=m['prefix'], suffix=m['suffix'])
                assert (r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le') == lr
                rows[m['key']] = r
            pos += len(lr)
        assert pos == len(raw) and len(rows) == 1115
        languages[lang] = rows
    en = languages['en']
    assert list(en.values()) == source['records']
    def row(lang, key):
        r = dict(languages[lang][key])
        r['source_path'] = f'extracted/jam/global_{lang}/strings.inf'
        r['source_sha256'] = sha(read(r['source_path']))
        r['raw_line_sha256'] = sha(bytes.fromhex(r['raw_line_hex']))
        r['raw_value_utf16le_sha256'] = sha(r['raw_value'].encode('utf-16le'))
        r['literal_backslash_controls'] = [dict(character_offset=m.start(), token=m[0],
                                                utf16le_hex=m[0].encode('utf-16le').hex())
                                           for m in re.finditer(r'\\.', r['raw_value'])]
        return r
    evidence = []
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    for name, start, end in RANGES:
        raw = blob(start, end-start)
        insns = list(md.disasm(raw, start))
        assert sum(x.size for x in insns) == len(raw)
        assert all(x.address == start+sum(y.size for y in insns[:i]) for i,x in enumerate(insns))
        evidence.append(dict(id=name, va_start=hex(start), va_end_exclusive=hex(end),
                             file_offset=off(start, len(raw)), byte_size=len(raw),
                             sha256=sha(raw), raw_hex=raw.hex(),
                             instructions=[dict(va=hex(x.address), raw_hex=x.bytes.hex(),
                                                mnemonic=x.mnemonic, operands=x.op_str) for x in insns]))
    groups = []
    usedconfigs = {}
    usedscripts = {}
    usedlevels = {}
    usedwaves = {}
    for actor_index, (keyactor, templateactor, instr_actor) in enumerate(ACTORS):
        charname = templateactor+'VarietyGame'
        charblock = objblocks[charname]
        charfields = fields(charblock)
        continues = objblocks[charfields['Continues']]
        usedconfigs[charname] = charblock
        usedconfigs[continues['name']] = continues
        for n, nth in enumerate(('One','Two','Three'), 1):
            stem = f'{keyactor}_{n}'
            idx = actor_index*3+n-1
            va = 0x35f520+idx*60
            raw = blob(va, 60)
            titlekey = f'IDS_VARIETY_{keyactor}_TITLE_{n}'
            desckey = f'IDS_VARIETY_{keyactor}_DESC_{n}'
            instrkey = f'IDS_INSTRUCT_VAR_{instr_actor}_{n}'
            tp, dp, lp, ip = pointer(va+8), pointer(va+44), pointer(va+48), pointer(0x360050+4*idx)
            assert tp['target']['text'] == titlekey and dp['target']['text'] == desckey
            assert ip['target']['text'] == instrkey
            levelname = charfields['Level'+nth]
            cfg = objblocks[levelname]
            cf = fields(cfg)
            diff = objblocks[cf['DifficultySettings']]
            script = scriptblocks[cf['ScriptName']]
            usedconfigs[levelname] = cfg
            usedconfigs[diff['name']] = diff
            usedscripts[script['name']] = script
            setname = cf['MovieSet'].split()[-1].removeprefix('MOVIE_SET_').lower()
            scenename = cf['MovieScene'].split()[-1].removeprefix('MOVIE_SCENE_').lower()
            # Source DOJO+DELETED is the Mystic scene; use explicit available level definitions.
            actuallevel = 'mystic' if (setname, scenename) == ('dojo','deleted') else setname+{'main':'', 'closing':'_closing_scene', 'deleted':'_deleted_scene'}[scenename]
            level = levelblocks.get(actuallevel)
            wave = None
            if level:
                usedlevels[actuallevel] = level
                wavename = fields(level).get('AttackWaves'+cf['AttackWaveIndex'])
                if wavename and wavename != 'none':
                    wavepath = 'extracted/jam/global_common/'+wavename
                    if (ROOT/wavepath).exists():
                        wraw = read(wavepath)
                        usedwaves[wavepath] = rawspan(wavepath, wraw, 0, len(wraw))
                        wave = wavepath
            kind, meaning = CONTEXT[stem]
            groups.append(dict(group_id=f'miniseries:{stem}', actor_table_index=actor_index,
                               episode_index_zero_based=n-1, menu_record_index=idx,
                               complete_unit_roles=['title','description','lock','instruction','character_config','level_config','difficulty_config','script'],
                               english=dict(title=row('en',titlekey), description=row('en',desckey),
                                            lock=row('en',lp['target']['text']), instruction=row('en',instrkey)),
                               supporting_languages={lang:dict(title=row(lang,titlekey),description=row(lang,desckey)) for lang in ('fr','de')},
                               title_referent=dict(classification=kind, finding=meaning,
                                                  evidence_basis='paired target English full instruction plus explicit opponent/team/script configuration, not owner enum alone'),
                               config_refs=dict(character=charname,continues=continues['name'],level=levelname,
                                                difficulty=diff['name'],script=script['name']),
                               config_fields=cf, difficulty_fields=fields(diff),
                               level_definition_candidate=actuallevel, wave_file=wave,
                               level_wave_link_limit='Source name/scene correspondence; no resource-residency or executed level-load proof. Mystic is the DOJO deleted-scene source context.',
                               menu_record=dict(va=hex(va),file_offset=off(va,60),size_bytes=60,
                                                raw_hex=raw.hex(),sha256=sha(raw),dwords=list(struct.unpack('<15I',raw))),
                               pointer_evidence=dict(title=tp,description=dp,lock=lp,instruction=ip)))
    assert len(groups) == 27
    assert {g['english']['title']['key'] for g in groups} == {r['title']['text'] for r in old['miniseries_pointer_neighborhoods']}
    assert all(g['english']['title']['raw_value'].count('\\n') == 1 for g in groups)
    assert en['IDS_VARIETY_SHAO_TITLE_2']['raw_value'] == 'Ninja Bunnies\\n(HARD )'
    supporting = [row('en',k) for k in en if k.startswith('PLAYER_') or k.startswith('IDS_PLAYER_') or k in ('LOCK_GAME_VARIETY','IDS_MAIN_MENU_BUTTON_VARIETY')]
    screens = []
    for path in ['extracted/jam/front_end_en/varietylevel.fes', 'extracted/jam/global_en/varietyinitial.fes', 'extracted/jam/global_en/pausevarietyinst.fes']:
        raw = read(path)
        screens.append(rawspan(path, raw, 0, len(raw)))
    input_hashes.update({p:sha(raw) for p,raw in snapshots.items()})
    results = dict(
        schema_version=1, audit_id=NAME, date='2026-11-07',
        purpose='Complete source-only context for a future authored miniseries title and description batch; not translation or build input',
        summary=dict(groups=27,english_records=108,title_description_records=54,supporting_language_title_description_records=108,
                     configuration_blocks=len(usedconfigs),script_blocks=len(usedscripts),level_blocks=len(usedlevels),wave_files=len(usedwaves),
                     authored_translations=0,runtime_performed=False,product_build_run=False),
        source_identity=dict(profile=profile['profile_id'],profile_status=profile['status'],
                             iso_relative_path=local['source_image'],iso_size=image_path.stat().st_size,iso_sha256_recomputed=digest,
                             xbe_sha256=sha(b),objects_member_inventory=objects_entry,objects_member_sha256=sha(objects_raw),
                             objects_line_endings='Raw source contains CR CR LF. Byte spans and hex are retained exactly; no text normalization.'),
        functional_groups=groups, supporting_english_records=supporting,
        configuration_blocks=list(usedconfigs.values()), script_blocks=list(usedscripts.values()),
        level_blocks=list(usedlevels.values()), wave_files=list(usedwaves.values()), screens=screens,
        consumer_findings=[
            'List mode owner+0x134==1 calls 0x156820. It copies 15 dwords from 0x35F520 + 60*(3*game_state(+0x30)+episode). The loop enumerates exactly episodes 0..2. Title +8, description +44, lock +48 are preserved from source bytes.',
            'The shared selected-record title path reads payload+8 at 0x159997 and calls 0x137FD0 with style 14, context 4. The prior identified style14 and slash+n factory evidence is pinned by hash; this is a static route, not layout or runtime verification.',
            'At 0x140605 the instruction branch uses 3*game_state(+0x30)+game_state(+0x0C), then indexes 0x360050. Every one of the 27 pointers exactly names the instruction grouped here.',
            'At 0x165EC0 the game setup switches actor indices 0..8 through the exact Lam/Ninja/Chop/Spanky/Lucy/Chiki/Captain/Xui/Wu template names, stores the object at +0x26C, then selects level reference +0x28/+0x2C/+0x30 for episodes 0/1/2.',
            'The source objects.txt character templates connect LevelOne/Two/Three to explicit level definitions, difficulty definitions, opponent/team values, and ScriptName. Corresponding script blocks are reproduced completely, including comments and disabled commands.',
            'The XBE contains an objects.txt name reference and a variety.txt loader call. The bounded excerpts do not prove all resource initialization, effective overwrites, success of object lookup, or gameplay execution.',
        ],
        protected_source_notes=[
            'All 27 English titles contain one literal backslash+n sequence, UTF-16LE 5c006e00. This is two source characters, not an actual LF or a forward-slash+n sequence.',
            'IDS_VARIETY_SHAO_TITLE_2 is exactly Ninja Bunnies\\n(HARD ). The space is after HARD and before the closing parenthesis, not after the whole value.',
            'Full raw records include original uppercase/lowercase, punctuation, internal quote characters, leading/trailing whitespace and exact lexical prefix/suffix. No spelling or whitespace correction was applied.',
            'Supporting instructions also contain literal control tokens such as backslash+j/a/g/s. Their exact bytes and positions are context evidence; this report does not authorize moving or translating controls.',
            'French and German title controls differ from English, including additional <0.9> prefixes and literal line breaks. They are language-specific supporting source, not replacement layout instructions.',
        ],
        ambiguity_and_conflict_register=[
            dict(id='mystic_chop',finding='Target instruction and PLAYER_CHOP opponent establish actor relevance. German Karateschlag supports a strike reading instead. Preserve potential wordplay rather than declaring actor-only or noun-only intent proved.'),
            dict(id='monkey_names',finding='Jumping Monkey identifies one PLAYER_CHIKI opponent but uses an epithet. Dojo Monkeys and Nightmare Monkeys explicitly narrate plural creatures, including Clown Monkeys. Shared actor templates do not authorize global personal-name substitution.'),
            dict(id='mystic_candis',finding='English plural Candis, two configured PLAYER_SPANKY opponents, and pair-of-girls instruction align. French/German singular Candi differ. Exact adaptation awaits author/reviewer judgment.'),
            dict(id='shotgun_hare',finding='Two women with shotguns arise from a rabbit/bunny double meaning. The precise title pun/adaptation is unresolved; not a literal new hare actor.'),
            dict(id='supporting_language_conflict',finding='German XUI_DESC_3 says what cannot be seen cannot hurt, opposing target English can hurt. French CHIKI_DESC_2 says lead the team, whereas target says take on the team and full instructions describe fighting hooligans. Supporting translations are not authoritative corrections.'),
            dict(id='source_rule_timing',finding='Do not normalize apparent instruction/config differences. NINJA_1 says 90 seconds but MysticScriptTwo sets 95; SPANKY_2 says 3 minutes but MysticScriptThree sets 195; SPANKY_1 says less than 1 minute while KungFuCSScriptThree sets 72. Effective timing and later overrides are not proven here.'),
            dict(id='config_naming',finding='Legacy source names such as DOJO versus WAREHOUSE and script comments are not user-facing meaning. Full target instructions take precedence for story interpretation; raw config labels remain unchanged.'),
        ],
        decoder=dict(implementation='capstone',version=capstone.__version__,architecture='IA-32',bits=32,skipdata=False,
                     scope='Eight bounded ranges with gap-free decode; no complete CFG or all-reference claim'),
        bounded_disassembly=evidence,
        prior_consumer_evidence=dict(path='work/analysis/formatted_training_title_consumers_001.json',sha256=sha(read('work/analysis/formatted_training_title_consumers_001.json')),
                                     applicable_scope='Shared style14 title factory and literal backslash+n interpretation only; not inherited gameplay or layout approval'),
        limits=[
            'Only local files were read. No UI, emulator, focus, window, input, process inspection, source writing, translation rewriting, font work, ISO modification or product build.',
            'This artifact preserves English and supporting source text. It contains no drafted Korean prose, wording approvals, semantic adoption, or release eligibility.',
            'The complete intended authoring unit is TITLE + DESC plus mandatory full INSTRUCT and LOCK context, not isolated name strings. All 27 groups stay intact.',
            'Actual runtime layout, glyph supply, clipping and title/description geometry remain unverified. Source title length is not a capacity limit.',
            'Descriptions and locks are linked by exact stored fields; their complete rendering paths are not separately traced in this report.',
            'Source config fields, scripts and wave files are static evidence. No claim that every raw Opponent slot is active: OpponentNumbers, combat rule, wave spawning and scripts can change actual participation.',
            'Candidate level/wave links are source-name correlations, not a complete movie-set enum-to-runtime-resource proof. They supplement, rather than replace, target instructions and exact character/level template links.',
        ],
        input_hashes=input_hashes,
        preservation=dict(tracked_inputs_rechecked_byte_identical=True,existing_files_overwritten=False))
    for p,raw in snapshots.items():
        assert (ROOT/p).read_bytes() == raw, ('input changed',p)
    assert image_path.stat().st_size == results['source_identity']['iso_size']
    mdlines = [f'# {NAME}', '', 'Source-only context preparation. No Korean drafting, source edits, runtime testing, or build.', '',
               '## Useful findings', '',
               '- 27 complete units retain 108 English TITLE/DESC/LOCK/INSTRUCT records and 108 French/German TITLE/DESC support records.',
               '- Each unit has explicit character-to-level-to-difficulty-to-script links from the source disc objects.txt, not just an owner enum.',
               '- Mystic Chop has a PLAYER_CHOP opponent. Mystic Captain explicitly names Captain Won Ton. Mystic Candis has two Candi-template opponents. Xui Barfight explicitly configures Xui as the opponent.',
               '- Forest Cannons is dodging Cannon Ninjas; Football Survival is a football-hooligan brawl; Shotgun Hare is a rabbit/bunny misunderstanding with shotgun-wielding women.',
               '- Dojo Monkeys and Nightmare Monkeys remain plural story creatures. Jumping Monkey identifies a single Chiki-template opponent, but noun/epithet versus proper-name wording is not a mechanical substitution.',
               '- HARD-space-close-parenthesis and every literal backslash control are preserved. Supporting-language mistakes and apparent instruction/config timing differences are flagged, not silently fixed.', '',
               '## Identity and bounds', '', f'- Source ISO SHA-256 recomputed: {digest}', f'- Source XBE SHA-256: {sha(b)}',
               f'- objects.txt extent: {objects_entry["offset"]} + {objects_entry["size"]} bytes; SHA-256 {sha(objects_raw)}.',
               '- JSON is the exact-byte evidence package, including raw record IDs, offsets, full originals, hashes, config blocks, wave files and bounded disassembly.', '', '## All 27 full functional groups', '']
    for g in groups:
        e=g['english'];mdlines += [f'### {g["group_id"]}', '',
            f'TITLE [{e["title"]["id"]}]: {e["title"]["raw_value"]}', '',
            f'DESC [{e["description"]["id"]}]: {e["description"]["raw_value"]}', '',
            f'LOCK [{e["lock"]["id"]}]: {e["lock"]["raw_value"]}', '',
            f'INSTRUCT [{e["instruction"]["id"]}]: {e["instruction"]["raw_value"]}', '',
            'Context: '+g['title_referent']['finding'], '',
            'Config: '+json.dumps(g['config_refs'],ensure_ascii=False), '',
            'Fields: '+json.dumps(g['config_fields'],ensure_ascii=False), '',
            'Difficulty: '+json.dumps(g['difficulty_fields'],ensure_ascii=False), '',
            'French title: '+g['supporting_languages']['fr']['title']['raw_value'],
            'German title: '+g['supporting_languages']['de']['title']['raw_value'], '']
    mdlines += ['## Ambiguities and source conflicts','']
    for r in results['ambiguity_and_conflict_register']:
        mdlines += [f'- {r["id"]}: {r["finding"]}']
    mdlines += ['', '## Consumer findings', ''] + ['- '+s for s in results['consumer_findings']]
    mdlines += ['', '## Limits', ''] + ['- '+s for s in results['limits']]
    outputs = {f'work/analysis/{NAME}.json':(json.dumps(results,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),
               f'work/analysis/{NAME}.md':('\n'.join(mdlines)+'\n').encode('utf-8')}
    for p,raw in outputs.items():
        dest=ROOT/p
        if args.verify:
            assert dest.read_bytes()==raw, ('report mismatch',p)
        else:
            with dest.open('xb') as f:
                f.write(raw)
            assert dest.read_bytes()==raw
    print(json.dumps(dict(summary=results['summary'],outputs={p:sha(raw) for p,raw in outputs.items()},verification=args.verify),indent=2))

if __name__ == '__main__':
    main()
