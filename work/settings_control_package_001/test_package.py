"""Mechanical contracts. Mutation fixtures never alter source or authored files."""
from pathlib import Path
import copy
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
import serialize_package as p

class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auth=p.strict((p.ROOT/p.AUTH).read_bytes())
        cls.ctx=p.strict((p.ROOT/p.CTX).read_bytes())
        cls.catalog=p.strict((p.ROOT/p.CAT).read_bytes())
        cls.scope=p.expected_scope(cls.ctx)
        cls.proposals=p.validate_author(cls.auth,cls.scope)
        cls.baseline=p.strict((p.ROOT/p.SOURCE).read_bytes())
        cls.rows=cls.baseline['records']
        cls.raw=(p.ROOT/cls.baseline['source_path']).read_bytes()
        cls.xberaw=(p.ROOT/p.XBE).read_bytes()
        cls.xbe=p.Xbe(cls.xberaw)
        sys.path.insert(0,str(p.ROOT/'workspace/scripts'))
        from preflight_draft_text_001 import scan,verify_parse,validate
        cls.scan=staticmethod(scan)
        cls.verify_parse=staticmethod(verify_parse)
        cls.generic_validate=staticmethod(validate)
        cls.parsed={l:p.parse_inf((p.ROOT/('extracted/jam/global_'+l+'/strings.inf')).read_bytes(),l) for l in ['en','fr','de']}
        cls.inputs={path:(p.ROOT/path).read_bytes() for path in cls.ctx['inputs']}
    def text_check(self,source,target,identity='global_en:FIXTURE'):
        return p.check_text(identity,source,target,self.scan)
    def context_check(self,ctx):
        return p.check_context(ctx,self.inputs,self.parsed)
    def test_exact53_positive(self):
        self.assertEqual(len(self.proposals),53)
        self.assertEqual([e['id'] for e in self.auth['entries']],self.scope)
        p.disjoint(self.proposals,self.catalog)
        self.assertEqual(self.context_check(self.ctx),972)
    def test_duplicate_json_property(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            p.strict('{"a":1,"a":2}')
    def test_duplicate_author_id(self):
        a=copy.deepcopy(self.auth);a['entries'][1]=a['entries'][0]
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_missing_author(self):
        a=copy.deepcopy(self.auth);a['entries'].pop()
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_extra_or_replaced_scope(self):
        a=copy.deepcopy(self.auth);a['entries'][0]['id']='global_en:IDS_ACTION_TITLE'
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_reordered_author(self):
        a=copy.deepcopy(self.auth);a['entries'][0],a['entries'][1]=a['entries'][1],a['entries'][0]
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_approval_injection(self):
        for field in ['human_approval','selected_for_build']:
            a=copy.deepcopy(self.auth);a[field]=True
            with self.subTest(field=field),self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_wrong_authored_lineage(self):
        a=copy.deepcopy(self.auth);a['supersedes_authored_file']=p.ORIGINAL_AUTH
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_missing_notes(self):
        a=copy.deepcopy(self.auth);a['notes'].pop()
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_exact_decade_exceptions(self):
        for identity,(source,target,digit) in p.DECADES.items():
            checked=self.text_check(source,target,identity)
            self.assertEqual(checked['numeric_word_decision']['target_digits'],digit)
    def test_decade_wrong_value_or_wording(self):
        for target in ['60년대','50년대 영화','<0.8>50년대','50','오십 년대']:
            with self.subTest(target=target),self.assertRaises(ValueError):
                self.text_check('Fifties',target,'global_en:FILM_EFFECT_50S')
    def test_decade_wrong_source_or_id(self):
        for identity,source in [('global_en:OTHER','Fifties'),('global_en:FILM_EFFECT_50S','Seventies'),('global_en:FILM_EFFECT_70S','Fifties')]:
            with self.subTest(identity=identity,source=source),self.assertRaises(ValueError):
                self.text_check(source,'50년대',identity)
    def test_general_numeric_policy_not_weakened(self):
        for source,target in [('word','word50'),('1','2'),('Controller 4','컨트롤러'),('10 20','20 10')]:
            with self.subTest(source=source),self.assertRaises(ValueError):self.text_check(source,target)
        # Existing shared validator is unchanged and still rejects these two
        # source-number-word conversions. Only this package's exact allowlist acts.
        for source,target,_ in p.DECADES.values():
            with self.assertRaises(ValueError):self.generic_validate(source,target)
    def test_control_prefix_exact(self):
        for target in ['word','word<0.8>','<0.9>word',r'<0.8>word\a']:
            with self.subTest(target=target),self.assertRaises(ValueError):self.text_check('<0.8>word',target)
        self.text_check('<0.8>word','<0.8>다른 말')
    def test_french_only_scale_rejected(self):
        for target in ['<0.8>과하게','<0.9>과하게']:
            with self.assertRaises(ValueError):self.text_check('Gratuitous',target,'global_en:COOL_CAMERA_FULL')
    def test_physical_control_and_unknown_escape(self):
        for target in ['word\nnext',r'word\q','word\tmore','word%more','word{n}']:
            with self.subTest(target=target),self.assertRaises(ValueError):self.text_check('word',target)
    def test_icon_order_and_arguments(self):
        for target in [r'\a\j',r'\j\b',r'\j',r'AB']:
            with self.subTest(target=target),self.assertRaises(ValueError):self.text_check(r'\j\a',target)
    def test_quote_nbsp_segment_space(self):
        for source,target in [('"word"','word'),('word\xa0next','word next'),('word ','word'),(' word','word'),(r'word\n\nnext',r'word\nnext\n')]:
            with self.subTest(source=source),self.assertRaises(ValueError):self.text_check(source,target)
    def test_win_target_binding(self):
        identity='global_en:GAME_WINS_ONE_SUB'
        with self.assertRaises(ValueError):self.text_check('First To Win 1 Round','먼저 1라운드를 이겨라',identity)
        with self.assertRaises(ValueError):self.text_check('First To Win 1 Round','먼저 라운드 2승을 거둬라',identity)
    def test_full_three_language_reparse(self):
        self.assertEqual(self.parsed['en'],self.rows)
        self.assertEqual(sum(len(r) for r in self.parsed.values()),3345)
    def test_source_span_mutation(self):
        row=copy.deepcopy(self.rows[0]);row['raw_line_hex']='00'+row['raw_line_hex'][2:]
        with self.assertRaises(ValueError):p.source_record(self.raw,row)
    def test_source_offset_mutation(self):
        row=copy.deepcopy(self.rows[0]);row['line_offset']+=2
        with self.assertRaises(ValueError):p.source_record(self.raw,row)
    def test_source_decoding_mutation(self):
        row=copy.deepcopy(self.rows[0]);row['raw_value']+='x'
        with self.assertRaises(ValueError):p.source_record(self.raw,row)
    def test_source_duplicate_and_header_mutation(self):
        data=self.raw.replace('[strings]'.encode('utf-16le'),'[changed]'.encode('utf-16le'),1)
        with self.assertRaises(ValueError):p.parse_inf(data,'en')
        rows=copy.deepcopy(self.rows);rows[1]['key']=rows[0]['key']
        with self.assertRaises(ValueError):p.source_record(self.raw,rows[1])
    def test_complete_screen_required(self):
        ctx=copy.deepcopy(self.ctx);ctx['complete_screen_units'].pop()
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_complete_logical_units_required(self):
        ctx=copy.deepcopy(self.ctx);ctx['logical_option_units'].pop()
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_complete_neighbor_records_required(self):
        ctx=copy.deepcopy(self.ctx);ctx['records'].pop()
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_multilingual_protected_source_mutation(self):
        ctx=copy.deepcopy(self.ctx);ctx['records'][0]['languages']['fr']['source']['raw_value']+='x'
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_fes_logical_join_mutation(self):
        ctx=copy.deepcopy(self.ctx);ctx['logical_option_units'][0]['attributes']['text']='OTHER'
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_action_icon_pair_mutation(self):
        ctx=copy.deepcopy(self.ctx);ctx['dynamic_logical_units']['action_panel']['pairs'][0]['source_action_token']=r'\a'
        with self.assertRaises(ValueError):self.context_check(ctx)
    def test_erratum_required(self):
        ctx=copy.deepcopy(self.ctx)
        q=next(x for x in ctx['corrected_full_training_context']['semantic_questions'] if x['id']=='taunt_threshold')
        q['evidence_keys']=['IDS_INSTRUCT_VAR_LAM_3']
        with self.assertRaisesRegex(ValueError,'erratum'):self.context_check(ctx)
    def test_noop_and_exact_untouched1062(self):
        out,plan=p.recompose(self.raw,self.rows,{},self.scan)
        self.assertEqual(out,self.raw)
        self.assertEqual(self.verify_parse(out,self.rows,{},plan),1115)
        out,plan=p.recompose(self.raw,self.rows,self.proposals,self.scan)
        self.assertEqual(self.verify_parse(out,self.rows,self.proposals,plan),1062)
        self.assertEqual(len(p.parse_inf(out,'en')),1115)
    def test_reparse_unselected_mutation(self):
        out,plan=p.recompose(self.raw,self.rows,self.proposals,self.scan)
        data=bytearray(out);row,start,size=next(t for t in plan if t[0]['id'] not in self.proposals)
        data[start+len(row['prefix'].encode('utf-16le'))]^=1
        with self.assertRaises(ValueError):self.verify_parse(bytes(data),self.rows,self.proposals,plan)
    def test_overlapping_spans(self):
        rows=copy.deepcopy(self.rows);rows[1]['line_offset']=rows[0]['line_offset']
        with self.assertRaises(ValueError):p.recompose(self.raw,rows,self.proposals,self.scan)
    def test_unknown_proposal(self):
        with self.assertRaises(ValueError):p.recompose(self.raw,self.rows,{'OTHER':'x'},self.scan)
    def test_catalog_overlap(self):
        c=copy.deepcopy(self.catalog);c['records'][0]['id']=self.scope[0]
        with self.assertRaisesRegex(ValueError,'overlap'):p.disjoint(self.proposals,c)
    def test_catalog_incomplete(self):
        c=copy.deepcopy(self.catalog);c['records'].pop()
        with self.assertRaises(ValueError):p.disjoint(self.proposals,c)
    def test_consumer_rechecks(self):
        checks=p.check_consumers(self.ctx,self.xbe)
        self.assertEqual((checks['new_ranges_decoded'],checks['dynamic_ranges_decoded'],checks['inherited_ranges_rechecked']),(15,21,189))
    def test_mutated_consumer_code(self):
        data=bytearray(self.xberaw);data[self.xbe.offset(0x154be0,1)]^=1
        with self.assertRaises(ValueError):p.check_consumers(self.ctx,p.Xbe(bytes(data)))
    def test_mutated_dynamic_code(self):
        data=bytearray(self.xberaw);data[self.xbe.offset(0x13f740,1)]^=1
        with self.assertRaises(ValueError):p.check_consumers(self.ctx,p.Xbe(bytes(data)))
    def test_mutated_pointer(self):
        data=bytearray(self.xberaw);data[self.xbe.offset(0x360274,1)]^=1
        with self.assertRaises(ValueError):p.check_consumers(self.ctx,p.Xbe(bytes(data)))
    def test_mutated_instruction_claim(self):
        ctx=copy.deepcopy(self.ctx);ctx['bounded_instruction_evidence'][0]['instructions'][0]['mnemonic']='nop'
        with self.assertRaises(ValueError):p.check_consumers(ctx,self.xbe)
    def test_unbacked_address(self):
        with self.assertRaises(ValueError):self.xbe.at(0xdeadbeef,4)
    def test_frozen_input_drift(self):
        with self.assertRaises(ValueError):p.pinned(b'new',p.sha(b'old'),'fixture')
    def test_authored_prose_mutation_hash_rejected(self):
        a=copy.deepcopy(self.auth);a['entries'][0]['draft_text']+='!'
        with self.assertRaises(ValueError):p.pinned(p.encoded(a),p.PINS[p.AUTH],p.AUTH)
    def test_no_live_document_pins(self):
        manifest=p.pin_manifest()
        self.assertNotIn('README.md',manifest['inputs'])
        self.assertNotIn('docs/STATUS.md',manifest['inputs'])
        self.assertTrue(set(p.CODE)<=set(manifest['inputs']))
    def test_create_only_and_allowlist(self):
        with tempfile.TemporaryDirectory(prefix='test-',dir=p.HERE) as t:
            d=Path(t);data={'draft.json':b'{}','context.json':b'{}'}
            p.write_new(data,d);p.check_existing(data,d)
            before={f.name:f.read_bytes() for f in d.iterdir()}
            with self.assertRaises(ValueError):p.write_new(data,d)
            self.assertEqual(before,{f.name:f.read_bytes() for f in d.iterdir()})
            with self.assertRaises(ValueError):p.write_new({'strings.inf':b'asset'},d)
            with self.assertRaises(ValueError):p.write_new({'../escape.json':b'{}','context.json':b'{}'},d)
    def test_partial_existing_refused_before_any_write(self):
        with tempfile.TemporaryDirectory(prefix='test-',dir=p.HERE) as t:
            d=Path(t);(d/'context.json').write_bytes(b'old')
            with self.assertRaises(ValueError):p.write_new({'draft.json':b'new','context.json':b'new'},d)
            self.assertFalse((d/'draft.json').exists())
            self.assertEqual((d/'context.json').read_bytes(),b'old')
    def test_reproduction_drift_detected(self):
        with tempfile.TemporaryDirectory(prefix='test-',dir=p.HERE) as t:
            d=Path(t);(d/'draft.json').write_bytes(b'old')
            with self.assertRaises(ValueError):p.check_existing({'draft.json':b'new'},d)
    def test_complete_frozen_build(self):
        frozen=None if (p.HERE/'frozen_code.json').exists() else p.freeze(write=False)
        outputs,checks=p.build(frozen_raw=frozen)
        self.assertEqual(checks['unchanged_records'],1062)
        self.assertEqual(checks['source_only_primary_rows'],29)
        self.assertEqual(set(outputs),{'draft.json','context.json'})
        ctx=p.strict(outputs['context.json']);draft=p.strict(outputs['draft.json'])
        self.assertEqual(draft['entries'],self.auth['entries'])
        self.assertEqual(ctx['exact_authored_input'],self.auth)
        self.assertEqual(ctx['exact_source_context'],self.ctx)
        self.assertEqual(len(ctx['numeric_policy']['exact_exceptions']),2)
        self.assertFalse(ctx['numeric_policy']['generic_numeric_relaxation'])
        self.assertTrue(all(e['draft_text'] is None and e['counted_as_translated'] is False and e['approved_release_exclusion'] is False for e in ctx['source_only_primary_records']))
        self.assertTrue(all(not ctx[k] and not draft[k] for k in p.FLAGS))
        self.assertNotIn('global_en:IDS_GAMEPLAY_BUTTON_ALLOW_ZOOM',self.proposals)
        if (p.HERE/'draft.json').exists():p.check_existing(outputs)

if __name__=='__main__':
    unittest.main(verbosity=2)
