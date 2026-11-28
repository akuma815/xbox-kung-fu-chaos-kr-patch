"""Positive/adversarial packaging contracts. Mutations and output fixtures stay in memory."""
from pathlib import Path
import copy
import io
import unittest
from unittest.mock import patch
import serialize_package as p


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out,cls.checks=p.build()
        cls.ctx=p.strict(cls.out[p.HERE/'context.json'])
        cls.draft=p.strict(cls.out[p.HERE/'draft.json'])
        cls.author=p.strict((p.ROOT/p.AUTH).read_bytes())
        cls.source_ctx=p.strict((p.ROOT/p.CONTEXT).read_bytes())
        cls.base=p.strict((p.ROOT/p.SOURCE).read_bytes())
        cls.raw=(p.ROOT/cls.base['source_path']).read_bytes()
        cls.rows=cls.base['records']
        cls.proposals={e['id']:e['draft_text'] for e in cls.author['entries']}
        cls.catalog=p.strict((p.ROOT/p.CATALOG).read_bytes())
        cls.settings=p.strict((p.ROOT/p.SETTINGS).read_bytes())
        cls.rewards=p.strict((p.ROOT/p.REWARDS).read_bytes())

    def bad_read(self,target,transform,expected='Pinned input changed'):
        original=Path.read_bytes;wanted=p.ROOT/target
        def read(q):
            raw=original(q)
            return transform(raw) if q==wanted else raw
        with patch.object(Path,'read_bytes',new=read):
            with self.assertRaisesRegex(ValueError,expected):p.build()

    def test_01_exact_authored_prose_notes_and_order(self):
        self.assertEqual(self.draft['entries'],self.author['entries'])
        self.assertEqual(self.draft['notes'],self.author['notes'])
        self.assertEqual(self.ctx['exact_authored_input'],self.author)
        self.assertEqual(self.ctx['authored_order'],list(self.proposals))
        for e in self.ctx['entries']:
            self.assertEqual(e['exact_authored_text'],self.author['entries'][e['authored_entry_index']]['draft_text'])

    def test_02_complete_source_context(self):
        self.assertEqual(self.ctx['exact_source_context'],self.source_ctx)
        self.assertEqual(len(self.source_ctx['gameplay_source_context_units']),23)
        self.assertEqual(len(self.source_ctx['supporting_source_records']),259)
        self.assertEqual(len(self.source_ctx['full_functional_screens']),141)
        self.assertEqual(set(x for u in self.ctx['logical_units'] for x in u['authored_ids']),set(self.proposals))

    def test_03_five_source_only_never_translated(self):
        self.assertEqual(self.draft['source_only_keys'],list(p.SOURCE_ONLY))
        self.assertEqual([e['key'] for e in self.ctx['source_only_records']],list(p.SOURCE_ONLY))
        for e in self.ctx['source_only_records']:
            self.assertNotIn(e['id'],self.proposals)
            self.assertIsNone(e['new_translation'])
            self.assertFalse(e['selected_for_build'])
        self.assertEqual(self.ctx['denominator']['approved_exclusions'],0)

    def test_04_scope_disjoint_and_exact_counts(self):
        all_ids=[set(self.proposals),{r['id'] for r in self.catalog['records']},{r['id'] for r in self.settings['entries']},{r['id'] for r in self.rewards['entries']}]
        self.assertEqual([len(s) for s in all_ids],[65,753,53,93])
        self.assertEqual(len(set.union(*all_ids)),964)

    def test_05_all_current_catalog_wordings_bound(self):
        self.assertEqual(self.ctx['terminology_baseline']['records'],self.catalog['records'])
        prior=next(r for r in self.catalog['records'] if r['id']=='global_en:IDS_INSTRUCT_VAR_CHIKI_3')
        self.assertEqual(self.proposals['global_en:STAT_LIVES_GAINED'],'라이프 업')
        self.assertIn('라이프 업',prior['draft_text'])

    def test_06_noop_and_candidate_raw_rows(self):
        self.assertEqual(p.recompose(self.raw,self.rows,{}),self.raw)
        candidate=p.recompose(self.raw,self.rows,self.proposals)
        self.assertEqual(p.verify_reparse(candidate,self.rows,self.proposals),1050)
        self.assertEqual(p.sha(candidate),self.checks['simulation_sha256'])
        # Independent physical-line comparison, not a call to the producer parser.
        old=self.raw[2:].decode('utf-16le').split('\r\n')
        new=candidate[2:].decode('utf-16le').split('\r\n')
        self.assertEqual(len(old),len(new));self.assertEqual(old[0],new[0])
        unchanged=0
        for source_line,new_line,row in zip(old[1:],new[1:],self.rows):
            if row['id'] not in self.proposals:
                self.assertEqual(source_line,new_line);unchanged+=1
            else:self.assertEqual(new_line,row['prefix']+self.proposals[row['id']]+row['suffix'][:-2])
        self.assertEqual(unchanged,1050)

    def test_07_raw_multilingual_context_spans(self):
        for joined in self.source_ctx['entries']+self.source_ctx['supporting_source_records']:
            self.assertEqual(set(joined['languages']),{'en','fr','de'})
            for row in joined['languages'].values():
                data=(p.ROOT/row['source_path']).read_bytes()
                self.assertEqual(data[row['line_offset']:row['line_offset']+row['line_size']].hex(),row['raw_line_hex'])
                self.assertEqual((row['prefix']+row['raw_value']+row['suffix']).encode('utf-16le').hex(),row['raw_line_hex'])

    def test_08_all_new_flags_false(self):
        for obj in [self.draft,self.ctx,self.checks,*self.ctx['entries'],*self.ctx['logical_units'],*[e['mechanical_checks'] for e in self.ctx['entries']]]:
            for key in p.FALSE_FLAGS:self.assertIs(obj[key],False)
        self.assertEqual(self.ctx['independent_review_status'],'pending')
        for key in ('INF_emitted','JAM_emitted','ISO_emitted','font_metrics_computed'):
            self.assertFalse(self.checks[key])

    def test_09_six_literal_percent_labels(self):
        ids={e['id'] for e in self.ctx['entries'] if '%' in e['source_record']['raw_value']}
        self.assertEqual(len(ids),6)
        self.assertEqual(ids,set(self.checks['literal_percent_label_ids']))
        self.assertEqual(self.checks['literal_percent_glyphs'],6)
        self.assertNotIn('global_en:IDS_PERCENTAGE',ids)
        self.assertEqual(p.check_text('Gold %','황금 %')['segment_percent_counts'],[1])
        for source,target in [('Gold %','황금'),('Gold','황금 %'),('a%\\nb','가\\n나%')]:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)

    def test_10_champion_rows_numbers_and_columns(self):
        e=next(e for e in self.ctx['entries'] if e['id']=='global_en:IDS_CHAMP_INTRO')
        a=e['source_record']['raw_value'].split('\\n');b=e['exact_authored_text'].split('\\n')
        self.assertEqual(len(a),11);self.assertEqual(len(b),11)
        self.assertEqual([i for i,s in enumerate(b) if s==''],[3,6,8])
        self.assertEqual(b[5],'1위 = 5점       2위 = 3점       3위 = 1점')
        self.assertEqual(b[10],'1위 = 3점       2위 = 1점')
        with self.assertRaises(ValueError):p.check_text(a[5],b[5].replace('       ','      ',1))
        with self.assertRaises(ValueError):p.check_text(a[5],b[5].replace('=',':',1))

    def test_11_training_terminal_empty_and_literal_suffix(self):
        t=self.proposals['global_en:NC_TRAINING_FAILURE']
        self.assertTrue(t.endswith('\\n'));self.assertEqual(len(t.split('\\n')),5)
        self.assertEqual(self.proposals['global_en:IDS_STARS_OUT_OF'],'(5.0점 만점)')
        close=[self.proposals['global_en:CHAMP_CLOSE_'+x] for x in ('MINUS_TWO','MINUS_ONE','ONE','TWO')]
        self.assertEqual(close,['목숨 두 개 감소','목숨 한 개 감소','보너스 목숨 한 개','보너스 목숨 두 개'])

    def test_12_byte_exact_reproduction(self):
        out,checks=p.build();self.assertEqual(out,self.out);self.assertEqual(checks,self.checks)
        if (p.HERE/'draft.json').exists():p.check_existing(out)

    def test_13_no_live_document_pins(self):
        self.assertNotIn('README.md',p.PINS);self.assertNotIn('docs/STATUS.md',p.PINS)
        self.assertEqual(set(p.PINS)-set(self.ctx['inputs']),set())

    def test_14_author_missing_duplicate_unknown_reorder(self):
        mutations=[lambda a:a['entries'].pop(),lambda a:a['entries'].__setitem__(-1,copy.deepcopy(a['entries'][-2])),lambda a:a['entries'][0].__setitem__('id','global_en:UNKNOWN'),lambda a:a['entries'].reverse()]
        for change in mutations:
            a=copy.deepcopy(self.author);change(a)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)

    def test_15_author_metadata_and_source_only(self):
        for field,value in [('human_approval',True),('selected_for_build',True),('context_sha256','0'*64),('source_only_keys',[])]:
            a=copy.deepcopy(self.author);a[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)

    def test_16_partial_source_context_rejected(self):
        for change in [lambda c:c['entries'].pop(),lambda c:c['gameplay_source_context_units'].pop(),lambda c:c['supporting_source_records'].pop(),lambda c:c['full_functional_screens'].pop(),lambda c:c['scope'].__setitem__('total',69),lambda c:c.__setitem__('runtime_verified',True)]:
            c=copy.deepcopy(self.source_ctx);change(c)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_authoring(self.author,c)

    def test_17_catalog_and_pending_overlap(self):
        for index in range(3):
            values=[copy.deepcopy(self.catalog),copy.deepcopy(self.settings),copy.deepcopy(self.rewards)]
            rows=values[index]['records' if index==0 else 'entries'];rows[0]['id']=next(iter(self.proposals))
            with self.subTest(index=index),self.assertRaises(ValueError):p.validate_scopes(*values,self.proposals)
        c=copy.deepcopy(self.catalog);c['records'][-1]=c['records'][0]
        with self.assertRaises(ValueError):p.validate_scopes(c,self.settings,self.rewards,self.proposals)

    def test_18_controls_empty_rows_raw_and_markup(self):
        cases=[('a\\nb','ab'),('a','a\\n'),('a\\nb','a\\tb'),('a\\n\\nb','a\\nb'),('a\\nb\\n','a\\nb'),('a\\nb','a\\n\\n'),('a','a\\')]
        for source,target in cases:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)
        for target in ['a\nb','a\rb','a\tb','a\x00b','a\u2028b','a\u2029b','a\u0085b','\ud800','a<0.9>','a{b}']:
            with self.subTest(target=repr(target)),self.assertRaises((ValueError,UnicodeEncodeError)):p.check_text('source',target)

    def test_19_numeric_sequence(self):
        for target in ['a2','a11','a1 b3','a2 b1']:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text('source1 source2',target)
        self.assertEqual(p.check_text('a1\\nb2','x\\n1y2')['decimal_sequence'],['1','2'])

    def test_20_quotes_and_segment_spaces(self):
        for source,target in [('"s"','x'),('"s"\\nt','x\\n"y"'),('s','"x"'),(' s','x'),('s ','x'),('a\\n b','x\\ny'),('a \\nb','x\\ny '),('a\xa0','x'),('a\\n\\nb','x\\ny\\nz'),('a\\n','x')]:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)

    def test_21_strict_json(self):
        for raw in ['{"id":1,"id":2}','{"x":NaN}','{"x":Infinity}','{"x":-Infinity}']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):p.strict(raw)

    def test_22_baseline_order_raw_missing(self):
        for change in [lambda b:b['records'].reverse(),lambda b:b['records'][0].__setitem__('raw_value','altered'),lambda b:b['records'].pop(),lambda b:b.__setitem__('source_sha256','0'*64)]:
            b=copy.deepcopy(self.base);change(b)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_baseline(b,self.raw)

    def test_23_source_overlap_raw_span_unknown_id(self):
        for change in [lambda r:r[1].__setitem__('line_offset',r[0]['line_offset']),lambda r:r[0].__setitem__('raw_line_hex','00'),lambda r:r[0].__setitem__('line_size',len(self.raw)+2)]:
            rows=copy.deepcopy(self.rows);change(rows)
            with self.subTest(change=change),self.assertRaises(ValueError):p.recompose(self.raw,rows,{})
        with self.assertRaises(ValueError):p.recompose(self.raw,self.rows,{'global_en:UNKNOWN':'x'})

    def test_24_parser_bom_duplicate_and_bad_suffix(self):
        line=bytes.fromhex(self.rows[0]['raw_line_hex'])
        for raw in [self.raw[2:],self.raw+line,self.raw+b'\x00\x00']:
            with self.subTest(length=len(raw)),self.assertRaises(ValueError):p.parse_inf(raw)

    def test_25_reparse_untouched_mutation(self):
        rows=copy.deepcopy(self.rows);rows[0]['raw_line_hex']='00'
        with self.assertRaisesRegex(ValueError,'Untouched'):p.verify_reparse(self.raw,rows,{})

    def test_26_pinned_inputs_drift(self):
        for name in (p.AUTH,p.SOURCE,p.CONTEXT,p.CATALOG,p.SETTINGS,p.REWARDS,'workspace/text/translation/ko_strings.json',p.TRACE+'adjunct_001.json',p.TRACE+'report.md'):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')

    def test_27_code_and_test_drift(self):
        for name in (p.SELF,p.TEST):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b'\n')

    def test_28_missing_input(self):
        original=Path.read_bytes
        def read(q):
            if q==p.ROOT/p.AUTH:raise FileNotFoundError(q)
            return original(q)
        with patch.object(Path,'read_bytes',new=read),self.assertRaises(FileNotFoundError):p.build()

    def test_29_freeze_pin_set_tamper(self):
        def mutate(raw):
            obj=p.strict(raw);obj['input_pins_sha256']='0'*64;return p.encoded(obj)
        self.bad_read(p.FREEZE,mutate,'Frozen input pin set differs')

    def test_30_mid_build_drift(self):
        original=Path.read_bytes;calls=0
        def read(q):
            nonlocal calls
            raw=original(q)
            if q==p.ROOT/p.AUTH:
                calls+=1
                if calls>1:return raw+b' '
            return raw
        with patch.object(Path,'read_bytes',new=read),self.assertRaisesRegex(ValueError,'Input changed during'):p.build()

    def test_31_create_only_guard(self):
        out={p.HERE/q:b'x' for q in ('draft.json','context.json','README.md')}
        with patch.object(Path,'exists',return_value=True),patch.object(Path,'open') as op:
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.write_new(out)
            op.assert_not_called()
        with self.assertRaises(ValueError):p.write_new({p.HERE/'strings.inf':b'x'})

    def test_32_exclusive_creation_readback_and_equality(self):
        buffers={};out={p.HERE/q:q.encode() for q in ('draft.json','context.json','README.md')}
        class Buffer(io.BytesIO):
            def close(self):pass
        def op(q,mode):
            self.assertEqual(mode,'xb');self.assertNotIn(q,buffers)
            buffers[q]=Buffer();return buffers[q]
        with patch.object(Path,'exists',return_value=False),patch.object(Path,'open',new=op),patch.object(Path,'read_bytes',new=lambda q:buffers[q].getvalue()):
            p.write_new(out);p.check_existing(out)
            wrong=dict(out);wrong[p.HERE/'draft.json']=b'wrong'
            with self.assertRaisesRegex(ValueError,'Regeneration differs'):p.check_existing(wrong)

    def test_33_freeze_existing_refused(self):
        with patch.object(Path,'exists',return_value=True),patch.object(Path,'open') as op:
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.freeze_code()
            op.assert_not_called()

    def test_34_multilingual_record_defects(self):
        parsed=p.parse_inf(self.raw);tables={'en':{r['key']:(i+1,r) for i,r in enumerate(parsed)}}
        row=self.source_ctx['entries'][0]['languages']['en']
        p.verify_record(row,'en',tables)
        for field,value in [('id','global_fr:'+row['key']),('physical_order',0),('line_offset',0),('raw_value','different'),('raw_line_hex','00'),('raw_line_sha256','0'*64),('raw_value_hex','00'),('literal_newline_segments',[]),('controls',[dict(character_offset=0,token='x')])]:
            r=copy.deepcopy(row);r[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):p.verify_record(r,'en',tables)

    def test_35_source_assets_and_terminology_dependency_drift(self):
        paths=[f'extracted/jam/global_{lang}/strings.inf' for lang in ('en','fr','de')]
        paths += ['extracted/jam/global_en/fontstyle.txt',self.source_ctx['full_functional_screens'][0]['path']]
        paths += [next(r['draft_path'] for r in self.catalog['records'] if r['id']=='global_en:IDS_INSTRUCT_VAR_CHIKI_3')]
        for name in paths:
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')


if __name__=='__main__':unittest.main(verbosity=2)
