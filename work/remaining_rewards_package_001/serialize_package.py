"""Exact parent-authored remaining reward93 review serialization, file-only.
No prose generation/transformation, source writes, game outputs or runtime claims.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re, struct
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = 'work/remaining_rewards_package_001'
SELF = PACKAGE + '/serialize_package.py'
TEST = PACKAGE + '/test_package.py'
FREEZE = PACKAGE + '/frozen_code.json'
AUTH = 'workspace/text/translation/remaining_rewards_authored_002.json'
OLD_AUTH = 'workspace/text/translation/remaining_rewards_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CONTEXT = 'work/remaining_reward_context_001/context.json'
CONTEXT_VERIFY = 'work/remaining_reward_context_001/verification.json'
CATALOG = 'workspace/text/reports/draft_worklist_014.json'
PENDING = 'workspace/text/translation/settings_control_authored_003.json'
FALSE_FLAGS = dict(human_approval=False, human_approved=False, wording_approved=False,
    layout_approved=False, presentation_approved=False, independent_review_completed=False,
    selected_for_build=False, selected_for_product_build=False,
    selected_for_development_build=False, selected_for_release_build=False,
    distribution_eligible=False, runtime_verified=False,
    glyph_coverage_verified=False, layout_verified=False)
LINE = re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', re.DOTALL)
PINS = {'workspace/text/translation/remaining_rewards_authored_002.json': '5c65ea6a29adf7c62ac6a0dc649044334b5ddea797f9786ecf21bc12c54bafef', 'extracted/disc/default.xbe': 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635', 'extracted/jam/front_end_de/unlockgeneric.fes': '5a1e91ce7bc4c3e52b6b42a63c5d9b87ae65cc0a309657e386fe7c9de378b2bb', 'extracted/jam/front_end_en/battlelevel.fes': 'f04cfb9564b307ca656b5607457d0a35c94991dafcd5db560482494bdb77c39e', 'extracted/jam/front_end_en/battlelevelinitial.fes': '9276efab800901816a727125411fefeae4385c2b8be754ec29d6af5834c69bea', 'extracted/jam/front_end_en/champlevel.fes': '85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61', 'extracted/jam/front_end_en/gameoptions.fes': '75e92df6209e3b2909fdf5acdfd9dac51566c4180aa4b64a5133ed3428f04d5c', 'extracted/jam/front_end_en/storydetails.fes': '46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2', 'extracted/jam/front_end_en/unlockgeneric.fes': '5a1e91ce7bc4c3e52b6b42a63c5d9b87ae65cc0a309657e386fe7c9de378b2bb', 'extracted/jam/front_end_en/varietycharacter.fes': '86673d36d467fdbafd15f71b39b3e3d0fcd372377bdd4ef93deb5f0c9c4c58dd', 'extracted/jam/front_end_en/varietylevel.fes': '5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a', 'extracted/jam/front_end_fr/unlockgeneric.fes': '5a1e91ce7bc4c3e52b6b42a63c5d9b87ae65cc0a309657e386fe7c9de378b2bb', 'extracted/jam/global_common/adventure_deleted_scene_waves.txt': 'f4ab44abcec2ec2fd9db81039a52cefd0da243e8e4c641e2afc24f3c9b770698', 'extracted/jam/global_common/adventure_waves.txt': '1df98eb6b50406e929b0ad33de0954e4605b0696487e2a967fed29e90752c11f', 'extracted/jam/global_common/adventure_waves1.txt': 'a2cb22e130ed78d338df4596f86825a79d2e636ad16bb92d1b0e2bfad9720d9b', 'extracted/jam/global_common/dinosaur_deleted_scene_waves.txt': '7c48c997b5537b2d50d65f88a4812cb3e736cbb2b167e8785fbcde7021fda8aa', 'extracted/jam/global_common/dinosaur_waves.txt': 'efdd5aa3ef9a2208da1a2aafdc7d39be1c58e19623634f6df1dba43180aa5e98', 'extracted/jam/global_common/dinosaur_waves1.txt': '7f5022456d3e6e21a5c0a75a7d3aa9087e7c1e44e40cef1e57633cd6769e189a', 'extracted/jam/global_common/dojo_deleted_scene_waves.txt': 'a0eaf8f6b4720f3619a43c72a2ec1341c4b9b1922b58175fe28724e9db46d4ff', 'extracted/jam/global_common/dojo_deleted_scene_waves1.txt': '890ec1a9a24a03ec3f6abcb864c8e2d18fa4697000383952b2351ee8fd9d9270', 'extracted/jam/global_common/dojo_deleted_scene_waves2.txt': 'bcb48d4b696b65f4b1026b8a6afef170f0625acdc650b2fd7c849f8b2939bb1b', 'extracted/jam/global_common/dojo_deleted_scene_waves3.txt': 'b1f413a980bfe8fb85bbac35b06f301653f1ecedff7337be223ef1582a8d67e7', 'extracted/jam/global_common/forest_deleted_scene_waves.txt': '105552c16a47ffc8e20703ae09b70a0a1eeed5e66262683933055c412575d5eb', 'extracted/jam/global_common/forest_deleted_scene_waves1.txt': 'b044ab4d45a703842b9c3b31bf0c4360b1b8f4d7125b271717730633e5d37039', 'extracted/jam/global_common/forest_waves.txt': 'dea9bc12dc9b45b07e5140b733de58c4e119c9b747851314dc34b1f84c1479b1', 'extracted/jam/global_common/forest_waves1.txt': '693ff798236997d523a045be38a12fe80a4ee8dd39d16a582a4fefd725a3962e', 'extracted/jam/global_common/forest_waves2.txt': 'f515fc0b385f51c9683375d8728f789d5fc36183527e95f259a5cc953e0765b8', 'extracted/jam/global_common/forest_waves3.txt': '6a20601d343c186deaf372b4ea5e75d6ce15a8c67f55dddb30052c8bac938095', 'extracted/jam/global_common/kungfu_deleted_scene_waves.txt': 'cde0afc360b6315bae1e7400b85ba6c6274c7cbcdf240ed42cf0d2f5d4b48d36', 'extracted/jam/global_common/kungfu_waves.txt': '196e089184a7acc994bb18e720d24dbffe18c67b6e7cce9479ae14e5c49965c9', 'extracted/jam/global_common/kungfu_waves1.txt': '560511d310dd1833eb32976941d48b9effe01d86f9d8e96106a8cd62b39b9728', 'extracted/jam/global_common/levels.txt': '037bf51038649cd4b70a16a5fe65b5acfb5f0ee12312b251c8e44480f889dd91', 'extracted/jam/global_common/mystic_waves.txt': '5d6109e3024285bcb6ce9f3fce97b47b3c4e5c4957dfe98a9a536a1c938e282c', 'extracted/jam/global_common/mystic_waves2.txt': 'e2b5e9f97100e88d17748ff47cdd1be71e91d40a207b1dc5e218a29bfdbb0db2', 'extracted/jam/global_common/scifi_deleted_scene_waves.txt': '6a086d099212b273932685af3b74bc8370c9f32a5b63f54726cf2b637a1d5cd8', 'extracted/jam/global_common/scifi_deleted_scene_waves1.txt': 'db0771e1ec03e3e4334c210ea58bf610bd2516c0cd4ae9290ab3e9ab7f0a2de6', 'extracted/jam/global_common/scifi_deleted_scene_waves2.txt': '1cb9751f93c16127af9fa4916968eb20b69d61e5986fcfa44b54ab26a425ed20', 'extracted/jam/global_common/scifi_waves.txt': '61f8e5b83262eaa9cc083a533e126309c4691ca652370fb052ff3ca4915f77d7', 'extracted/jam/global_common/tit_deleted_scene_waves1.txt': '57708d277efb6954802098a1eef5a81b1e313f9422f0f7496acbd4a883998084', 'extracted/jam/global_common/titanic_deleted_scene_waves.txt': '6d64b2068953297bbd46d2c65130080e5e12d59b0cc560739cd63b4e7afdb947', 'extracted/jam/global_common/titanic_waves.txt': '8652f89c708956ee0d39a51984ede4bfed4daf66244a000bf557b772fa6e02ba', 'extracted/jam/global_common/titanic_waves1.txt': 'ffb53c74a6bcdec3fef31bf3de731f803876cc48cca73f1cf049fc46e7579ce0', 'extracted/jam/global_common/variety.txt': '49ea89230f56d4354c65124c293266d407029f93ed1123993db1600ea6740acb', 'extracted/jam/global_common/warehouse_waves.txt': '66b75af189ebaadaba2b46257063ebc7c1dfaac4c3d18279046349f31ea2a3d4', 'extracted/jam/global_common/warehouse_waves1.txt': '48d0f345b3dad4c74f6c296d76803c805d99a249e4c98db108e7c663521785e6', 'extracted/jam/global_common/warehouse_waves2.txt': 'b361571e46e29d88af19eb24fd28647a7a5f3809f43b8a7774903fb03e6e2043', 'extracted/jam/global_de/fontstyle.txt': 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490', 'extracted/jam/global_de/strings.inf': '34f16642829790f0bd6a08294bef014116d627655788858c652227c195925033', 'extracted/jam/global_en/battleinstructions.fes': 'f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613', 'extracted/jam/global_en/champinstructions.fes': '943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90', 'extracted/jam/global_en/fontstyle.txt': 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490', 'extracted/jam/global_en/pausebattleinst.fes': '06607a56f093ca60139a0ca42464ce9960298490a79f4029603b3a43cfd7cbe8', 'extracted/jam/global_en/pausechampinst.fes': 'a35335e90f3cc2f0ce90d6a2ce63323e39502bff864505af8a205187541468d6', 'extracted/jam/global_en/pausestoryinst.fes': '13bf878334c21f85bc47c586edab786cf03ac88cb19ac271d188a1e0fd0ad539', 'extracted/jam/global_en/pausevarietyinst.fes': 'fb02ba8bf0ef4acc15e6a739ab4f41f1d3017a935fd99a4d3df797b38b1f1434', 'extracted/jam/global_en/storyinitial.fes': '342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a', 'extracted/jam/global_en/strings.inf': '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441', 'extracted/jam/global_en/varietyinitial.fes': 'b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e', 'extracted/jam/global_fr/fontstyle.txt': 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490', 'extracted/jam/global_fr/strings.inf': '8ddba944500a94b2b8969a2b2af7e101a0114e5b5b0f39b1491a0b4ad14ed41d', 'work/analysis/inf_escape_policy_001.json': '6be3569cd547fc030ca3a3fa560e4ca6b954bd79ccd06a206067a629aefc1efa', 'work/analysis/level_instruction_context_001.json': '21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6', 'work/analysis/miniseries_context_001.json': 'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012', 'work/epilogue_reward_context_001/consumer_trace/consumer_evidence_v002.json': 'cd44d88e4967c782e02665d539e1a266d66355580b6ac270da145b7dab786397', 'work/epilogue_reward_context_001/consumer_trace/nc_success_font_reference.json': '397c32fc38566e443cc1a9d1464f77c6f05d886c3d897c71403eab7b3cd2d845', 'work/epilogue_reward_context_001/consumer_trace/nc_success_unlock_registration_adjunct.json': '00f6ec1f5e9ceeada8a3beeff4ce00391ec5ddbb80f6f21b150ed34d842bca39', 'work/epilogue_rewards_package_001/draft.json': '642936f45549648dd8c1f7661014e0f45041ab3af06d8be28b65ee6c1eaa9c63', 'work/remaining_reward_context_001/build_context.py': 'c0b677f18607555ff79ccbbdea09b1a9bbd8c25f3326f85ab196f56f314c1ac7', 'work/remaining_reward_context_001/context.json': '7447a7dd26ecaf8542e20b4b8b03e9670827e9f0a6f5000f9683a594fbca8d7b', 'work/remaining_reward_context_001/context.md': '19a3dc6b80d0024a165d11e24f85078f270bb9b3d30b8ac025e9be200685f0cc', 'work/remaining_reward_context_001/predicate_trace/condition_summary.json': 'a5a4f9a3bc5da811e9d481bdef0922ac400ce5c7de0215e28aca19755d9911da', 'work/remaining_reward_context_001/predicate_trace/generate.py': '60ef87dda9da6e35639d4f18b7cff037ff32ecd50d83cd8e746c6da7b4e0fce1', 'work/remaining_reward_context_001/predicate_trace/generate_training_supplement.py': '8afefdafedca03bcc5c2510c2da844bb735f51077e2ddc9385c54e0c11f71df0', 'work/remaining_reward_context_001/predicate_trace/predicate_evidence.json': '1f9eb4ecb1343a1b9e0553e768742bad09658dc38e6e541ce4f4cbb4ff0f82b6', 'work/remaining_reward_context_001/predicate_trace/report.md': '46174f92283d7d80fdef438418e660c93dbe845a944af75fc14ae33b2a446dc0', 'work/remaining_reward_context_001/predicate_trace/test_conditions.py': '5b0d372d47e85bdf19360c0d42e0ba9225c418f65c6fbc61e35bdc6b4665e917', 'work/remaining_reward_context_001/predicate_trace/training_supplement.json': '9468616dd7065e13cb9a36219cf38e7a49cff40d5e2159ed0bff26b5ff050cd9', 'work/remaining_reward_context_001/predicate_trace/training_supplement.md': '19addc6ee481d9186b59591d19d438c088c3f16df68cb15e79432f8f802875ad', 'work/remaining_reward_context_001/source_guards.json': 'ef124762f6457ce68c04bc33b6d858a4bec5412363b5f3e5924fce1a1c9675eb', 'work/remaining_reward_context_001/test_context.py': '12549b812b23c0c5f9e30b88343cd6214975473ec0654d389bda035bdfc46402', 'work/remaining_reward_context_001/verification.json': 'de0f33d0265dce0e876493176c6887d0471aaa383187d2151de9914069ce07c6', 'work/remaining_reward_context_001/verify_package.py': 'c93f8559f887d6e394f462d3eee73eccc8481a8f80dcbde2dd6df1445949a1a1', 'work/training_lessons_package_001/draft.json': '7994020bf415a2b2f0e9b94ae8403654ca53031a681f203fce4ee37c19fccb12', 'workspace/scripts/draft_checkpoint_006.py': '77835b7106eca71a85c534089dddb176f367a9744532ba691118093a7e21eba5', 'workspace/text/reports/draft_worklist_014.json': 'e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4', 'workspace/text/source/global_en_strings.json': '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149', 'workspace/text/translation/character_names_draft_002.json': '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764', 'workspace/text/translation/compact_ui_draft_001.json': '8443abc72f09ccaf51c75343818adc3632bfb6671d3cedc1f6e2a572443979a6', 'workspace/text/translation/ko_strings.json': 'd6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24', 'workspace/text/translation/level_kungfu_studio_survival_descriptions_draft_001.json': 'e20382466caf352af3be3b484c28bf79af58e51713c3b95dfa4350844df76ebf', 'workspace/text/translation/level_kungfu_studio_survival_instructions_draft_001.json': '2f23af9610e6b1c4e8c03ad9357cd834b5e12511485edf5404a30ae4b2cb3a69', 'workspace/text/translation/level_scifi_tomb_forest_descriptions_draft_001.json': '2b5d57d857f9c5f2d8957933a2e0bc94f8686cac70bc8149bd806a15a61eb708', 'workspace/text/translation/level_scifi_tomb_forest_instructions_draft_001.json': 'e5f8c5f6a6ea48790bab718444ce044c34b23fd84786e44b13a10326380ff626', 'workspace/text/translation/level_titanic_dino_descriptions_draft_001.json': '1837b06327a23c15cf3949eafcb309e33bbcc771c9704fc41e04d5bf6b192538', 'workspace/text/translation/level_titanic_dino_instructions_draft_001.json': 'e82bb63bfe018d687eb93a417f93803812ec9c9fb4ce800a663c7ebefbead631', 'workspace/text/translation/level_titles_draft_001.json': '300030f79995c779fefa58ca1b268ce02e44be83439be9fb6cb6b88f9b2ad918', 'workspace/text/translation/miniseries_candi_lucy_monkey_instructions_draft_002.json': 'c0f6a5b24e16f4fc89a5bef46a430830e2752e5425b3df52d216347aebb63dc7', 'workspace/text/translation/miniseries_captain_xui_shao_instructions_draft_001.json': 'ec485e30483cc2580a90a93599d0b0dbfe23e2ecb3b30708c46043d11883731a', 'workspace/text/translation/miniseries_lam_instructions_draft_001.json': 'ddb4922bc7a7268a2255f407106d52c31e65557e385392eb44127026e4345cf3', 'workspace/text/translation/miniseries_ninja_chop_instructions_draft_002.json': 'b5c1509ec66873560e97f647b1ad130654f9d16ecf53b62d934b717864e6f868', 'workspace/text/translation/miniseries_titles_draft_002.json': '9111a779c65b754dbb1ffe4d4d0f81f7d44a3bb5d830bd1b8afcf078b8f4589b', 'workspace/text/translation/reference_consistency_candidates_001.json': 'a5ca04cc5cc47026a8a90203aba79c752957ad7a269e46d8b04392fc6e455283', 'workspace/text/translation/remaining_rewards_authored_001.json': 'cdb1ee1efb3af1cc5af2aa6b35f07f24e4a2811e4a3f4f383c0009091d894c49', 'workspace/text/translation/settings_control_authored_003.json': '78ef5a098a9efbc5417fee37bcd3c5be2b2d7f1b4f8e1317c57ce957e8fe7092', 'workspace/text/translation/ui_battle_flow_draft_001.json': '497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3', 'workspace/text/translation/ui_settings_draft_001.json': '8fc43be0376999e912981dee9a8dcd95e9f0193ab1d0ff53be537b7af7868798', 'workspace/text/translation/ui_title_menu_draft_001.json': '7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f'}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON property: ' + key)
        result[key] = value
    return result

def strict(raw):
    def invalid(value):
        raise ValueError('Non-finite JSON value: ' + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)

def parse_inf(raw):
    require(raw[:2] == b'\xff\xfe', 'INF BOM differs')
    lines = raw[2:].decode('utf-16le').splitlines(keepends=True)
    require(lines and lines[0] == '[strings]\r\n', 'INF header differs')
    rows = []
    pos = 2 + len(lines[0].encode('utf-16le'))
    seen = set()
    for line in lines[1:]:
        match = LINE.fullmatch(line)
        require(match is not None, 'Unparseable physical record')
        key = match['key']
        require(key not in seen, 'Duplicate physical key')
        seen.add(key)
        size = len(line.encode('utf-16le'))
        rows.append(dict(key=key, prefix=match['prefix'], raw_value=match['value'], suffix=match['suffix'],
            line_offset=pos, line_size=size, raw_line_hex=raw[pos:pos + size].hex()))
        pos += size
    require(pos == len(raw), 'Unparsed source suffix')
    return rows

def validate_baseline(base, raw):
    require(base['source_sha256'] == sha(raw), 'Baseline source SHA differs')
    rows, parsed = base['records'], parse_inf(raw)
    require(base['record_count'] == len(rows) == len(parsed) == 1115, 'Full 1115-row denominator differs')
    seen = set()
    for row, actual in zip(rows, parsed):
        require(row['id'] == 'global_en:' + actual['key'] and row['id'] not in seen,
                'Baseline identity/order/duplicate differs')
        seen.add(row['id'])
        require(all(row[key] == value for key, value in actual.items()), 'Baseline raw/prose/framing differs')
    return rows

def recompose(raw, rows, proposals):
    require(not set(proposals) - {r['id'] for r in rows}, 'Unknown proposal ID')
    result, pos = bytearray(), 0
    for row in rows:
        start, end = row['line_offset'], row['line_offset'] + row['line_size']
        require(pos <= start <= end <= len(raw), 'Overlapping/out-of-range source spans')
        require(raw[start:end].hex() == row['raw_line_hex'], 'Source raw span differs')
        result.extend(raw[pos:start])
        if row['id'] in proposals:
            check_text(row['raw_value'], proposals[row['id']])
            result.extend((row['prefix'] + proposals[row['id']] + row['suffix']).encode('utf-16le'))
        else:
            result.extend(raw[start:end])
        pos = end
    result.extend(raw[pos:])
    return bytes(result)

def verify_reparse(raw, rows, proposals):
    parsed = parse_inf(raw)
    require(len(parsed) == len(rows) == 1115, 'Candidate denominator differs')
    untouched = 0
    for row, actual in zip(rows, parsed):
        for key in ('key', 'prefix', 'suffix'):
            require(row[key] == actual[key], 'Candidate identity/order/framing differs')
        require(actual['raw_value'] == proposals.get(row['id'], row['raw_value']), 'Candidate prose differs')
        if row['id'] not in proposals:
            require(row['raw_line_hex'] == actual['raw_line_hex'], 'Untouched source record changed')
            untouched += 1
    return untouched

def check_existing(outputs):
    for path, raw in outputs.items():
        require(path.read_bytes() == raw, 'Regeneration differs: ' + str(path))


def freeze_code(root=ROOT):
    path = root / FREEZE
    require(not path.exists(), 'Refusing existing code freeze')
    require(not any((root / PACKAGE / name).exists() for name in ('draft.json', 'context.json', 'README.md', 'verification.json')),
            'Outputs already exist before freeze')
    for name, pin in PINS.items():
        require(sha((root / name).read_bytes()) == pin, 'Pinned input changed before freeze: ' + name)
    payload = encoded(dict(schema_version=1, purpose='Freeze code and all input pins before outputs',
        files={q: sha((root / q).read_bytes()) for q in (SELF, TEST)},
        input_pins_sha256=sha(encoded(PINS)), **FALSE_FLAGS))
    with path.open('xb') as handle:
        handle.write(payload)
    require(path.read_bytes() == payload, 'Code freeze readback differs')
    return sha(payload)


def structural(value):
    parts = value.split('\\n')
    return dict(literal_controls=re.findall(r'\\.|<[^>]*>', value),
        segment_controls=[re.findall(r'\\.|<[^>]*>', s) for s in parts],
        decimal_sequence=re.findall(r'\d+(?:\.\d+)?', value),
        segment_numbers=[re.findall(r'\d+(?:\.\d+)?', s) for s in parts],
        ascii_quotes=value.count('"'), segment_quotes=[s.count('"') for s in parts],
        logical_segments=len(parts), empty_segment_indices=[i for i,s in enumerate(parts) if s == ''],
        terminal_empty_segment=parts[-1] == '',
        segment_leading_spaces=[len(s)-len(s.lstrip(' ')) for s in parts],
        segment_trailing_spaces=[len(s)-len(s.rstrip(' ')) for s in parts],
        segment_nbsp_counts=[s.count('\xa0') for s in parts])


def check_text(source, target):
    require(isinstance(target, str) and bool(target), 'Nonempty exact authored string required')
    target.encode('utf-16le')
    require(not any(ord(c)<32 or c in '\u0085\u2028\u2029' for c in target), 'Raw control/line separator forbidden')
    a,b=structural(source),structural(target)
    # Numeric order is protected globally; exact candidate line allocation is retained, not source-word-position constrained.
    require({k:v for k,v in a.items() if k!='segment_numbers'} == {k:v for k,v in b.items() if k!='segment_numbers'}, 'Protected control/digit/quote/space/empty-segment structure differs')
    # No markup exists in EN scope except literal backslash-n. Never admit new syntax.
    require(set(re.findall(r'\\.', target)) <= {'\\n'}, 'Unrecognized control token')
    require(not any(c in target for c in '<>{}%'), 'Unexpected markup')
    require(target.count('\\') == target.count('\\n'), 'Stray backslash')
    return dict(status='PASS', **structural(source), authored_segment_numbers=structural(target)['segment_numbers'], exact_authored_utf8_sha256=sha(target.encode('utf-8')),
        utf16_units=len(target.encode('utf-16le'))//2,
        segment_utf16_units=[len(s.encode('utf-16le'))//2 for s in target.split('\\n')],
        measurement_scope='Code-unit counts only; not glyph supply, rendered width, capacity or layout fit', **FALSE_FLAGS)



def validate_authoring(authored, ctx):
    require(authored['human_approval'] is False and authored['selected_for_build'] is False, 'Authored approval/build escalation')
    require(authored['context']==CONTEXT and authored['context_sha256']==PINS[CONTEXT], 'Authored context binding differs')
    require(authored['supersedes_authored_file']==OLD_AUTH and authored['supersedes_authored_sha256']==PINS[OLD_AUTH], 'Historical authored binding differs')
    expected=['global_en:'+k for k in ctx['source_order']['primary_targets']]
    entries=authored['entries']
    require(len(entries)==len(expected)==len(set(expected))==93, 'Exactly93 unique authored targets required')
    require(all(set(e)=={'id','draft_text'} for e in entries), 'Authored entry schema differs')
    require([e['id'] for e in entries]==expected, 'Authored identity/order/duplicate differs')
    require([r['key'] for r in ctx['records']]==ctx['source_order']['primary_targets'], 'Context source sequence differs')
    require([u['key'] for u in ctx['logical_units']]==ctx['source_order']['primary_targets'], 'Logical target sequence differs')
    require(ctx['scope']['targets']==93 and ctx['scope']['catalog014_count']==753, 'Context denominator differs')
    require(sum(ctx['scope']['groups'].values())==93, 'Context groups differ')
    require(len(ctx['level_context']['functional_units'])==23 and len(ctx['miniseries_context']['functional_groups'])==27, 'Complete whole units missing')
    require(len(ctx['all_reward_records'])==126 and [r['index'] for r in ctx['all_reward_records']]==list(range(126)), 'Reward table126 differs')
    require(len(ctx['category_pointer_table'])==10, 'Category table differs')
    require(ctx['source_order']['actor_numeric_table_order']==['LAM','NINJA','CHOP','SPANKY','LUCY','CHIKI','CAPTAIN','XUITAN','WU'], 'Actor source table order differs')
    require(ctx['source_order']['miniseries_character_menu_left_to_right']==['LAM','NINJA','CHIKI','CHOP','XUITAN','LUCY','SPANKY','CAPTAIN','ANG_WU'], 'Actor menu order differs')
    require(ctx['source_order']['miniseries_episode_menu_order']==[1,2,3], 'Episode menu order differs')
    require(ctx['consumer']['operative_subtitle_route']=='SCREEN+0x1BC -> first +0x10 list node -> payload+8 -> virtual+0x24 -> getter0x145FC0 -> subtitle factory0x140B50.', 'Corrected list-first subtitle evidence differs')
    expected_unqueued={'LOCK_GAME_VARIETY_S',*[f'LOCK_VAR_{a}_{i}_S' for a in ('SPANKY','CAPTAIN','WU') for i in (2,3)]}
    unresolved={u['key'] for u in ctx['logical_units'] if 'presentation_status' in u}
    require(unresolved==expected_unqueued, 'Seven unresolved individual notification routes differ')
    conflict={x['id']:x for x in ctx['conflicts']}
    require(conflict['kind0_category']['keys']==['IDS_LOCK_TYPE_LEVEL'], 'Skipped category exception differs')
    return {e['id']:e['draft_text'] for e in entries}


def validate_catalog(catalog, pending, proposals):
    ids=[r['id'] for r in catalog['records']]
    require(len(ids)==len(set(ids))==catalog['authored_unique_primary_records']==753, 'Catalog014 denominator/duplicates differ')
    require(not set(ids)&set(proposals), 'Authored scope overlaps catalog014')
    pend=[e['id'] for e in pending['entries']]
    require(len(pend)==len(set(pend))==53, 'Pending settings53 denominator/duplicates differ')
    require(not set(pend)&(set(ids)|set(proposals)), 'Pending settings/catalog/rewards overlap')


def verify_context_records(ctx, tables):
    count=0
    seen=set()
    for joined in ctx['records']+ctx['related_context_records']:
        require(joined['key'] not in seen,'Duplicate target/related context key')
        seen.add(joined['key'])
        require(set(joined['languages'])=={'en','fr','de'},'Incomplete comparison languages')
        for lang,row in joined['languages'].items():
            order,actual=tables[lang][row['key']]
            require(row['id']=='global_'+lang+':'+joined['key'] and row['physical_order']==order,'Multilingual identity/order differs')
            require(all(row[k]==v for k,v in actual.items()), 'Multilingual raw/framing/prose differs')
            value=row['raw_value']
            require(sha(bytes.fromhex(row['raw_line_hex']))==row['raw_line_sha256'],'Multilingual line hash differs')
            require(value.encode('utf-16le').hex()==row['raw_value_hex'],'Multilingual raw value differs')
            require(value.split('\\n')==row['literal_backslash_n_segments'],'Multilingual segments differ')
            require([dict(character_offset=m.start(),token=m.group()) for m in re.finditer(r'\\.|<[^>]*>',value)]==row['controls'],'Multilingual controls differ')
            require(re.findall(r'\d+(?:\.\d+)?',value)==row['numbers'],'Multilingual digits differ')
            count+=1
    return count


def verify_source_regions(ctx, read, objects):
    xbe=read('extracted/disc/default.xbe')
    u=lambda o:struct.unpack_from('<I',xbe,o)[0]
    sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
    def offset(va,size):
        hits=[s for s in sections if s[1]<=va and va+size<=s[1]+s[4]]
        require(len(hits)==1,'Ambiguous/unbacked XBE source region')
        return hits[0][3]+va-hits[0][1]
    counts=dict(raw_source_regions=0,xbe_regions=0,text_rows=0,raw_file_assets=0,current_catalog_wordings=0)
    def verify(node):
        if isinstance(node,list):
            for n in node:verify(n)
        elif isinstance(node,dict):
            if 'source_path' in node and 'raw_line_hex' in node:
                bb=bytes.fromhex(node['raw_line_hex']);a=node['line_offset']
                require(read(node['source_path'])[a:a+len(bb)]==bb,'Whole-unit source text span differs')
                if 'line_size' in node:require(node['line_size']==len(bb),'Source text size differs')
                if 'raw_line_sha256' in node:require(sha(bb)==node['raw_line_sha256'],'Source text SHA differs')
                if all(k in node for k in ('prefix','raw_value','suffix')):
                    require((node['prefix']+node['raw_value']+node['suffix']).encode('utf-16le')==bb,'Decoded source vs raw span differs')
                counts['text_rows']+=1
            source=node.get('source',node.get('source_path'))
            if source and 'byte_offset' in node and 'raw_hex' in node:
                bb=bytes.fromhex(node['raw_hex']);a=node['byte_offset'];data=objects if source=='source-disc:objects.txt' else read(source)
                require(data[a:a+len(bb)]==bb,'Whole-unit source raw region differs')
                if 'sha256' in node:require(sha(bb)==node['sha256'],'Source raw region SHA differs')
                counts['raw_source_regions']+=1
            if ('va' in node or 'va_start' in node) and ('raw_hex' in node or 'bytes_hex' in node) and ('file_offset' in node or 'offset' in node):
                va=int(node.get('va',node.get('va_start')),16);bb=bytes.fromhex(node.get('raw_hex',node.get('bytes_hex')));a=offset(va,len(bb))
                require(a==node.get('file_offset',node.get('offset')) and xbe[a:a+len(bb)]==bb,'Whole-unit XBE evidence region differs')
                if 'sha256' in node:require(sha(bb)==node['sha256'],'XBE region SHA differs')
                counts['xbe_regions']+=1
            if 'path' in node and 'raw_hex' in node and 'sha256' in node:
                bb=bytes.fromhex(node['raw_hex'])
                require(read(node['path'])==bb and sha(bb)==node['sha256'],'Raw whole source asset differs')
                counts['raw_file_assets']+=1
            for v in node.values():
                if isinstance(v,(list,dict)):verify(v)
    verify(ctx)
    return counts


def validate_current_wordings(ctx, catalog, load):
    current={r['id']:r for r in catalog['records']};count=0
    def visit(node):
        nonlocal count
        if isinstance(node,dict):
            for field in ('current_catalog014_draft','current_title_draft'):
                if node.get(field) is not None:
                    r=node[field]
                    require(current.get(r['id'])==r,'Current whole-unit wording snapshot differs from catalog014')
                    require(PINS.get(r['draft_path'])==r['draft_sha256'],'Current wording draft not pinned')
                    d=load(r['draft_path'])
                    matching=[e for e in d['entries'] if e['id']==r['id']]
                    require(len(matching)==1 and matching[0]['draft_text']==r['draft_text'],'Catalog wording differs from exact authored draft')
                    require(sha(r['draft_text'].encode('utf8'))==r['draft_text_utf8_sha256'],'Current wording SHA differs')
                    count+=1
            for v in node.values():visit(v)
        elif isinstance(node,list):
            for v in node:visit(v)
    visit(ctx);return count


def build(root=ROOT):
    inputs={};cache={}
    def read(path,pin=None,size=None):
        require(path not in ('README.md','docs/STATUS.md'), 'Live documents must not be pinned/read')
        require(path in PINS or path in (FREEZE,SELF,TEST),'Undeclared input: '+path)
        if path not in cache:cache[path]=(root/path).read_bytes()
        raw=cache[path];digest=sha(raw);expected=PINS.get(path) if pin is None else pin
        require(expected is None or digest==expected,'Pinned input changed: '+path)
        require(size is None or len(raw)==size,'Input size changed: '+path)
        require(path not in inputs or inputs[path]==digest,'Conflicting input binding: '+path)
        inputs[path]=digest;return raw
    def load(path):return strict(read(path))
    freeze=load(FREEZE)
    require(set(freeze['files'])=={SELF,TEST},'Frozen code set differs')
    require(freeze['input_pins_sha256']==sha(encoded(PINS)),'Frozen input pin set differs')
    for key in FALSE_FLAGS:require(freeze[key] is False,'Freeze approval/build escalation')
    for path,pin in freeze['files'].items():read(path,pin)
    for path,pin in PINS.items():read(path,pin)
    authored,ctx,source,catalog,pending=[load(q) for q in (AUTH,CONTEXT,SOURCE,CATALOG,PENDING)]
    for path,info in ctx['input_files'].items():read(path,info['sha256'],info['size'])
    objects=None
    for region in ctx['input_regions']:
        require(region['path'].startswith('original/') and len(ctx['input_regions'])==1,'Source-region scope differs')
        path=root/region['path'];require(path.stat().st_size==region['file_size'],'Source image size changed')
        with path.open('rb') as handle:handle.seek(region['offset']);objects=handle.read(region['size'])
        require(len(objects)==region['size'] and sha(objects)==region['sha256'],'Source image declared region changed')
    require(objects is not None,'Original objects source region missing')
    proposals=validate_authoring(authored,ctx);validate_catalog(catalog,pending,proposals)
    old_author=load(OLD_AUTH)
    require([e['id'] for e in old_author['entries']]==list(proposals), 'Historical author identity/order differs')
    changes=[e['id'] for e in old_author['entries'] if e['draft_text']!=proposals[e['id']]]
    require(changes==['global_en:LOCK_LEVEL_5_DELETED_S'], 'Parent-authorized single-record revision differs')
    raw=read(source['source_path'],source['source_sha256']);rows=validate_baseline(source,raw)
    require([r['id'] for r in rows if r['id'] in proposals]==list(proposals),'Authored physical source order differs')
    tables={}
    for lang in ('en','fr','de'):
        parsed=parse_inf(read('extracted/jam/global_'+lang+'/strings.inf'))
        require(len(parsed)==1115,'Multilingual table denominator differs')
        tables[lang]={r['key']:(i+1,r) for i,r in enumerate(parsed)}
    multilingual=verify_context_records(ctx,tables)
    region_counts=verify_source_regions(ctx,read,objects)
    region_counts['current_catalog_wordings']=validate_current_wordings(ctx,catalog,load)
    source_map={r['key']:r for r in ctx['records']};unit_map={u['key']:u for u in ctx['logical_units']}
    entries=[];units=[]
    for index,row in enumerate(rows):
        if row['id'] not in proposals:continue
        original=unit_map[row['key']];unit_index=ctx['source_order']['primary_targets'].index(row['key'])
        route='unverified_static_consumer_only'
        if 'presentation_status' in original:route='individual_notification_queue_unresolved'
        if row['key']=='IDS_LOCK_TYPE_LEVEL':route='not_displayed_in_inspected_kind0_branch; alternate_consumer_unresolved'
        unit=dict(unit_id='remaining-reward/'+row['key'],authored_ids=[row['id']],
            source_context_unit_index=unit_index,source_context_ref=f'exact_source_context.logical_units[{unit_index}]',
            group=original['group'],reward_index=original['reward_index'],
            literal_source_context='prepared; exact wording remains unapproved',presentation_evidence_state=route,
            state='needs_independent_review',**FALSE_FLAGS)
        if 'presentation_status' in original:unit['source_presentation_status']=original['presentation_status']
        units.append(unit)
        joined=source_map[row['key']];require(all(joined['languages']['en'][k]==v for k,v in row.items()),'Context vs current source baseline differs')
        entries.append(dict(id=row['id'],wording_id='remaining-rewards-draft-001:'+row['id'],
            exact_authored_text=proposals[row['id']],source_record=copy.deepcopy(row),source_record_index=index,
            authored_entry_index=unit_index,same_disc_comparison=copy.deepcopy(joined['languages']),
            logical_unit_ids=[unit['unit_id']],presentation_evidence_state=route,
            mechanical_checks=check_text(row['raw_value'],proposals[row['id']]),state='needs_independent_review',**FALSE_FLAGS))
    noop=recompose(raw,rows,{})
    require(noop==raw and verify_reparse(noop,rows,{})==1115,'Exact1115 no-op roundtrip failed')
    candidate=recompose(raw,rows,proposals);untouched=verify_reparse(candidate,rows,proposals)
    require(untouched==1022,'Standalone untouched1022 denominator differs')
    checks=dict(status='PASS',authored_records=93,source_records=1115,untouched_source_records=1022,
        catalog014_records=753,pending_settings_records=53,overlapping_catalog_ids=0,overlapping_settings_ids=0,
        complete_stage_units=23,complete_miniseries_units=27,reward_table_records=126,
        selected_multilingual_records=279,all_context_multilingual_records=multilingual,
        rechecked_source_evidence=region_counts,exact_noop_roundtrip=True,memory_only_reparse=True,
        physical_source_order_preserved=True,simulation_sha256=sha(candidate),simulation_size=len(candidate),
        unresolved_individual_notification_rows=7,skipped_kind0_category_rows=1,
        INF_emitted=False,JAM_emitted=False,XBE_emitted=False,font_emitted=False,ISO_emitted=False,
        font_metrics_computed=False,independent_semantic_review=False,**FALSE_FLAGS)
    draft=dict(schema_version=1,draft_id='remaining-rewards-draft-001',
        purpose='Exact parent-authored93 review package; no prose transformation or build selection',
        source_baseline=SOURCE,source_baseline_sha256=PINS[SOURCE],context_package=PACKAGE+'/context.json',
        authored_path=AUTH,authored_sha256=PINS[AUTH],authored_by=authored['authored_by'],
        entries=copy.deepcopy(authored['entries']),notes=copy.deepcopy(authored['notes']),
        supersedes_authored_file=OLD_AUTH,supersedes_authored_sha256=PINS[OLD_AUTH],
        state='in_progress_unapproved',independent_review_status='pending',**FALSE_FLAGS)
    draft_bytes=encoded(draft)
    package=dict(schema_version=1,package_id='remaining-rewards-package-001',
        serializer=SELF,serializer_sha256=inputs[SELF],tests=TEST,tests_sha256=inputs[TEST],
        frozen_code_path=FREEZE,frozen_code_sha256=inputs[FREEZE],
        draft_path=PACKAGE+'/draft.json',draft_sha256=sha(draft_bytes),
        authored_binding=dict(path=AUTH,sha256=PINS[AUTH]),exact_authored_input=copy.deepcopy(authored),
        historical_authoring_binding=dict(path=OLD_AUTH,sha256=PINS[OLD_AUTH],status='superseded_input_not_selected',changed_ids=changes,unchanged_drafts=92),
        source_context_binding=dict(path=CONTEXT,sha256=PINS[CONTEXT]),exact_source_context=copy.deepcopy(ctx),
        source_context_verification_binding=dict(path=CONTEXT_VERIFY,sha256=PINS[CONTEXT_VERIFY]),
        denominator=dict(current_authored93=93,catalog014753=753,pending_settings53=53,overlap=0,
            hypothetical_disjoint_union846=846,hypothetical_including_pending899=899,
            catalog_changed=False,completion_claim=False),
        consumer_evidence_authority=dict(
            operative_subtitle_route=ctx['consumer']['operative_subtitle_route'],
            historical_source_context='Preserved byte-derived facts and raw records; original new_drafts=0 describes its source-only creation, not this later93 proposal package.',
            presentation='Seven companion/category success rows have no inspected individual notification queue. IDS_LOCK_TYPE_LEVEL is skipped in the inspected kind0 branch. Neither condition establishes globally unused text or approval for any build.',
            wording='Exact parent-authored input only; initial locks, grant predicates and post-grant advice remain distinct. Category, actor/title and availability fragments remain separate.',
            title='Soundstage Of Pain is descriptive wording only; actual stage title identities and source aliases are unchanged.'),
        logical_units=units,entries=entries,authored_order=list(proposals),physical_source_order=[e['id'] for e in entries],
        checks=checks,independent_review_status='pending',state='needs_independent_review',**FALSE_FLAGS,
        limits=[
            'All93 prose strings and notes are copied exactly, with no normalization, substitution, automatic shortening or reflow.',
            'Complete23 stage and27 miniseries units, current catalog014 wordings, actor/menu order, raw EN/FR/DE and predicates remain frozen context.',
            'Static consumer evidence establishes no observed display, full-screen layout, font coverage, rendered width, timing, controller behavior or persistence.',
            'All newly authored flags for human approval, selection and release remain false. Independent semantic review is pending.',
            'Seven individually unqueued notifications and the skipped kind0 category have separate presentation states. Literal drafts do not authorize their use in any build.',
            'All126 reward records and all original aliases remain unchanged. The standalone hypothetical candidate exists only in memory.',
            'No source, canonical, font, ISO, old outputs, catalog, live README/STATUS, settings, saves or user-interface state is written.',
            'Original ISO evidence is only the declared objects.txt region plus file size, not a new full-ISO integrity claim.',
        ],inputs=dict(inputs),input_regions=copy.deepcopy(ctx['input_regions']))
    doc='\n'.join([
        '# Remaining rewards draft package001','',
        'Exact93 parent-authored002 Korean proposals. The parent revised only LOCK_LEVEL_5_DELETED_S after independent feedback; other92 strings are identical to retained authored001. No serializer prose normalization, replacement, shortening or reflow. Authored notes and order are preserved.','',
        'The full frozen source context retains23 stage units,27 miniseries units,126 reward rows, EN/FR/DE raw bytes, current catalog014 terms, predicate evidence, actor/menu orders and wordplay/conflict findings.','',
        'All93 are disjoint from catalog014753 and pending settings53. Hypothetical846 or899 unions are neither published counts nor a completion claim.','',
        'PASS:1115-row no-op source roundtrip; the93-row standalone candidate reparses1115 rows in memory with1022 untouched rows byte-identical. Controls, digits, quotes, whitespace, source aliases and lexical framing are exact.','',
        'Seven success rows have no inspected individual notification queue. IDS_LOCK_TYPE_LEVEL is skipped in the inspected kind0 branch. Their literal drafts do not promote reachability, build eligibility or a claim that they are globally unused.','',
        'The corrected subtitle route is SCREEN+0x1BC -> first +0x10 list node -> payload+8 -> virtual+0x24 -> getter0x145FC0 -> factory0x140B50. Configured fonts and geometry are not observed Korean display or full-screen verification.','',
        'All human, wording, layout, presentation, build, release and runtime flags remain false. No fonts, INF, JAM, XBE or ISO are emitted. No source/canonical/old output/live README/STATUS/settings/save changes. File-only work without UI/emulator/window/focus/input actions.','',
        'Reproduce from project root:',
        'python -B work/remaining_rewards_package_001/serialize_package.py --check',
        'python -B work/remaining_rewards_package_001/test_package.py','',
        'Code, tests and all read inputs are pinned before outputs. Default validates in memory. --check compares all three deterministic artifacts byte-for-byte. --write is create-only and validates output readback; --freeze rejects existing freeze or outputs. test_package.py --write-report exclusively creates deterministic verification.json after all tests pass.','',
    ]).encode('utf8')
    for path,pin in inputs.items():require(sha((root/path).read_bytes())==pin,'Input changed during serialization: '+path)
    for region in ctx['input_regions']:
        path=root/region['path']
        with path.open('rb') as handle:handle.seek(region['offset']);now=handle.read(region['size'])
        require(path.stat().st_size==region['file_size'] and sha(now)==region['sha256'],'Input source region changed during serialization')
    return {root/PACKAGE/'draft.json':draft_bytes,root/PACKAGE/'context.json':encoded(package),root/PACKAGE/'README.md':doc},checks


def write_new(outputs):
    require({p.name for p in outputs}=={'draft.json','context.json','README.md'},'Unexpected output set')
    require(all(p.parent.resolve()==(ROOT/PACKAGE).resolve() for p in outputs),'Output outside isolated package')
    require(not any(p.exists() for p in outputs),'Refusing existing package outputs')
    for path,raw in outputs.items():
        with path.open('xb') as handle:handle.write(raw)
        require(path.read_bytes()==raw,'Output readback differs: '+str(path))


if __name__=='__main__':
    parser=argparse.ArgumentParser();modes=parser.add_mutually_exclusive_group()
    for mode in ('freeze','write','check'):modes.add_argument('--'+mode,action='store_true')
    args=parser.parse_args()
    if args.freeze:print(json.dumps(dict(frozen_code_sha256=freeze_code()),indent=2))
    else:
        outputs,checks=build()
        if args.write:write_new(outputs)
        if args.check:check_existing(outputs)
        print(json.dumps(dict(checks=checks,artifacts={str(p.relative_to(ROOT)):sha(raw) for p,raw in outputs.items()},byte_exact_reproduction_verified=args.check),indent=2))
