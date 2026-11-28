"""Exact authored epilogue/reward64 review packaging; no prose edits or game output.

Standalone stdlib serializer. Inputs, serializer and test harness are frozen.
The only candidate INF is a local in-memory byte string, never a file.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = 'work/epilogue_rewards_package_001'
SELF = PACKAGE + '/serialize_package.py'
TEST = PACKAGE + '/test_package.py'
FREEZE = PACKAGE + '/frozen_code.json'
AUTH = 'workspace/text/translation/epilogue_rewards_authored_002.json'
OLD_AUTH = 'workspace/text/translation/epilogue_rewards_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CONTEXT = 'work/epilogue_reward_context_001/context.json'
CATALOG = 'workspace/text/reports/draft_worklist_013.json'
TRACE = 'work/epilogue_reward_context_001/consumer_trace/'
ADDITIONS = ('IDS_PAYOFF_EXPLAIN', 'IDS_LOCK_TYPE_BIO', 'IDS_LOCK_TYPE_PAYOFF', 'IDS_LOCK_TYPE_CHARACTER')
ACTORS = ('LAM', 'NINJA', 'CHOP', 'SPANKY', 'LUCY', 'CHIKI', 'CAPTAIN', 'XUITAN', 'ANG_WU')
OUTROS = ('MASTER', 'NINJA', 'CHOP', 'CANDI', 'LUCY', 'MONKEY', 'CAPTAIN', 'XUI', 'SHAO')
CODES = ('lam', 'nin', 'cho', 'spa', 'luc', 'chi', 'cap', 'xui', 'ang')
MENU = ('IDS_SPECIAL_TITLE', 'IDS_SPECAIL_BUTTON_BIOS', 'IDS_SPECIAL_SUBTITLE_BIOS',
        'IDS_SPECAIL_BUTTON_PAYOFF', 'IDS_SPECIAL_SUBTITLE_PAYOFF', 'IDS_BIO_MENU_TITLE')
FALSE_FLAGS = dict(human_approval=False, wording_approved=False, layout_approved=False,
    presentation_approved=False, independent_review_completed=False,
    selected_for_build=False, selected_for_product_build=False,
    selected_for_development_build=False, selected_for_release_build=False,
    distribution_eligible=False, runtime_verified=False,
    glyph_coverage_verified=False, layout_verified=False)
LINE = re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', re.DOTALL)
PINS = {'workspace/text/translation/epilogue_rewards_authored_002.json': '05dae1b65f48a7940f759bdecf80de0d7d866a41d4eafe549fc32bbcb621ca9d', 'workspace/text/translation/epilogue_rewards_authored_001.json': '93ee3448c4de68048d0b1923cc4d26e0d4f03023b71b6733e0ac2c92da42638a', 'work/epilogue_reward_context_001/context.json': 'dfe40d1c0b37eeea590536facc24442cb9540f69c50796d5537e522b61eaeb5b', 'workspace/text/source/global_en_strings.json': '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149', 'workspace/text/reports/draft_worklist_013.json': '8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9', 'workspace/text/translation/ko_strings.json': 'd6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24', 'work/analysis/jam_containers.json': '2e53f421e428068051dc5ef3f2ae5cd1cacba2766a7a1fd15c7cff13db3a8abd', 'workspace/text/reports/draft_worklist_012.json': 'b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab', 'extracted/jam/global_en/strings.inf': '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441', 'extracted/jam/global_fr/strings.inf': '8ddba944500a94b2b8969a2b2af7e101a0114e5b5b0f39b1491a0b4ad14ed41d', 'extracted/jam/global_de/strings.inf': '34f16642829790f0bd6a08294bef014116d627655788858c652227c195925033', 'work/training_lessons_package_001/draft.json': '7994020bf415a2b2f0e9b94ae8403654ca53031a681f203fce4ee37c19fccb12', 'work/combat_rules_rounds_package_001/draft.json': 'f642f73d4c6ebeacfbd6ce723c68215663e91be377712e83ac19aa86cd1a8706', 'work/character_panel_package_001/draft.json': '34890b1d0200920b4cf82435cc10c73aa4abb11572bf3dc41a77b8128dbfa6b4', 'workspace/text/reports/biography_worklist_001.json': '520c9175899341bd0d2601ed1c03d754b77e46beff075e4c60e9c38747c1f4ae', 'workspace/text/translation/bio_lam_draft_001.json': '2f009b595d65afa7ca77f0d021f070d4f8dc1c5219fc54d39680435e28fd7a8b', 'extracted/jam/front_end_en/specialcasttextlam.inf': '8a71c36141cfbfcf94f218b9a0cde2baabbe2a86665b1bedf19093a53ffe2b86', 'extracted/jam/front_end_fr/specialcasttextlam.inf': 'fa3f2b4f0a8c830a5b3924288d9634c4bef36fad6d3a390a055c815a3f2a2b0d', 'extracted/jam/front_end_de/specialcasttextlam.inf': 'ca668d1d6b585c380fb634a02841a23664523061d0d581523a1e753f78aae1cf', 'workspace/text/translation/bio_nin_draft_001.json': 'c96e55b1b9cb5b81d9f9146b7ee6f0fef5e3dca46dc877934b06ef9e6a7de2d5', 'extracted/jam/front_end_en/specialcasttextnin.inf': '5f9ccd34ef85f6c59b25577c08dba3e98eb2a0a3d7de69f5df63b041613d1716', 'extracted/jam/front_end_fr/specialcasttextnin.inf': '7658f934b0830c6634f366a233b83f13f7e670816a582fff63b56ffdfc489ede', 'extracted/jam/front_end_de/specialcasttextnin.inf': '8d3df3398b397156be6f8ca72f1c8c33ba20104b9e458059e57dc9b30a42784d', 'workspace/text/translation/bio_cho_draft_001.json': 'd25dc45432cfda073e717f8024b40503ab1e9551878de2f55b364c56fa95270d', 'extracted/jam/front_end_en/specialcasttextcho.inf': 'cc80b13fb60bd90b14e86b7eb2e008a2e7cb41853dbb32411937b1e6667767e4', 'extracted/jam/front_end_fr/specialcasttextcho.inf': '84d983b5d79c998d9af6a907097789dc57eb6c2df4aa8e665d7217d6114976c6', 'extracted/jam/front_end_de/specialcasttextcho.inf': 'e8bf8983ecd96cd740815b29a9354163ade24e2582bc35f8323f2f89f218a264', 'workspace/text/translation/bio_candi_draft_002.json': 'd3f9150043139fd919aa5b09de4353643b2b5306767d38f0dc9d3c8dab297ae3', 'extracted/jam/front_end_en/specialcasttextspa.inf': '530e2978cb91fc01b5214675c1aae11fb592dfebdeec8bb3a5f822c60e129268', 'extracted/jam/front_end_fr/specialcasttextspa.inf': '582eda5686009bcfbf1d657e56402a5a480701f7c867d05f4844b3eef15ce8e0', 'extracted/jam/front_end_de/specialcasttextspa.inf': 'bad9e05731b4d7547579e6d226d3a4ff1974029b10eed200066e0314a9c25c2e', 'workspace/text/translation/bio_luc_draft_001.json': '456344b35bfe44c3b31e3d6dadcd6f2259bca0e4c29121360626a8773bca5d2c', 'extracted/jam/front_end_en/specialcasttextluc.inf': '9b1dacfdb82d72c61013c82d0ea7b9329c8ff6a0651b4910489c6b518535e376', 'extracted/jam/front_end_fr/specialcasttextluc.inf': 'b0b39aa31ae4e6ec0e2782eeeac413a87fbd5d393926d9a35b41187073beff08', 'extracted/jam/front_end_de/specialcasttextluc.inf': '3ac248df40333c9fcdd681bd1697cd4566521a1dec49ca3a43562a8c94fa93e3', 'workspace/text/translation/bio_chi_draft_002.json': 'db38f16ecef1f017bf883e171252e94ad8a0920634afca50118c83b73cafbd7b', 'extracted/jam/front_end_en/specialcasttextchi.inf': 'e83cb90d67b2bca035e06c8c203debab16bff69a2903f3d59da047ccfcba0046', 'extracted/jam/front_end_fr/specialcasttextchi.inf': 'e578a3ab2329479edacbbe49fd91b5cb2d89c33d930c1ffcaa563266d3f95693', 'extracted/jam/front_end_de/specialcasttextchi.inf': '9b6a05d167309876f24c916f82295fd110e0adf3a6306b9056e21e740732ae16', 'workspace/text/translation/bio_cap_draft_002.json': 'd567b0eefc94d578ec0f12262a99777c083ce2c819fc1e6668f5978c26b5d9d5', 'extracted/jam/front_end_en/specialcasttextcap.inf': 'cb4da48543d2f082346ad5512acd3e1fece55f0bb4e566b0da6cd97d4157d9bb', 'extracted/jam/front_end_fr/specialcasttextcap.inf': '6ea55c9e363394d2d819adde88f7832d8b2dd01cdb038aa5f633a787b4dc2067', 'extracted/jam/front_end_de/specialcasttextcap.inf': '5b1dfce7f623160742a3a2582275366b500fd5c6e48c26689b76e41b9c2d1692', 'workspace/text/translation/bio_xui_draft_001.json': '2d0d4dcfee47a463f9b3db0f1f6b3600531160ce109e7b8a9099dcc368dc2876', 'extracted/jam/front_end_en/specialcasttextxui.inf': '27df3d34543111eec6dc0b157d484449c52a3edf54db3edb524a2d54f8cf9300', 'extracted/jam/front_end_fr/specialcasttextxui.inf': '048b81c848d212987f9951b96c9d21ed2803af879b8f363b07537691e035bdcf', 'extracted/jam/front_end_de/specialcasttextxui.inf': '819335ad3ecb68ecc07818fc1a2b91b5829abafc6b0a631158de4266ede1fa47', 'workspace/text/translation/bio_shao_draft_002.json': 'f8689cd5d9f81ee95789a842c285c03ec67ea58993f6c59a28a35cb065913b9a', 'extracted/jam/front_end_en/specialcasttextang.inf': 'c0cd0953d06300a9e0dfe6e6f9264066a0747064784abd3eea13644fe9a9b9be', 'extracted/jam/front_end_fr/specialcasttextang.inf': '094b3c35344394cf3203a70120d40dfc1e537fad977c6acb9c56572ef9ae42a5', 'extracted/jam/front_end_de/specialcasttextang.inf': '8c64e811b144d092fb23b9a9569f38cf310d4ac38fb24c09576cb218b9fd88dd', 'extracted/jam/front_end_en/mainmenu.fes': '1cdff7c98bf64176895edaf52e81248f1235e3c578e2f4a06dd0fadf47028887', 'extracted/jam/front_end_en/specialfeatures.fes': '734abc49442868a1fddde95e3fae30a483f49af5741e719462493289c74cc8fd', 'extracted/jam/front_end_en/specialcastmenu.fes': '470af32612e790b29d039d0ec682cee8e609ace1bc091c30088e4d1e6e5deb38', 'extracted/jam/front_end_en/payoffcharacter.fes': 'a6154364d202db325d72ca98d224aedb994ab3d5af51ac9528c19cfa396f340c', 'extracted/jam/front_end_en/specialcasttextcaptain.fes': '314a88eb284b2960923a03c4f70e7ce61643d7fa35a68cb66e32e3f11ee4312c', 'extracted/jam/front_end_en/specialcasttextchiki.fes': '5481c678e3db03d53ec605387d0ae2005a650f8329556957b8806542697be91e', 'extracted/jam/front_end_en/specialcasttextchop.fes': '322ff27f63b3aeba9ba1c3b52881eacfc1e762749d4660e715c40f124f3aeb1a', 'extracted/jam/front_end_en/specialcasttextlam.fes': 'f9500022398307ee13da7e0ceb306ed51746717907b0ff144a5f60d4eba7c0e8', 'extracted/jam/front_end_en/specialcasttextlucy.fes': '772d0e68a280c1ea289ebf92643166e48f0dc6c3758a1ac5a664c96190cead13', 'extracted/jam/front_end_en/specialcasttextninja.fes': 'ed7eefd5ae1ad475470a965d167336e68bbcc589ae7156e3b928ca524ccfae3a', 'extracted/jam/front_end_en/specialcasttextspanky.fes': '4356c24183bbd36fbeb97839c6e128b67c510525c55e6a706c57031199dad2c2', 'extracted/jam/front_end_en/specialcasttextwu.fes': 'dd5b2893ed15c007dad9df9c88e304a5b70ed35477b2416db12307200d7727e8', 'extracted/jam/front_end_en/specialcasttextxui.fes': 'fa65d0694087ec82f20720db19c328c3b240952b43e4cba3ff93630ac54546bf', 'extracted/jam/global_en/pausepayoff.fes': 'ca0c1db472c33486e10b0ee7f7478a3cbd18ee26232e5bbd8ab7e5c1b40dd118', 'extracted/jam/global_fr/pausepayoff.fes': 'ca0c1db472c33486e10b0ee7f7478a3cbd18ee26232e5bbd8ab7e5c1b40dd118', 'extracted/jam/global_de/pausepayoff.fes': 'ca0c1db472c33486e10b0ee7f7478a3cbd18ee26232e5bbd8ab7e5c1b40dd118', 'extracted/jam/global_en/payoffgameoutro.fes': 'e43c5507933887b93b0924eb3ef2c4471fffced6de1159cd2429448e7fdcfb68', 'extracted/jam/global_fr/payoffgameoutro.fes': 'e43c5507933887b93b0924eb3ef2c4471fffced6de1159cd2429448e7fdcfb68', 'extracted/jam/global_de/payoffgameoutro.fes': 'e43c5507933887b93b0924eb3ef2c4471fffced6de1159cd2429448e7fdcfb68', 'extracted/jam/global_en/payoffintro.fes': 'bfd18562beb7339bb6efd16a65e8bcb9b7c0c8fb77aad41533fca95ee8c70def', 'extracted/jam/global_fr/payoffintro.fes': 'bfd18562beb7339bb6efd16a65e8bcb9b7c0c8fb77aad41533fca95ee8c70def', 'extracted/jam/global_de/payoffintro.fes': 'bfd18562beb7339bb6efd16a65e8bcb9b7c0c8fb77aad41533fca95ee8c70def', 'extracted/jam/global_en/payoffload.fes': '16e8f191ccc7e1b6d742067d619d6cd79f867ab13eb48bd7b2027ecf59f3832c', 'extracted/jam/global_fr/payoffload.fes': '16e8f191ccc7e1b6d742067d619d6cd79f867ab13eb48bd7b2027ecf59f3832c', 'extracted/jam/global_de/payoffload.fes': '16e8f191ccc7e1b6d742067d619d6cd79f867ab13eb48bd7b2027ecf59f3832c', 'extracted/jam/global_en/payoffoutro.fes': 'fc0c9a1d44975b0cfd70238b4bb0ab84030c5a4ca22af66538288330b9e3e254', 'extracted/jam/global_fr/payoffoutro.fes': 'fc0c9a1d44975b0cfd70238b4bb0ab84030c5a4ca22af66538288330b9e3e254', 'extracted/jam/global_de/payoffoutro.fes': 'fc0c9a1d44975b0cfd70238b4bb0ab84030c5a4ca22af66538288330b9e3e254', 'extracted/jam/global_en/payoffpreoutro.fes': 'f7ad0a0401880be93862dedee70654adbf42710b6fc819cc65208f497cc46c4a', 'extracted/jam/global_fr/payoffpreoutro.fes': 'f7ad0a0401880be93862dedee70654adbf42710b6fc819cc65208f497cc46c4a', 'extracted/jam/global_de/payoffpreoutro.fes': 'f7ad0a0401880be93862dedee70654adbf42710b6fc819cc65208f497cc46c4a', 'workspace/text/translation/character_names_draft_002.json': '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764', 'workspace/config/source_profile.json': 'b985b97bd0552b17b1edd07013e66b26ed30cb44a54144c754a98ffb7936a4a2', 'work/analysis/inf_escape_policy_001.json': '6be3569cd547fc030ca3a3fa560e4ca6b954bd79ccd06a206067a629aefc1efa', 'work/analysis/character_bio_consumer_001.json': 'e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c', 'work/analysis/character_bio_context_001.json': 'a3904392a1a7c75bbdff4062e20a48e21538ecbd328edbc94a6fa4add58e6667', 'work/analysis/character_bio_context_002.json': '645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f', 'work/analysis/level_save_alias_context_002.json': '1eac295e9c6e40481b0f840ec336d830327dac136d8af097053f895b797032aa', 'work/analysis/miniseries_context_001.json': 'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012', 'work/analysis/instruction_text_consumer_002.json': '2cd37f841f7199b9df85dcf823d7c109ffa49b460e24b43a8f770fb214328a4c', 'work/analysis/ui_font_consumers_001.json': 'd801865c35f9cfa2dcd2bcbdca6deca60198d65235ca74a6ed19154a33db7d48', 'work/analysis/current_reference_consistency_001.json': 'af7ac9f5c84d30abbabecf0d6056d41139350f0ee5c31f6698932db6c4c37da8', 'extracted/disc/default.xbe': 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635', 'work/epilogue_reward_context_001/consumer_trace/consumer_evidence.json': 'd60711556e396530fb6174f8ba0473775f90774bbd90bb6263e5c3da644b4864', 'extracted/jam/global_en/fontstyle.txt': 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490', 'extracted/jam/front_end_en/storyresultsfinish.fes': '59fddf62a501ad7ea03d413cba8ce38557eaf6f37f7b583e7c9462d9fc07d210', 'work/epilogue_reward_context_001/consumer_trace/consumer_evidence_v002.json': 'cd44d88e4967c782e02665d539e1a266d66355580b6ac270da145b7dab786397', 'work/epilogue_reward_context_001/consumer_trace/report_v002.md': '407eaadddf42a8676a7ec35456c0b96729be0e549ad29c6686125e7a4d204efa', 'work/epilogue_reward_context_001/build_context.py': '4d78e0873fd001599c6a2534bbdf4dc9cd02b1b0547d9171dd7c367a8f0965b7', 'work/epilogue_reward_context_001/test_context.py': '88d23de619345d1a3b7afac8cd3ae677ec1e7019eb6d4f935a47325d39dad872', 'work/epilogue_reward_context_001/source_guards.json': 'f8c65073b8f79f2d0738f2f47fccc66c99098037a17fa124de0fe17c974502bd', 'work/epilogue_reward_context_001/verification.json': '2e5e3eff1e4fe367c37eafdc780b6e6cc36317d9ec11f98fef8e314c18b16caa', 'work/epilogue_reward_context_001/consumer_trace/trace.py': 'e7461de3bcd102f036e96a307ad6c0f410a080d78dec5de391045ca6ce93da6d', 'work/epilogue_reward_context_001/consumer_trace/generate_v002.py': '6990b8df8105b44b52ed80d0ac334a5ac7c9b997ac0b5ed6df8e451e7d53fea7', 'work/epilogue_reward_context_001/consumer_trace/test_category_locks_v002.py': '33c3a98a0bba8053a60775eea375d56781ef9be234b7601166bd7300b245d9e4', 'work/epilogue_reward_context_001/consumer_trace/report.md': 'c24616ce2f57834a24b5154f70e94208b2d1005b70ff3ee888c79d13b598f5a9', 'work/epilogue_reward_context_001/consumer_trace/nc_success_font_reference.json': '397c32fc38566e443cc1a9d1464f77c6f05d886c3d897c71403eab7b3cd2d845', 'work/epilogue_reward_context_001/consumer_trace/nc_success_font_reference.md': 'd5058b720cc3a4e6e2ac67e0472f64e3fd8ab754b8df28366be55dbc8569ea50', 'work/epilogue_reward_context_001/consumer_trace/generate_nc_success_font_reference.py': 'b877070550eb9b6d0f7fcefa5ee84c343d81f9e8bf5eea690729f551daaa0a80', 'work/epilogue_reward_context_001/consumer_trace/nc_success_unlock_registration_adjunct.json': '00f6ec1f5e9ceeada8a3beeff4ce00391ec5ddbb80f6f21b150ed34d842bca39', 'work/epilogue_reward_context_001/consumer_trace/nc_success_unlock_registration_adjunct.md': '8a25301975924d854a135f3fb68d0eacd1c6f856808519bf951ad4aca42c1d3d', 'work/epilogue_reward_context_001/consumer_trace/generate_nc_success_unlock_registration_adjunct.py': 'eb30609d3c130a8ee13c8b3bb3c8851e84ea772404bbabe64b7ead06ea77c8a0', 'work/analysis/bio_lam_review_001.json': 'c460544f292c73e6a65c11ce06962e598818cf6b4cd5417c6355da405b7e3504', 'work/analysis/bio_nin_review_001.json': '5f4a00f236afd7f6d1aa25e75a4d86914ab4445a677d5c7a2a7f3b69f4b5e98f', 'work/analysis/bio_cho_review_001.json': '0d726d56a45c9157987f06f4240838aa47ac21ed88cf04f3afb60c22026048b0', 'work/analysis/bio_candi_review_002.json': '7fa25d2b880c9278c2832e49a4190f3d5378ec0af25342e53e19902c3a0823db', 'work/analysis/bio_luc_review_001.json': 'b84513ab2da157c81181b8f2b779567c758bbdfa9a9bd2531f83a27414d826ff', 'work/analysis/bio_chi_review_002.json': '57556a32eb7d385c91f6c9cf74f761903017cc7d0460293251ef810a0dcbaf65', 'work/analysis/bio_cap_review_002.json': 'c2715ea3107a04dde162d20b0985bf49a65266be3aae3171d26c425b55adaa3f', 'work/analysis/bio_xui_review_001.json': '5fc7650fc74d7d83542c703d210f6543559a2d5650f58856256b26928251986f', 'work/analysis/bio_shao_review_002.json': '222ce624c22e0a854cd3de312d8e7be9b56aa332c4971963265e8ce73d83c0af', 'extracted/disc/global_en.group': 'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8', 'extracted/disc/global_fr.group': 'f2ec5835a787efad9ac447bcc31a9f761851acad3384003ad2bf58088b976369', 'extracted/disc/global_de.group': '3cecd241fd4e01cd3cbbf13684ce6f997c61f3c45d81f1d5f692af3b01058419', 'extracted/disc/front_end_en.group': '7f96ff60d2eec7fcc91e7670f89aebba61e648b819a2ec89577b9c52d8cc9e64', 'extracted/disc/front_end_fr.group': '27c33a2a910e7e7569aa08439974d4428f224739114c38e29e673735083e3802', 'extracted/disc/front_end_de.group': '5c05d60717b776be37bd82227af6c83434faf9fbb0487691a625560f349f3fcb'}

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
    require(not any((root / PACKAGE / name).exists() for name in ('draft.json', 'context.json', 'README.md')),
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


def expected_primary():
    keys=['LOCK_GAME_BIO','LOCK_GAME_PAYOFF','IDS_ISLAND_INTRO']
    for actor,outro in zip(ACTORS,OUTROS):
        suffix='WU' if actor=='ANG_WU' else actor
        keys += [f'LOCK_{family}_{suffix}{end}' for family in ('BIO','PAYOFF') for end in ('','_S')]
        keys += ['IDS_ISLAND_OUTRO_'+outro]
    for actor in ('CAPTAIN','SPANKY','ANG_WU'):
        keys += [f'LOCK_CHARACTER_{actor}',f'LOCK_CHARACTER_{actor}_S']
    return set(keys)


def validate_authoring(authored, ctx):
    require(authored['human_approval'] is False and authored['selected_for_build'] is False, 'Authored approval/build escalation')
    require(authored['context']==CONTEXT and authored['context_sha256']==PINS[CONTEXT], 'Authored context binding differs')
    require(authored['previous_authored_input']==OLD_AUTH and authored['previous_authored_sha256']==PINS[OLD_AUTH], 'Historical authoring binding differs')
    require(authored['scope']==dict(original_context_targets=60,explicitly_added_context_keys=list(ADDITIONS),total=64), '60+4 authored scope differs')
    d=ctx['denominator']
    require(d['new_context_targets']==60 and d['primary_requested']==54 and d['added_menu']==6, 'Original 54+6 context denominator differs')
    require(set(d['primary_keys'])==expected_primary() and len(d['primary_keys'])==54, 'Original primary unit scope differs')
    require(d['added_keys']==list(MENU) and d['context_only_keys']==list(ADDITIONS), 'Menu/additional context scope differs')
    require(len(ctx['records'])==60 and [r['key'] for r in ctx['records']]==d['source_sequence_keys'], 'Original 60 context sequence differs')
    require(set(d['source_sequence_keys'])==expected_primary()|set(MENU), 'Original scope identity differs')
    expected=['global_en:'+k for k in d['source_sequence_keys']+list(ADDITIONS)]
    entries=authored['entries']
    require(len(entries)==64 and all(set(e)=={'id','draft_text'} for e in entries), 'Exactly64 complete authored entries required')
    require([e['id'] for e in entries]==expected, 'Authored identity/order/duplicate differs')
    require(len(ctx['whole_current_biographies'])==len(ctx['actor_mapping'])==9, 'Nine complete biographies/actor maps required')
    for index,(bio,mapping,actor,code,outro) in enumerate(zip(ctx['whole_current_biographies'],ctx['actor_mapping'],ACTORS,CODES,OUTROS)):
        require(bio['actor']==mapping['actor']==actor and bio['code']==mapping['biography_code']==code, 'Biography actor/code identity differs')
        require(bio['outro_key']==mapping['outro_key']=='IDS_ISLAND_OUTRO_'+outro, 'Biography/outro relation differs')
        require(set(bio['source_languages'])=={'en','fr','de'}, 'Incomplete biography comparison languages')
    return {e['id']:e['draft_text'] for e in entries}


def validate_catalog(catalog, proposals):
    ids=[r['id'] for r in catalog['records']]
    require(len(ids)==len(set(ids))==catalog['authored_unique_primary_records']==668, 'Catalog013 denominator/duplicates differ')
    require(not set(ids)&set(proposals), 'Authored scope overlaps catalog013')


def make_units(ctx, proposals):
    units=[]
    for i,(actor,outro) in enumerate(zip(ACTORS,OUTROS)):
        suffix='WU' if actor=='ANG_WU' else actor
        keys=['IDS_ISLAND_OUTRO_'+outro]+[f'LOCK_{family}_{suffix}{end}' for family in ('BIO','PAYOFF') for end in ('','_S')]
        if actor in ('CAPTAIN','SPANKY','ANG_WU'): keys += [f'LOCK_CHARACTER_{actor}',f'LOCK_CHARACTER_{actor}_S']
        units.append(dict(unit_id='actor-epilogue-rewards/'+actor,kind='whole_actor_narrative_and_rewards',
            actor=actor, biography_index=i, actor_mapping_index=i,
            authored_ids=['global_en:'+k for k in keys],
            shared_context_ids=['global_en:'+k for k in ('IDS_PAYOFF_EXPLAIN','IDS_ISLAND_INTRO',*ADDITIONS[1:],'LOCK_GAME_BIO','LOCK_GAME_PAYOFF')],
            complete_biography_ref=f'exact_source_context.whole_current_biographies[{i}]',
            actor_mapping_ref=f'exact_source_context.actor_mapping[{i}]', **FALSE_FLAGS))
    units.append(dict(unit_id='island-prelude',kind='configured_explanation_intro_sequence',
        authored_ids=['global_en:IDS_PAYOFF_EXPLAIN','global_en:IDS_ISLAND_INTRO'],
        source_order_evidence='exact_source_context.current_consumer_summary; configured countdowns are not observed runtime', **FALSE_FLAGS))
    for family in ('BIO','PAYOFF'):
        units.append(dict(unit_id='reward-category/'+family,kind='category_gate_and_heading',
            authored_ids=['global_en:LOCK_GAME_'+family,'global_en:IDS_LOCK_TYPE_'+family], **FALSE_FLAGS))
    units.append(dict(unit_id='reward-category/CHARACTER',kind='category_heading',authored_ids=['global_en:IDS_LOCK_TYPE_CHARACTER'],**FALSE_FLAGS))
    for menu in ctx['complete_menu_units']:
        units.append(dict(unit_id='menu/'+menu['unit'],kind='whole_menu_unit',
            authored_ids=['global_en:'+k for k in menu['keys'] if 'global_en:'+k in proposals],
            supporting_context_ids=['global_en:'+k for k in menu['keys'] if 'global_en:'+k not in proposals],
            original_unit=copy.deepcopy(menu),**FALSE_FLAGS))
    require(set(x for u in units for x in u['authored_ids'])==set(proposals), 'Logical unit coverage differs')
    return units


def build(root=ROOT):
    inputs={};cache={}
    def read(path,pin=None,size=None):
        if path not in cache: cache[path]=(root/path).read_bytes()
        raw=cache[path];digest=sha(raw)
        expected=PINS.get(path) if pin is None else pin
        require(expected is None or digest==expected, 'Pinned input changed: '+path)
        require(size is None or len(raw)==size, 'Input size changed: '+path)
        require(path not in inputs or inputs[path]==digest,'Conflicting input binding: '+path)
        inputs[path]=digest
        return raw
    def load(path): return strict(read(path))
    freeze=load(FREEZE)
    require(set(freeze['files'])=={SELF,TEST}, 'Frozen code set differs')
    require(freeze['input_pins_sha256']==sha(encoded(PINS)), 'Frozen input pin set differs')
    for k in FALSE_FLAGS: require(freeze[k] is False,'Freeze approval/build escalation')
    for path,pin in freeze['files'].items(): read(path,pin)
    for path,pin in PINS.items(): read(path,pin)
    authored,ctx,source,catalog=[load(q) for q in (AUTH,CONTEXT,SOURCE,CATALOG)]
    for path,info in ctx['inputs'].items(): read(path,info['sha256'],info['size'])
    proposals=validate_authoring(authored,ctx);validate_catalog(catalog,proposals)
    raw=read(source['source_path'],source['source_sha256']);rows=validate_baseline(source,raw)
    byid={r['id']:r for r in rows}
    original_order=['global_en:'+k for k in ctx['denominator']['source_sequence_keys']]
    require([r['id'] for r in rows if r['id'] in original_order]==original_order,'Original60 physical sequence differs')
    def verify_asset(asset):
        data=read(asset['path'],asset['sha256'],asset['size']);member=asset['manifest_member']
        require(member['extracted_path'].replace('\\','/')==asset['path'],'Manifest asset path differs')
        require(member['sha256']==asset['sha256'] and member['size']==len(data),'Manifest asset binding differs')
        container=read('extracted/disc/'+member['container'],member['container_sha256'])
        start=member['offset'];require(container[start:start+len(data)]==data,'Original container span differs')
        if 'raw_hex' in asset: require(data.hex()==asset['raw_hex'],'Complete raw asset differs')
        return data
    tables={}
    for lang,asset in ctx['source_table_files'].items():
        data=verify_asset(asset);parsed=parse_inf(data)
        require(len(parsed)==1115==ctx['source_table_record_counts'][lang],'Multilingual source denominator differs')
        tables[lang]={r['key']:(i+1,r) for i,r in enumerate(parsed)}
    def verify_record(row,lang):
        order,actual=tables[lang][row['key']]
        require(row['id']=='global_'+lang+':'+row['key'] and row['physical_order']==order,'Multilingual source identity/order differs')
        require(all(row[k]==v for k,v in actual.items()),'Multilingual source bytes/value/framing differ')
        require(sha(bytes.fromhex(row['raw_line_hex']))==row['raw_line_sha256'],'Multilingual line hash differs')
        value=row['raw_value'];require(value.encode('utf-16le').hex()==row['raw_value_hex'],'Multilingual value bytes differ')
        parts=value.split('\\n')
        segments=[dict(index=i,text=t,leading_spaces=len(t)-len(t.lstrip(' ')),trailing_spaces=len(t)-len(t.rstrip(' ')),is_empty=t=='') for i,t in enumerate(parts)]
        require(row['literal_backslash_n_segments']==segments and row['literal_backslash_n_count']==value.count('\\n'),'Source segment structure differs')
        require(row['terminal_empty_segment']==value.endswith('\\n'),'Source terminal empty segment differs')
        require(row['internal_quote_positions']==[i for i,c in enumerate(value) if c=='"'],'Source quote offsets differ')
        require(row['lexical_controls']==[dict(offset=m.start(),text=m.group()) for m in re.finditer(r'\\.|<[^>]*>',value)],'Source lexical controls differ')
        require(row['numbers']==re.findall(r'\d+(?:\.\d+)?',value) and row['utf16_units']==len(value.encode('utf-16le'))//2,'Source numeric/count metadata differs')
    contexts={r['key']:r for r in ctx['records']+ctx['existing_context_records']}
    require(len(contexts)==len(ctx['records'])+len(ctx['existing_context_records']),'Duplicate source context key')
    for row in contexts.values():
        require(set(row['languages'])=={'en','fr','de'},'Incomplete comparison languages')
        for lang,record in row['languages'].items(): verify_record(record,lang)
    bio_rows=0
    for bio in ctx['whole_current_biographies']:
        ref=bio['biography_catalog_reference'];draft=load(ref['draft_path'])
        require(PINS[ref['draft_path']]==ref['draft_sha256'] and draft==bio['current_complete_biography_draft'],'Complete biography draft binding differs')
        read(ref['independent_review'],ref['review_sha256'])
        for asset in bio['source_languages'].values():
            data=verify_asset(asset);physical=asset['physical_rows'];pos=2
            require(data[:2]==b'\xff\xfe' and len(physical)==asset['physical_row_count'],'Biography BOM/row denominator differs')
            for index,row in enumerate(physical):
                b=(row['text']+row['line_ending']).encode('utf-16le')
                require(row['order']==index and row['offset']==pos and row['size']==len(b),'Biography physical order/span differs')
                require(b.hex()==row['raw_hex'] and data[pos:pos+len(b)]==b,'Biography raw row differs');pos+=len(b)
            require(pos==len(data),'Biography unparsed suffix');bio_rows+=len(physical)
    for asset in ctx['frontend_source_evidence']: verify_asset(asset)
    for report in ctx['consumer_reports']: require(load(report['path'])==report['report'],'Consumer report snapshot differs')
    units=make_units(ctx,proposals)
    entries=[]
    authored_order=list(proposals)
    for index,row in enumerate(rows):
        if row['id'] not in proposals: continue
        joined=contexts[row['key']];en=joined['languages']['en']
        require(all(en[k]==v for k,v in row.items()),'Source context vs baseline differs')
        entries.append(dict(id=row['id'],wording_id='epilogue-rewards-draft-001:'+row['id'],
            exact_authored_text=proposals[row['id']],source_record=copy.deepcopy(row),source_record_index=index,
            authored_entry_index=authored_order.index(row['id']),
            scope='original_context60' if row['id'] in original_order else 'parent_explicit_addition4',
            same_disc_comparison=copy.deepcopy(joined['languages']),
            logical_unit_ids=[u['unit_id'] for u in units if row['id'] in u['authored_ids']],
            mechanical_checks=check_text(row['raw_value'],proposals[row['id']]),state='needs_independent_review',**FALSE_FLAGS))
    noop=recompose(raw,rows,{})
    require(noop==raw and verify_reparse(noop,rows,{})==1115,'Exact1115 no-op roundtrip failed')
    candidate=recompose(raw,rows,proposals);untouched=verify_reparse(candidate,rows,proposals)
    require(untouched==1051,'Standalone untouched1051 denominator differs')
    checks=dict(status='PASS',original_context_targets=60,parent_explicit_additions=4,authored_records=64,
        source_records=1115,untouched_source_records=1051,catalog013_records=668,overlapping_catalog_ids=0,
        complete_actor_units=9,biography_language_assets=27,biography_physical_rows_verified=bio_rows,
        selected_multilingual_records=192,all_context_multilingual_records=len(contexts)*3,
        exact_noop_roundtrip=True,memory_only_reparse=True,physical_source_order_preserved=True,
        literal_newline_tokens=sum(e['mechanical_checks']['literal_controls'].count('\\n') for e in entries),
        ascii_internal_quotes=sum(e['mechanical_checks']['ascii_quotes'] for e in entries),
        terminal_empty_records=sum(e['mechanical_checks']['terminal_empty_segment'] for e in entries),
        simulation_sha256=sha(candidate),simulation_size=len(candidate),INF_emitted=False,JAM_emitted=False,ISO_emitted=False,
        font_metrics_computed=False,independent_semantic_review=False,**FALSE_FLAGS)
    draft=dict(schema_version=1,draft_id='epilogue-rewards-draft-001',
        purpose='Exact authored002 60+4 review package, no prose transformation or build selection',
        source_baseline=SOURCE,source_baseline_sha256=PINS[SOURCE],context_package=PACKAGE+'/context.json',
        authored_path=AUTH,authored_sha256=PINS[AUTH],authored_by=authored['authored_by'],
        scope=copy.deepcopy(authored['scope']),entries=copy.deepcopy(authored['entries']),
        notes=copy.deepcopy(authored['notes']),revision_notes=copy.deepcopy(authored['revision_notes']),
        previous_authored_input=OLD_AUTH,previous_authored_sha256=PINS[OLD_AUTH],
        state='in_progress_unapproved',independent_review_status='pending',**FALSE_FLAGS)
    draft_bytes=encoded(draft)
    package=dict(schema_version=1,package_id='epilogue-rewards-package-001',
        serializer=SELF,serializer_sha256=inputs[SELF],tests=TEST,tests_sha256=inputs[TEST],
        frozen_code_path=FREEZE,frozen_code_sha256=inputs[FREEZE],
        draft_path=PACKAGE+'/draft.json',draft_sha256=sha(draft_bytes),
        authored_binding=dict(path=AUTH,sha256=PINS[AUTH]),exact_authored_input=copy.deepcopy(authored),
        historical_authoring_binding=dict(path=OLD_AUTH,sha256=PINS[OLD_AUTH],status='historical_only_not_current_input'),
        source_context_binding=dict(path=CONTEXT,sha256=PINS[CONTEXT]),exact_source_context=copy.deepcopy(ctx),
        denominator=dict(original_context_primary54=54,original_context_menu6=6,original_context_targets60=60,
            parent_explicit_additions4=list(ADDITIONS),current_authored64=64,catalog013668=668,overlap=0,
            hypothetical_disjoint_union732=732,catalog_changed=False,biographies_context_only=9),
        consumer_evidence_authority=dict(
            original_context='Preserved exactly; its old573/74/21 accounting and four-context-only wording are historical scope statements.',
            package_scope='Current catalog013 is668. Parent authoring002 explicitly adds4 to original60. No canonical/catalog append occurs.',
            predicate_authority=ctx['consumer_report_authority'],
            dispatch_adjunct='The later UNLOCK registration adjunct supersedes the cited generic subtitle screen_dispatch interpretation. Its four NC strings remain outside authored64; no independent new epilogue route is inferred.'),
        consumer_adjuncts=[dict(path=TRACE+name,sha256=PINS[TRACE+name],report=load(TRACE+name)) for name in ('nc_success_font_reference.json','nc_success_unlock_registration_adjunct.json')],
        logical_units=units,entries=entries,authored_order=authored_order,physical_source_order=[e['id'] for e in entries],
        checks=checks,independent_review_status='pending',state='needs_independent_review',**FALSE_FLAGS,
        limits=[
            'No authored prose changed, selected or approved. Authored002 literal backslash-n is exact; historical001 is not a fallback.',
            'All nine complete biographies, EN/FR/DE source raw bytes, actor relationships, consumer evidence and unresolved semantic notes are retained.',
            'The60 original context target count and4 later explicit additions are separate. Old context-only descriptions are historical, not current scope.',
            'Source configured timings, geometry and font styles are not glyph availability, safe Korean width or normal-play runtime evidence.',
            'No pixel widths or font fit metrics are computed. Only code-unit counts and protected structural checks are claimed. No fallback, shrink or reflow.',
            'Human decisions remain open for terminology, Korean title candidate, register, humor, narrative wordplay and presentation.',
            'No INF, JAM, XBE, font or ISO is emitted. No canonical, source asset, catalog, live README or STATUS file is changed or live-doc pinned.',
            'No UI, emulator, process, window, focus, input or app-launch action is performed.',
            'Independent review is pending in this immutable package; later review is a separately bound report, not mutation or human approval.',
        ])
    package['inputs']=dict(inputs)
    doc='\n'.join([
        '# Epilogue and rewards draft package001','',
        'Exact64 parent-authored rows from authored002: original context60 (54 primary +6 menu) plus4 explicitly added explanation/category headings. No Korean prose edits, normalization, automatic reflow or shortening. Historical authored001 is retained, never selected.','',
        'draft.json preserves authored order, notes and revision notes. context.json preserves the entire frozen source context and authored input, all nine whole biographies, EN/FR/DE raw records, logical unit relationships and consumer evidence. Review entries use physical English INF order, explicitly distinct from the authored order.','',
        'Catalog013 has668 unique primary rows and zero overlap with64. The hypothetical union732 is not a catalog append or completion claim. The original context573/74/21 accounting and four context-only labels remain as historical data, explicitly superseded for current package scope.','',
        'PASS:1115-record exact no-op roundtrip; standalone candidate reparses1115 rows in memory, with1051 unselected source rows byte-identical. Controls, digits, internal quotes, per-segment leading/trailing spaces, blank segments and terminal empties are exact.','',
        'The UNLOCK registration adjunct is preserved separately as a qualified correction to the generic dispatch citation. It does not add its four NC strings to this package. Consumer code and configured geometry do not establish Korean glyph coverage, measured font width, layout fit, timing or runtime. No font metrics were computed.','',
        'All new human/wording/presentation/build/distribution/runtime/coverage/layout flags remain false. Independent semantic review is pending. Frozen historical nested evidence retains its own original status without promoting this package.','',
        'No INF/JAM/XBE/font/ISO output. No source, canonical text, old package, catalog or live README/STATUS changes or pins. File-only work; no UI/emulator/process/window/focus/input operations.','',
        'Reproduce from project root:',
        'python -B work/epilogue_rewards_package_001/serialize_package.py --check',
        'python -B work/epilogue_rewards_package_001/test_package.py','',
        'Code/tests and all inputs are frozen before output. Default validates in memory. --check compares all three deliverables byte-for-byte. --write requires all outputs absent and uses exclusive creation plus readback. --freeze refuses any existing freeze or outputs. Drift or missing dependencies fail closed.','',
    ]).encode('utf8')
    for path,pin in inputs.items(): require(sha((root/path).read_bytes())==pin,'Input changed during serialization: '+path)
    return {root/PACKAGE/'draft.json':draft_bytes,root/PACKAGE/'context.json':encoded(package),root/PACKAGE/'README.md':doc},checks


def write_new(outputs):
    require({p.name for p in outputs}=={'draft.json','context.json','README.md'},'Unexpected output set')
    require(len({p.parent.resolve() for p in outputs})==1,'Output parents differ')
    require(not any(p.exists() for p in outputs),'Refusing existing package outputs')
    for path,raw in outputs.items():
        with path.open('xb') as handle: handle.write(raw)
        require(path.read_bytes()==raw,'Output readback differs: '+str(path))


if __name__=='__main__':
    parser=argparse.ArgumentParser();modes=parser.add_mutually_exclusive_group()
    for mode in ('freeze','write','check'): modes.add_argument('--'+mode,action='store_true')
    args=parser.parse_args()
    if args.freeze: print(json.dumps(dict(frozen_code_sha256=freeze_code()),indent=2))
    else:
        outputs,checks=build()
        if args.write: write_new(outputs)
        if args.check: check_existing(outputs)
        print(json.dumps(dict(checks=checks,artifacts={str(p.relative_to(ROOT)):sha(raw) for p,raw in outputs.items()},byte_exact_reproduction_verified=args.check),indent=2))
