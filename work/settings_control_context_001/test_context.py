"""Source-bound checks and in-memory negative tests. Never writes game data."""
import copy, json, re, unittest
import build_context as c

class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=c.build();cls.rows={x['key']:x for x in cls.d['records']}
    def mutated(self,fn):
        d=copy.deepcopy(self.d);fn(d)
        with self.assertRaises(ValueError):c.validate(d)
    def row(self,d,k):return next(x for x in d['records'] if x['key']==k)
    def test_01_denominator(self):
        self.assertEqual(len(self.d['scope']['primary_keys_in_source_order']),82)
        self.assertEqual(len(self.d['records']),324)
    def test_02_source_order(self):
        self.assertEqual([x['source_record_index'] for x in self.d['records']],sorted(x['source_record_index'] for x in self.d['records']))
    def test_03_language_rows(self):
        for x in self.d['records']:
            for lang,row in x['languages'].items():
                s=row['source'];raw=(c.ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes()
                self.assertEqual(raw[s['line_offset']:s['line_offset']+s['line_size']].hex(),s['raw_line_hex'])
    def test_04_scope_excludes_only_current_titles(self):
        self.assertEqual(self.d['scope']['already_current_requested_keys'],['FILM_EFFECT_TITLE','COOL_CAMERA_TITLE'])
    def test_05_config_enum(self):
        self.assertEqual(self.d['enum_declarations']['CONTROLLER_CONFIG']['tokens'],['CONTROLLER_CONFIG_ONE','CONTROLLER_CONFIG_TWO','CONTROLLER_CONFIG_THREE'])
        self.assertEqual([self.rows['CONTROLLER_CONFIG_'+n]['languages']['en']['source']['raw_value'] for n in ['ONE','TWO','THREE','FOUR']],list('ABCD'))
    def test_06_stinky_is_declared(self):
        self.assertEqual(self.d['enum_declarations']['COMBAT_RULE']['tokens'][2],'COMBAT_RULE_STINKY')
        self.assertNotIn('COMBAT_RULE_STINKY',self.rows)
    def test_07_combat_numeric_branch(self):
        for i in range(8):
            target=c.dw(0x154f70+i*4)
            if target==0x154f64:actual=''
            else:
                ds=c.dis(target,target+14);mov=next(j for j in ds if j.mnemonic=='mov' and j.op_str.startswith('ebx, '));actual=c.string(int(mov.op_str.split(', ')[1],16))
            self.assertEqual(actual,c.subtitle_model('COMBAT_RULE',i))
    def test_08_win_numeric_branch(self):
        for i in range(5):
            target=c.dw(0x154f90+i*4);ds=c.dis(target,target+14)
            mov=next(j for j in ds if j.mnemonic=='mov' and j.op_str.startswith('ebx, '))
            self.assertEqual(c.string(int(mov.op_str.split(', ')[1],16)),c.subtitle_model('NUMBER_OF_WINS',i))
    def test_09_speed_numeric_branch(self):
        for i in range(7):
            target=c.dw(0x154fa4+i*4);ds=c.dis(target,target+14)
            mov=next(j for j in ds if j.mnemonic=='mov' and j.op_str.startswith('ebx, '))
            self.assertEqual(c.string(int(mov.op_str.split(', ')[1],16)),c.subtitle_model('BatGameSpeed',i))
            self.assertEqual(c.subtitle_model('BatGameSpeed',i),c.subtitle_model('ChaGameSpeed',i))
    def test_10_boolean_identical_prose_distinct_keys(self):
        for stem in ['IDS_POWER_UP','IDS_ZOOM_CAMERA','IDS_ANG_WU_DIRECT']:
            for lang in ['en','fr','de']:
                self.assertEqual(self.rows[stem+'_YES_SUB']['languages'][lang]['source']['raw_value'],self.rows[stem+'_NO_SUB']['languages'][lang]['source']['raw_value'])
    def test_11_invalid_dispatch_values(self):
        for p in self.d['subtitle_producer']['mappings']:
            for n in [-1,99,2**31]:self.assertEqual(c.subtitle_model(p,n),'')
        self.assertEqual(c.subtitle_model('UnrelatedGameSpeedProperty',3),'GAME_SPEED_NORMAL_SUB')
        self.assertEqual(c.subtitle_model('GAME_SPEED',3),'')
    def test_12_held_units(self):
        for k in ['IDS_ACTION_TITLE','CONTROLLER_CONFIG_FOUR','COMBAT_RULE_STINKY_SUB','FILM_EFFECT_50S_SUB','IDS_SOUND_SUBTITLE_MUSIC','IDS_FINALCUT_SUBTITLE_EFFECTS','IDS_MUSIC_KUNG_FU_CHAOS']:
            self.assertEqual(self.rows[k]['semantic_context_status'],'held_for_identified_question')
    def test_13_empty_heading_search_is_bounded(self):
        self.assertEqual(self.rows['IDS_ACTION_TITLE']['exact_XBE_key_occurrences'],[])
        self.assertEqual(self.rows['IDS_ACTION_TITLE']['bounded_exact_text_references'],[])
        self.assertTrue(self.d['bounded_text_search']['negative_results_are_not_nonuse'])
    def test_14_menu_completeness(self):
        self.assertEqual(len(self.d['complete_screen_units']),12)
        for screen in self.d['complete_screen_units']:
            for tag in screen['tags']:
                for field in ['text','subtitle','title','positivebuttontext','negativebuttontext']:
                    k=tag['attributes'].get(field)
                    if k and (k.startswith('IDS_') or k.startswith('CONTROLLER_')):self.assertIn(k,self.rows)
    def test_15_source_constants_preserved(self):
        self.assertEqual(self.rows['FILM_EFFECT_80S']['languages']['en']['source']['raw_value'],'None')
        self.assertEqual(self.rows['COOL_CAMERA_FULL']['languages']['en']['source']['raw_value'],'Gratuitous')
        self.assertEqual(self.rows['FILM_EFFECT_UNLOCK']['languages']['en']['source']['raw_value'][:5],'<0.8>')
    def test_16_film_reward_is_title(self):
        f=self.d['film_unlock'];self.assertEqual((f['index'],f['title_style'],f['title_key']),(29,39,'FILM_EFFECT_UNLOCK'))
        self.assertEqual(c.string(c.dw(0x35e46c+8)),'FILM_EFFECT_UNLOCK')
        self.assertEqual(c.string(c.dw(0x35e46c+16)),'LOCK_OPTION_FILM_FILTERS_S')
    def test_17_training_context_with_absence(self):
        t=self.d['corrected_full_training_context'];self.assertEqual(len(t['record_keys']),200)
        self.assertEqual(len(t['absent_keys_preserved']),11)
        self.assertEqual(len([k for k in t['record_keys'] if k in self.rows]),189)
    def test_18_taunt_erratum(self):
        q=next(x for x in self.d['corrected_full_training_context']['semantic_questions'] if x['id']=='taunt_threshold')
        self.assertIn('IDS_INSTRUCT_VAR_NINJA_3',q['evidence_keys']);self.assertNotIn('IDS_INSTRUCT_VAR_LAM_3',q['evidence_keys'])
        self.assertIn('FIVE Taunts',self.rows['IDS_INSTRUCT_VAR_NINJA_3']['languages']['en']['source']['raw_value'])
        self.assertIn('10 lives',self.rows['IDS_INSTRUCT_VAR_LAM_3']['languages']['en']['source']['raw_value'])
    def test_19_dynamic_tables(self):
        d=self.d['dynamic_routes']['report'];tables={x['name']:x for x in d['tables']}
        labels=[c.string(c.dw(0x360274+i*4)) for i in range(10)]
        icons=[c.string(c.dw(0x36029c+i*4)) for i in range(10)]
        self.assertEqual([x.replace('IDS_ACTION_','IDS_ACTION_BUTT_',1) for x in labels],icons)
        self.assertEqual([self.rows[k]['languages']['en']['source']['raw_value'] for k in icons],['\\'+x for x in 'jahfsrgbtx'])
        self.assertEqual(len(d['ranges']),21)
    def test_20_dynamic_source_bytes(self):
        d=self.d['dynamic_routes']['report']
        for r in d['ranges']:self.assertEqual(c.blob(int(r['start_va'],16),len(bytes.fromhex(r['raw_hex']))).hex(),r['raw_hex'])
        for r in d['tables']:self.assertEqual(c.blob(int(r['va'],16),len(bytes.fromhex(r['raw_hex']))).hex(),r['raw_hex'])
    def test_21_styles(self):
        styles={x['name']:x['source']['text'] for x in self.d['style_definitions']}
        self.assertIn('FONT_SIMPLE',styles['STYLE_SUBTITLE'])
        for k in ['STYLE_TOGGLE_TITLE','STYLE_TOGGLE_TITLE_SELECT','STYLE_TOGGLE_VALUE','STYLE_TOGGLE_VALUE_SELECT','STYLE_CONTROL_ACTION','STYLE_UNLOCK_LARGE']:self.assertIn('FONT_ORNATE',styles[k])
    def test_22_sources_unchanged(self):
        for p,h in self.d['inputs'].items():self.assertEqual(c.sha((c.ROOT/p).read_bytes()),h)
    def test_23_negative_count(self):self.mutated(lambda d:d['summary'].__setitem__('primary_unselected_records',81))
    def test_24_negative_duplicate(self):self.mutated(lambda d:d['scope']['primary_keys_in_source_order'].__setitem__(0,d['scope']['primary_keys_in_source_order'][1]))
    def test_25_negative_source_prose(self):self.mutated(lambda d:self.row(d,'GAME_SPEED_NORMAL_SUB')['languages']['en']['source'].__setitem__('raw_value','Changed'))
    def test_26_negative_source_bytes(self):self.mutated(lambda d:self.row(d,'IDS_ACTION_JUMP')['languages']['fr']['source'].__setitem__('raw_line_hex','00'))
    def test_27_negative_current_overlap(self):self.mutated(lambda d:self.row(d,'IDS_ACTION_JUMP').__setitem__('current_draft',{}))
    def test_28_negative_pending_overlap(self):self.mutated(lambda d:d['summary'].__setitem__('primary_overlap_with_pending',1))
    def test_29_negative_config4(self):self.mutated(lambda d:d['enum_declarations']['CONTROLLER_CONFIG']['tokens'].append('CONTROLLER_CONFIG_FOUR'))
    def test_30_negative_stinky_exclusion(self):self.mutated(lambda d:d['enum_declarations']['COMBAT_RULE']['tokens'].__setitem__(2,'COMBAT_RULE_MOJO'))
    def test_31_negative_subtitle_mapping(self):self.mutated(lambda d:d['subtitle_producer']['mappings']['KungFuFilmSimulator'][2].__setitem__('key','FILM_EFFECT_70S_SUB'))
    def test_32_negative_taunt_citation(self):self.mutated(lambda d:next(x for x in d['corrected_full_training_context']['semantic_questions'] if x['id']=='taunt_threshold').__setitem__('evidence_keys',['IDS_INSTRUCT_VAR_LAM_3']))
    def test_33_negative_order(self):self.mutated(lambda d:d['scope']['primary_keys_in_source_order'].reverse())
    def test_34_negative_runtime_claim(self):self.mutated(lambda d:d.__setitem__('runtime_verified',True))
    def test_35_negative_translation_promotion(self):self.mutated(lambda d:self.row(d,'COMBAT_RULE_STINKY_SUB').__setitem__('translation_eligible',True))
    def test_36_negative_context_promotion(self):self.mutated(lambda d:self.row(d,'IDS_ACTION_TITLE').__setitem__('semantic_context_status','ready'))
    def test_37_exact_serialize_reproduction(self):
        for p,raw in c.outputs(self.d).items():
            if p.exists():self.assertEqual(p.read_bytes(),raw)

if __name__=='__main__':unittest.main(verbosity=2)
