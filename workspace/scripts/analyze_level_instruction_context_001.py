"""Evidence-only, file-only context for ordinary and NC level instruction units.

Default audits in memory. --write creates only the two new versioned outputs;
--verify re-derives and byte-compares them. Never drafts or edits translation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
NAME = 'level_instruction_context_001'
OBJECT_OFFSET = 388517888
OBJECT_SIZE = 298937
OBJECT_SHA = '8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406'
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
TABLES = {'asset': (0x35DB38, 40), 'formatted_title': (0x35DBD8, 40),
          'plain_title': (0x35DC78, 40), 'description': (0x35DD18, 40),
          'battle_description': (0x35DDB8, 39), 'championship_description': (0x35DE54, 13),
          'lock': (0x35DF28, 40), 'description_at_3': (0x35ED88, 40),
          'description_at_4': (0x35EE28, 40), 'ordinary_instruction': (0x35FD90, 40),
          'ninja_instruction': (0x35FE30, 40)}
RANGES = [('instruction_factory', 0x140280, 0x1402BC),
          ('ordinary_instruction_and_rule_composition', 0x1402C0, 0x14040F),
          ('other_rule_composition', 0x140410, 0x140508),
          ('instruction_dispatch', 0x140510, 0x140648),
          ('level_list_copy_and_description_switch', 0x156630, 0x15681F),
          ('level_list_dispatch', 0x1569D0, 0x156A0F),
          ('ordinary_description_lookup', 0x1620C0, 0x1620D7),
          ('battle_description_lookup', 0x163FE0, 0x163FF7)]
SLOTS = list(range(19)) + [20, 30, 33, 36]
CONFIG_TYPES = re.compile(r'^C(?:Titanic|Dinosaur|Adventure|Forest|SciFi|KungFu|Warehouse|CharacterGlobal)')
WAVE_STATS = {'BlockBuster', 'CriticalAcclaim', 'BreakEven', 'Turkey', 'StraightToVideo',
              'BossWave', 'BossEnergy', 'BossDeathEnergyLoss', 'BossSigDeathEnergyLoss',
              'BossDifficulty1', 'BossDifficulty2', 'AwardPoints'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build():
    inputs = {}
    def read(path):
        if path not in inputs:
            inputs[path] = (ROOT / path).read_bytes()
        return inputs[path]
    def jread(path):
        return json.loads(read(path).decode('utf-8-sig'))
    source = jread('workspace/text/source/global_en_strings.json')
    profile = jread('workspace/config/source_profile.json')
    inv = jread('work/analysis/disc_inventory.json')
    mini = jread('work/analysis/miniseries_context_001.json')
    old = jread('work/analysis/remaining_name_context_001.json')
    review = jread('work/analysis/level_titles_review_001.json')
    draft = jread('workspace/text/translation/level_titles_draft_001.json')
    token_policy = jread('work/analysis/inf_escape_policy_001.json')
    # Guard the canonical ledger, source, and existing parent-visible reports.
    for path in ['workspace/text/translation/ko_strings.json', 'README.md', 'docs/STATUS.md']:
        read(path)
    local = jread('workspace/config/paths.local.json')
    iso = ROOT / local['source_image']
    member = next(e for e in inv['entries'] if e['path'] == 'objects.txt')
    assert (member['offset'], member['size']) == (OBJECT_OFFSET, OBJECT_SIZE)
    assert inv['source_sha256'] == profile['source']['sha256'] == mini['source_identity']['iso_sha256_recomputed']
    assert iso.stat().st_size == mini['source_identity']['iso_size']
    with iso.open('rb') as f:
        f.seek(OBJECT_OFFSET)
        objects = f.read(OBJECT_SIZE)
    assert sha(objects) == OBJECT_SHA == mini['source_identity']['objects_member_sha256']
    b = read('extracted/disc/default.xbe')
    assert sha(b) == XBE_SHA == token_policy['source_identity']['xbe_sha256']
    u32 = lambda at: struct.unpack_from('<I', b, at)[0]
    sections = [struct.unpack_from('<9I', b, u32(0x120)-u32(0x104)+i*56)
                for i in range(u32(0x11c))]
    def off(va, size=1):
        found = [s for s in sections if s[1] <= va and va+size <= s[1]+s[4]]
        assert len(found) == 1, hex(va)
        s = found[0]
        return s[3]+va-s[1]
    def to_va(at):
        found = [s for s in sections if s[3] <= at < s[3]+s[4]]
        return found[0][1]+at-found[0][3] if len(found) == 1 else None
    def span(path, raw, start=0, end=None):
        end = len(raw) if end is None else end
        chunk = raw[start:end]
        return dict(source=path, byte_offset=start, byte_size=len(chunk),
                    sha256=sha(chunk), raw_hex=chunk.hex(), text=chunk.decode('cp1252'))
    def cstring(va):
        if not va:
            return None
        at = off(va)
        end = b.index(0, at)+1
        raw = b[at:end]
        assert off(va, len(raw)) == at
        return dict(va=hex(va), file_offset=at, text=raw[:-1].decode('ascii'),
                    raw_hex=raw.hex(), sha256=sha(raw))
    def pointer(va):
        at = off(va, 4)
        raw = b[at:at+4]
        target = cstring(struct.unpack('<I', raw)[0])
        return dict(va=hex(va), file_offset=at, raw_hex=raw.hex(), target=target,
                    pointer_state='null' if target is None else 'empty_cstring' if target['text']=='' else 'named_cstring')
    def xrefs(text):
        result = []
        for m in re.finditer(re.escape(text.encode('ascii')+b'\0'), b):
            va = to_va(m.start())
            if va is None:
                continue
            refs = []
            for q in re.finditer(re.escape(struct.pack('<I', va)), b):
                refs.append(dict(file_offset=q.start(), va=hex(to_va(q.start())) if to_va(q.start()) else None,
                                 raw_hex=b[q.start():q.start()+4].hex()))
            result.append(dict(string=cstring(va), exact_pointer_bytes=refs))
        return result
    languages = {}
    for lang in ('en', 'fr', 'de'):
        path = f'extracted/jam/global_{lang}/strings.inf'
        raw = read(path)
        assert raw[:2] == b'\xff\xfe'
        rows = {}
        offset = 2
        for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
            encoded = line.encode('utf-16le')
            m = re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', line, re.S)
            if m:
                assert m['key'] not in rows
                rows[m['key']] = dict(id=f'global_{lang}:'+m['key'], key=m['key'],
                    line_offset=offset, line_size=len(encoded), raw_line_hex=encoded.hex(),
                    raw_value=m['value'], prefix=m['prefix'], suffix=m['suffix'])
                assert (m['prefix']+m['value']+m['suffix']).encode('utf-16le') == encoded
            offset += len(encoded)
        assert offset == len(raw) and len(rows) == 1115
        languages[lang] = rows
    en = languages['en']
    assert list(en.values()) == source['records']
    assert sha(read(source['source_path'])) == source['source_sha256']
    def record(lang, key):
        if key not in languages[lang]:
            return dict(key=key, presence='missing_from_canonical_language_table')
        r = dict(languages[lang][key])
        r.update(source_path=f'extracted/jam/global_{lang}/strings.inf',
                 raw_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
                 raw_value_utf16le_hex=r['raw_value'].encode('utf-16le').hex(),
                 empty_value=r['raw_value']=='')
        r['source_sha256'] = sha(read(r['source_path']))
        r['controls_in_source_order'] = [dict(character_offset=m.start(), token=m[0],
            raw_utf16le_hex=m[0].encode('utf-16le').hex(),
            kind='line_break' if m[0]=='\\n' else 'action' if m[0][1:] in token_policy['action_index_map'] else 'unresolved',
            action_index=token_policy['action_index_map'].get(m[0][1:]))
            for m in re.finditer(r'\\.', r['raw_value'])]
        return r
    used = set()
    def use(key):
        if key:
            used.add(key)
        return 'global_en:'+key if key in en else None
    target_keys = [k for k in en if k.startswith(('IDS_INSTRUCT_LEVEL_', 'IDS_INSTRUCT_NC_'))]
    assert len(target_keys) == 37
    tables = {name: [dict(slot=i, **pointer(base+4*i)) for i in range(count)]
              for name, (base, count) in TABLES.items()}
    def key_at(table, slot):
        r = tables[table][slot]['target']
        return r['text'] if r else None
    # Recheck the prior shared title/asset coordinates against fresh bytes.
    for r in old['parallel_level_pointer_rows']:
        for oldfield,newfield in [('level_asset','asset'),('IDS_title','formatted_title'),('TIT_title','plain_title')]:
            assert r[oldfield]['raw_hex'] == tables[newfield][r['index']]['raw_hex']
    draft_by_id = {r['id']:r for r in draft['entries']}
    def blocks(path, raw, pattern):
        result = []
        for m in re.finditer(pattern, raw.decode('cp1252')):
            r = span(path, raw, m.start(), m.end())
            r.update(m.groupdict())
            fields = []
            for lm in re.finditer(r'[^\r\n]+', m[0]):
                line = lm[0].split('//',1)[0]
                fm = re.fullmatch(r'\s*(\w+)\s*\(([^()]*)\)\s*', line)
                if fm:
                    fields.append(dict(field=fm[1], value=fm[2].strip(),
                                       source_byte_offset=m.start()+lm.start(), raw_line=lm[0]))
            r['active_fields_in_source_order'] = fields
            result.append(r)
        return result
    configs = [c for c in blocks('source-disc:objects.txt',objects,
        r'(?P<type>\w+)\s+(?P<name>\w+)\s*\{[^{}]*\}') if CONFIG_TYPES.match(c['type'])]
    for c in configs:
        c['iso_byte_offset'] = OBJECT_OFFSET+c['byte_offset']
        c['xbe_name_evidence'] = xrefs(c['name'])
        c['consumer_limit'] = 'Complete source block and exact name/pointer occurrences; effective selection, overrides and runtime behavior not established by this evidence.'
    levelpath = 'extracted/jam/global_common/levels.txt'
    assert read(levelpath) == read('extracted/disc/levels.txt')
    levelblocks = blocks(levelpath,read(levelpath),r'Level\s*\(\s*(?P<name>\w+)\s*\)\s*\{[^{}]*\}')
    level_by_name = {r['name']:r for r in levelblocks}
    selected_levels = {}
    waves = {}
    units = []
    missing = set()
    for slot in SLOTS:
        asset = key_at('asset',slot)
        title_key = key_at('formatted_title',slot)
        plain_key = key_at('plain_title',slot)
        title_suffix = title_key.removeprefix('IDS_').removesuffix('_TITLE')
        description = key_at('description',slot)
        ordinary = key_at('ordinary_instruction',slot)
        ninja = key_at('ninja_instruction',slot)
        ids = {}
        for label,key in [('formatted_title',title_key),('plain_title',plain_key),('ordinary_instruction',ordinary),('ninja_instruction',ninja),('description',description),('description_at_3',key_at('description_at_3',slot)),('description_at_4',key_at('description_at_4',slot)),('battle_description',key_at('battle_description',slot)),('lock',key_at('lock',slot))]:
            ids[label] = use(key)
            if key and key not in en:
                missing.add(key)
        champ = key_at('championship_description',slot//3) if slot <18 and slot%3==0 else None
        ids['championship_description'] = use(champ)
        if key_at('lock',slot):
            use(key_at('lock',slot)+'_S')
        level = level_by_name.get(asset)
        level_info = None
        if level:
            selected_levels[asset] = level
            wave_refs = []
            for field in level['active_fields_in_source_order']:
                if field['field'].startswith('AttackWaves'):
                    value = field['value']
                    path = 'extracted/jam/global_common/'+value
                    exists = value != 'none' and (ROOT/path).is_file()
                    wave_refs.append(dict(**field, path=path if value!='none' else None, file_present=exists,
                        selector_semantics='Numbered source field only. Its gameplay-mode/difficulty selection is not established; do not treat every numbered wave as the ordinary default.'))
                    if exists and path not in waves:
                        raw = read(path)
                        wf = span(path,raw)
                        wf['top_level_and_bucket_fields'] = []
                        for lm in re.finditer(r'[^\r\n]+',wf['text']):
                            active = lm[0].split('//',1)[0]
                            fm = re.fullmatch(r'\s*(\w+)\s*\(([^()]*)\)\s*',active)
                            if fm and fm[1] in WAVE_STATS:
                                wf['top_level_and_bucket_fields'].append(dict(field=fm[1],value=fm[2].strip(),byte_offset=lm.start(),raw_line=lm[0]))
                        waves[path] = wf
            level_info = dict(name=asset, source=levelpath, byte_offset=level['byte_offset'],
                             sha256=level['sha256'], wave_references=wave_refs,
                             fields=level['active_fields_in_source_order'])
        family = title_suffix.split('_')[0]
        config_family = {'DINOSAUR':'Dinosaur','TITANIC':'Titanic','SCIFI':'SciFi','ADVENTURE':'Adventure','FOREST':'Forest','KUNGFU':'KungFu','WAREHOUSE':'Warehouse'}.get(family)
        config_names = [c['name'] for c in configs if config_family and config_family in c['type']]
        threshold_check = None
        if ordinary and ordinary in en and '_CS' in ordinary:
            nums = re.findall(r'(\d+)[^!\\]*for ([35]) Stars',en[ordinary]['raw_value'])
            candidates = []
            for c in configs:
                if c['name'] not in config_names:
                    continue
                fields = {f['field']:f['value'] for f in c['active_fields_in_source_order']}
                if 'StarThree' in fields and 'StarFive' in fields:
                    pairs = {int(star):int(number) for number,star in nums}
                    candidates.append(dict(config=c['name'], StarThree=fields['StarThree'],StarFive=fields['StarFive'],
                        matches_source_instruction_3_and_5=fields['StarThree']==str(pairs.get(3)) and fields['StarFive']==str(pairs.get(5))))
            threshold_check = dict(source_pairs=[dict(stars=int(st),required=int(n)) for n,st in nums],templates=candidates,
                conclusion='Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector.')
        unit = dict(id='level-unit:'+title_suffix,slot=slot,numeric_coordinates=[slot//3,slot%3],
                    numeric_coordinate_limit='Raw observed indices, not invented game enum names.',asset=asset,
                    record_ids=ids,title_candidates=[draft_by_id[x] for x in [ids['formatted_title'],ids['plain_title']] if x in draft_by_id],
                    title_candidate_status='Existing parent-authored draft only; human approval and runtime fit remain unverified.',
                    exact_pointer_rows={k:tables[k][slot] for k in tables if k!='championship_description' and slot<len(tables[k])},
                    championship_pointer=tables['championship_description'][slot//3] if champ else None,
                    full_level_block_ref=level_info,configuration_block_names=config_names,
                    configuration_join_limit='Family is joined by source type/name, not proof each template is selected for this sublevel; inspect full raw blocks and keep Easy/Med/Hard/Bat distinct.',
                    closing_scene_threshold_comparison=threshold_check)
        units.append(unit)
    # Support source identities and protected terms without inventing translations.
    support_keys = [k for k in en if k.startswith(('LOCK_LEVEL_', 'LOCK_NC_TRAINING_', 'LOCK_TRAINING_', 'LOCK_COMBAT_', 'LOCK_OPTION_', 'LOCK_CHARACTER_'))]
    support_keys += [k for k in en if k.startswith('PLAYER_') or k.startswith('IDS_PLAYER_')]
    support_keys += [k for k in en if k.startswith(('LOCK_GAME_','IDS_INSTRUCT_COMBAT_'))]
    for k in support_keys:
        use(k)
    # Training nodes belong to progression context, not new instruction targets.
    progression = []
    for i in range(27):
        va = 0x35EEC8+i*60
        at = off(va,60)
        ds = struct.unpack_from('<15I',b,at)
        coordinate_slot = ds[0]*3+ds[1]
        node = dict(order=i,va=hex(va),file_offset=at,raw_hex=b[at:at+60].hex(),sha256=sha(b[at:at+60]),
                    raw_dwords=list(ds), numeric_coordinates=list(ds[:2]), specialized_flag=ds[13],
                    ordinary_unit_slot=coordinate_slot if not ds[13] else None)
        if ds[13]:
            node['specialized_fields']={label:pointer(va+off_) for label,off_ in [('title',8),('description',44),('lock',48)]}
            for pr in node['specialized_fields'].values():
                if pr['target']:
                    use(pr['target']['text'])
        progression.append(node)
    assert len(progression)==27 and len(units)==23
    assert {k for k in target_keys} == {r['target']['text'] for n in ['ordinary_instruction','ninja_instruction'] for r in tables[n] if r['target'] and r['target']['text'] in en}
    assert set(target_keys) <= used
    for name in ['ordinary_instruction','ninja_instruction','formatted_title','plain_title','description','lock','description_at_3','description_at_4']:
        for r in tables[name]:
            if r['target'] and r['target']['text'] and r['target']['text'] not in en:
                missing.add(r['target']['text'])
    # Include all present source records requested by joined pointers, no new rows for absent keys.
    allrecords = []
    for key in en:
        if key not in used:
            continue
        allrecords.append(dict(id='global_en:'+key,primary_target=key in target_keys,
            source_record=record('en',key),same_disc_comparison={l:record(l,key) for l in ('fr','de')},
            xbe_exact_key_evidence=xrefs(key)))
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    disassembly = []
    for label,start,end in RANGES:
        at = off(start,end-start)
        raw = b[at:at+end-start]
        insns = list(md.disasm(raw,start))
        assert sum(i.size for i in insns) == len(raw), label
        disassembly.append(dict(id=label,source='extracted/disc/default.xbe',va_start=hex(start),
            va_end_exclusive=hex(end),file_offset=at,byte_size=len(raw),sha256=sha(raw),raw_hex=raw.hex(),
            instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in insns]))
    screens=[]
    for path in ['extracted/jam/front_end_en/storydetails.fes','extracted/jam/front_end_en/battlelevel.fes',
        'extracted/jam/front_end_en/battlelevelinitial.fes','extracted/jam/front_end_en/champlevel.fes',
        'extracted/jam/global_en/storyinitial.fes','extracted/jam/global_en/battleinstructions.fes',
        'extracted/jam/global_en/champinstructions.fes','extracted/jam/global_en/pausestoryinst.fes',
        'extracted/jam/global_en/pausebattleinst.fes','extracted/jam/global_en/pausechampinst.fes']:
        screens.append(span(path,read(path)))
    record_by_id={r['id']:r for r in allrecords}
    for unit in units:
        unit['full_functional_english_context']=[dict(role=role,**record_by_id[rid]['source_record'])
            for role,rid in unit['record_ids'].items() if rid]
    discrepancies = [
        dict(id='closing_difficulty_thresholds',scope='All six closing-scene units',finding='The text 3/5-star pairs match every Hard template. Easy/Med contain different pairs. No runtime selection has been inferred.',status='source differences preserved; selector unresolved'),
        dict(id='warehouse_asset_names',scope='WAREHOUSE_MAIN / WAREHOUSE_DELETED',finding='Exact title tables pair WAREHOUSE_MAIN with dojo_deleted_scene and WAREHOUSE_DELETED with warehouse. Do not swap display names to match folders.',status='exact pointer evidence'),
        dict(id='warehouse_gate_distinction',scope='WAREHOUSE_MAIN / WAREHOUSE_DELETED',finding='Main instructions require 4 Stars to pass, but LOCK_LEVEL_7_DELETED and MAIN_DESC_4 require 5 Stars to unlock the final scene. The final NC instruction requires 5 Stars to complete Ninja Challenge. These are different gates.',status='exact source semantics'),
        dict(id='missing_keys',scope='XBE instruction/title/description/lock tables',finding='Missing named keys, empty C strings, null pointers and present canonical records are distinct. No absent record was synthesized.',status='see missing_table_source_keys and pointer tables'),
        dict(id='forest_protect_attack',scope='FOREST_CS',finding='Description says protect the princess from invincible Ninja. The instruction uses the princess as a thrown object to knock Ninjas off the platform. Preserve protection objective, thrown princess and knock-off mechanic; do not rewrite as defeating the princess or normally damaging invincible foes.',status='full source unit'),
        dict(id='adventure_traps',scope='ADVENTURE_DS',finding='Mouths of Doom and floor buttons are level traps. Co-stars in ordinary instructions become Ninjas in NC. Floor buttons are not controller buttons. Burning pots are projectiles and the NC hint locates them inside the mouths.',status='full source unit'),
        dict(id='rescue_and_capture_roles',scope='TITANIC_CS / KUNGFU_CS / SCIFI_CS / FOREST_MF',finding='Drowning actors and falling stuntmen are rescue victims; the seal and falling large objects are hazards. Alien experiments are captured and tossed into a crate. The kidnapped princess is rescued from Flying Ninjas. These objectives must not become attack targets.',status='full source unit'),
        dict(id='physical_words_vs_action_tokens',scope='All instruction targets',finding='Literal Directional Pad, Left thumbstick, all buttons and floor buttons are source words. Backslash action tokens denote actions, not fixed physical buttons. Ordinary KUNGFU_DS and FOREST_DS spell action names without tokens; preserve that distinction.',status='pinned escape policy and source strings'),
        dict(id='named_boss_and_mode_rules',scope='Main-feature NC instructions',finding='Boss names appear in NC text: Xui Tan Sour, Ninja Fu Hiya, Master Sho-Yu, Chop & Styx, Monkey and Lucy Cannon. Ordinary instructions omit these pass clauses. KUNGFU_MF alone explicitly states the two-star penalty for not defeating Xui and five lives plus award extra lives; do not copy that penalty to all units.',status='exact source; gameplay implementation of penalty not traced'),
        dict(id='battle_champ_rule_composition',scope='Battle and championship contexts',finding='The instruction consumer composes an independently selected combat-rule string with the ordinary level instruction. Those rule texts are included as support. A level instruction is not proof of the active kill/lives/time/team rule.',status='bounded code; numeric mode enums not named'),
        dict(id='title_spelling_discrepancy',scope='SCIFI_DS progression',finding='Title uses Close Encounter of the Worst Kind; LOCK_GAME_CHAMPIONSHIP uses Close Encounters Of The Worst Kind. The source discrepancy is retained.',status='exact source')]
    description_keys={rid.split(':',1)[1] for unit in units for role,rid in unit['record_ids'].items() if 'description' in role and rid}
    summary=dict(functional_units=len(units),instruction_records=len(target_keys),ordinary_instructions=sum(k.startswith('IDS_INSTRUCT_LEVEL_') for k in target_keys),
        ninja_instructions=sum(k.startswith('IDS_INSTRUCT_NC_') for k in target_keys),description_records=len(description_keys),
        title_candidate_records=sum(len(u['title_candidates']) for u in units),records_with_full_EN_FR_DE=len(allrecords),
        source_empty_value_records=sum(r['source_record']['empty_value'] for r in allrecords),
        pointer_empty_cstrings=sum(r['pointer_state']=='empty_cstring' for t in tables.values() for r in t),
        missing_named_keys=len(missing),level_blocks=len(selected_levels),configuration_blocks=len(configs),wave_files=len(waves),progression_nodes=len(progression),
        canonical_roundtrip_records=1115,translation_written=False,runtime_operations=False)
    result=dict(schema_version=1,audit_id=NAME,date='2026-11-07',purpose='Evidence-only complete functional context; no new Korean prose, approval, merge, build or runtime claim.',
        summary=summary,source_identity=dict(iso_relative_path=local['source_image'],iso_size=iso.stat().st_size,
            iso_sha256_prior_verified=profile['source']['sha256'],iso_rehashed_this_run=False,
            iso_verification_limit='Prior full ISO hash is pinned; this run verifies exact objects.txt extent hash and ISO size, not the entire image.',
            objects_member_inventory=member,objects_member_sha256=sha(objects),xbe_sha256=sha(b)),
        primary_instruction_ids=['global_en:'+k for k in target_keys],primary_description_ids=['global_en:'+k for k in en if k in description_keys],
        functional_units=units,records=allrecords,pointer_tables=tables,missing_table_source_keys=sorted(missing),
        source_progression_order=progression,level_blocks=list(selected_levels.values()),configuration_blocks=configs,wave_files=list(waves.values()),screens=screens,
        consumer_findings=[
            'Ordinary instruction table 0x35FD90 and NC table 0x35FE30 each preserve 40 slots including empty C strings and null sentinel. NC shares the six ordinary closing keys. The two index inputs are combined as 3*first+second.',
            'At 0x1405F0..0x140603 the NC-family branch selects from 0x35FE30; at 0x1402FD..0x14031E and 0x1403C8..0x1403EF the ordinary-family paths select 0x35FD90. Dispatch mode values are not assigned guessed enum names.',
            '0x140280 passes the selected key to factory 0x137FD0 with context 4 and a slot-specific style. Instruction dispatch initializes style fields to numeric 25,25,24,23 when pause flag is false. Dimensions/capacity are not established.',
            'The 27 source list nodes at 0x35EEC8 are copied in 60-byte steps until 0x35F51C. Four specialized training nodes retain their own exact title/description/lock keys; the remaining 23 nodes match the functional units.',
            'When the value returned by 0x160BF0 equals 3, list construction uses description table 0x35ED88; when 4 it uses 0x35EE28; otherwise it calls a virtual description method. Source strings explicitly associate these descriptions with unlock advice.',
            'Description methods 0x1620C0 and 0x163FE0 select ordinary and BAT descriptions using 3*first+second. Championship descriptions form a distinct 13-slot table; only its six named source keys are joined, without forcing a 40-slot layout.',
            'Combat-rule table 0x35FED0 is selected separately using state(+0x14)+2*state(+0x24) before a level instruction is displayed. Supporting full rule strings preserve score, kills, lives, teams and training distinctions.',
            'objects.txt template names and XBE exact pointer occurrences are recorded, but this bounded pass does not prove which Easy/Med/Hard/Bat template wins at runtime. Numbered AttackWaves fields likewise remain source references, not inferred mode enums.'
        ],token_policy_source=dict(path='work/analysis/inf_escape_policy_001.json',sha256=sha(read('work/analysis/inf_escape_policy_001.json')),
            action_index_map=token_policy['action_index_map'],policy=token_policy['policy']),
        discrepancies_and_meaning_risks=discrepancies,bounded_disassembly=disassembly,
        decoder=dict(name='capstone',version=capstone.__version__,architecture='x86',mode=32),
        limits=['No UI, emulator, process/window inspection, input, build, ISO/font modification or runtime action occurred.',
            'Full instruction and description units are present, but no new Korean wording is supplied or approved.',
            'Source threshold values are not silent fixes. Runtime selection, score-to-star computation, penalty implementation, wave dispatch and effective overrides remain bounded unknowns.',
            'All current title candidates retain their prior draft status; source English remains authoritative evidence, with FR/DE comparisons as same-disc supporting evidence.',
            'No layout capacity or Hangul rendering/fit claim follows from static source or disassembly evidence.',
            'Raw source-disc objects.txt contains CR CR LF; original bytes and byte offsets are retained without newline normalization.'],
        input_sha256={path:sha(raw) for path,raw in sorted(inputs.items())},
        preservation=dict(source_and_existing_inputs_unchanged=True,output_allowlist=['work/analysis/'+NAME+'.json','docs/'+NAME+'.md']))
    for path,raw in inputs.items():
        assert (ROOT/path).read_bytes()==raw, 'Input changed during audit: '+path
    return result


def render(data):
    lines=['# Level instruction context 001','',
        'Evidence only. No Korean prose was drafted. No canonical source/translation ledger, old report, README/STATUS, ISO or font was changed. No UI or runtime operation was performed.','',
        '## Coverage','',json.dumps(data['summary'],ensure_ascii=False,indent=2),'',
        'All 37 instruction records form 23 complete level units with source titles, the existing title drafts, ordinary/BAT/CHAMP descriptions, 3-/4-star description variants and exact lock keys. Missing keys are not invented; empty C strings and nulls remain explicit in JSON.','',
        '## Important findings','']
    for d in data['discrepancies_and_meaning_risks']:
        lines+=['- '+d['id']+': '+d['finding']]
    lines+=['','## Static consumers','']+['- '+x for x in data['consumer_findings']]
    lines+=['','## Reproduce','',
        '`python workspace/scripts/analyze_level_instruction_context_001.py --verify` re-derives both artifacts and requires byte equality. Default audits without writing. `--write` only creates new files or accepts identical files; it refuses different existing content.','',
        'The script checks all 1,115 English records against original UTF-16LE bytes, source pins, XBE pointers, complete source blocks and disassembly coverage. ISO verification is explicitly bounded to size and the guarded objects.txt extent; the previous full-image hash is not represented as freshly computed.','',
        'Objects extent: offset 388517888, size 298937, SHA-256 '+OBJECT_SHA+'.',
        'XBE SHA-256: '+XBE_SHA+'.','',
        '## Full logical units','']
    byid={r['id']:r for r in data['records']}
    for u in data['functional_units']:
        lines += ['### '+u['id'],'',f"- Source table slot {u['slot']}; numeric coordinates {u['numeric_coordinates']}; asset `{u['asset']}`."]
        for c in u['title_candidates']:
            lines+=['- Existing draft '+c['id']+': '+c['draft_text']]
        lines+=['']
        for role,rid in u['record_ids'].items():
            if rid:
                r=byid[rid]['source_record']
                lines += ['**'+role+' · '+r['key']+'**','',r['raw_value'] or '[PRESENT EMPTY SOURCE VALUE]','']
                if role=='lock' and rid+'_S' in byid:
                    rr=byid[rid+'_S']['source_record']
                    lines += ['**unlock success text · '+rr['key']+'**','',rr['raw_value'],'']
            elif role in ['ordinary_instruction','ninja_instruction','battle_description','championship_description']:
                lines+=['- '+role+': no named source record at this pointer/role.']
        lv=u['full_level_block_ref']
        if lv:
            vals={f['field']:f['value'] for f in lv['fields']}
            lines+=['','Source level configuration: '+', '.join(k+'='+vals[k] for k in ['LevelTime','TimerTime','ActivationTime','SuddenDeathTime'] if k in vals)+'.']
            lines+=['Wave references (selector semantics unproved): '+', '.join(r['field']+'='+r['value'] for r in lv['wave_references'])+'.']
        if u['closing_scene_threshold_comparison']:
            lines+=['','Closing source/template thresholds:']
            for c in u['closing_scene_threshold_comparison']['templates']:
                lines+=['- '+c['config']+': 3 Stars='+c['StarThree']+', 5 Stars='+c['StarFive']+'; matches instruction='+str(c['matches_source_instruction_3_and_5'])+'.']
        lines+=['','Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.','']
    lines+=['## Source progression order','']
    slots={u['slot']:u for u in data['functional_units']}
    for node in data['source_progression_order']:
        if node['specialized_flag']:
            label=node['specialized_fields']['title']['target']['text']
        else:
            label=slots[node['ordinary_unit_slot']]['id']
        lines.append(str(node['order']+1)+'. '+label)
    lines+=['','## Missing named table keys','']+['- '+k for k in data['missing_table_source_keys']]
    lines+=['','## Boundaries and unknowns','']+['- '+x for x in data['limits']]
    lines+=['','Full byte coordinates, line hashes, raw UTF-16LE bytes, input hashes, pointer rows and bounded instructions are in `work/analysis/level_instruction_context_001.json`.','']
    return '\n'.join(lines)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true')
    ap.add_argument('--verify',action='store_true')
    args=ap.parse_args()
    assert not (args.write and args.verify)
    data=build()
    outputs={ROOT/'work/analysis'/f'{NAME}.json':(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),
             ROOT/'docs'/f'{NAME}.md':render(data).encode('utf-8')}
    if args.write or args.verify:
        for path,raw in outputs.items():
            if path.exists():
                assert path.read_bytes()==raw,'Refusing different existing output: '+str(path)
            else:
                assert args.write,'Missing output: '+str(path)
        for path,raw in outputs.items():
            if not path.exists():
                with path.open('xb') as f:
                    f.write(raw)
            assert path.read_bytes()==raw
    print(json.dumps(dict(summary=data['summary'],verified=args.verify,written=args.write,
        outputs={str(p.relative_to(ROOT)):dict(bytes=len(v),sha256=sha(v)) for p,v in outputs.items()}),indent=2))


if __name__=='__main__':
    main()
