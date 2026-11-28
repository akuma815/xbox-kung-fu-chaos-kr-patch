"""Positive and adversarial mechanical tests; no source/game mutation or semantic approval."""
from pathlib import Path
import copy
import json
import sys
import tempfile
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

    def bad_read(self,target,transform,expected='Pinned input changed'):
        original=Path.read_bytes;wanted=p.ROOT/target
        def read(q):
            raw=original(q)
            return transform(raw) if q==wanted else raw
        with patch.object(Path,'read_bytes',new=read):
            with self.assertRaisesRegex(ValueError,expected):p.build()

    def test_01_exact_authoring(self):
        self.assertEqual(self.draft['entries'],self.author['entries'])
        self.assertEqual(self.draft['notes'],self.author['notes'])
        self.assertEqual(self.draft['revision_notes'],self.author['revision_notes'])
        self.assertEqual(self.ctx['exact_authored_input'],self.author)
        for e in self.ctx['entries']:
            self.assertEqual(e['exact_authored_text'],self.author['entries'][e['authored_entry_index']]['draft_text'])

    def test_02_whole_context(self):
        self.assertEqual(self.ctx['exact_source_context'],self.source_ctx)
        self.assertEqual(len(self.ctx['exact_source_context']['whole_current_biographies']),9)
        self.assertEqual(len([u for u in self.ctx['logical_units'] if u['kind']=='whole_actor_narrative_and_rewards']),9)
        self.assertEqual(set(x for u in self.ctx['logical_units'] for x in u['authored_ids']),set(self.proposals))
        self.assertEqual(len(self.ctx['consumer_adjuncts']),2)

    def test_03_scope_and_orders(self):
        self.assertEqual(len(self.ctx['entries']),64)
        self.assertEqual(sum(e['scope']=='original_context60' for e in self.ctx['entries']),60)
        self.assertEqual(sum(e['scope']=='parent_explicit_addition4' for e in self.ctx['entries']),4)
        self.assertEqual(self.ctx['authored_order'],list(self.proposals))
        self.assertEqual(self.ctx['physical_source_order'],[r['id'] for r in self.rows if r['id'] in self.proposals])
        self.assertNotEqual(self.ctx['authored_order'],self.ctx['physical_source_order'])
        self.assertFalse(set(self.proposals)&{r['id'] for r in self.catalog['records']})
        self.assertEqual(len(self.catalog['records']),668)

    def test_04_exact_noop_and_candidate(self):
        self.assertEqual(p.recompose(self.raw,self.rows,{}),self.raw)
        self.assertEqual(p.verify_reparse(self.raw,self.rows,{}),1115)
        candidate=p.recompose(self.raw,self.rows,self.proposals)
        self.assertEqual(p.verify_reparse(candidate,self.rows,self.proposals),1051)
        self.assertEqual(p.sha(candidate),self.checks['simulation_sha256'])
        self.assertFalse(self.checks['INF_emitted'])
        self.assertFalse(self.checks['font_metrics_computed'])

    def test_05_multilingual_spans(self):
        for e in self.ctx['entries']:
            self.assertEqual(set(e['same_disc_comparison']),{'en','fr','de'})
            for lang,row in e['same_disc_comparison'].items():
                data=(p.ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes()
                self.assertEqual(data[row['line_offset']:row['line_offset']+row['line_size']].hex(),row['raw_line_hex'])

    def test_06_all_new_flags_false(self):
        for obj in [self.draft,self.ctx,self.checks,*self.ctx['entries'],*self.ctx['logical_units'],*[e['mechanical_checks'] for e in self.ctx['entries']]]:
            for key in p.FALSE_FLAGS:self.assertIs(obj[key],False)
        self.assertEqual(self.ctx['independent_review_status'],'pending')

    def test_07_all_inputs_bound_no_live_docs(self):
        for name,pin in p.PINS.items():self.assertEqual(p.sha((p.ROOT/name).read_bytes()),pin)
        self.assertNotIn('README.md',self.ctx['inputs'])
        self.assertNotIn('docs/STATUS.md',self.ctx['inputs'])
        self.assertEqual(set(p.PINS)-set(self.ctx['inputs']),set())

    def test_08_byte_exact_reproduction(self):
        out,checks=p.build()
        self.assertEqual(out,self.out);self.assertEqual(checks,self.checks)
        if (p.HERE/'draft.json').exists():p.check_existing(out)

    def test_09_numeric_line_allocation_is_observation(self):
        # Global sequence remains exact. No unproved per-line digit position constraint.
        self.assertEqual(p.check_text('a1\\nb2','x\\n1y2')['decimal_sequence'],['1','2'])

    def test_10_authored_partial_duplicate_unknown_order(self):
        mutations=[lambda a:a['entries'].pop(),lambda a:a['entries'].__setitem__(-1,copy.deepcopy(a['entries'][-2])),lambda a:a['entries'][0].__setitem__('id','global_en:UNKNOWN'),lambda a:a['entries'].reverse()]
        for change in mutations:
            a=copy.deepcopy(self.author);change(a)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)

    def test_11_authored_metadata_escalation(self):
        for field,value in [('human_approval',True),('selected_for_build',True),('context_sha256','0'*64),('previous_authored_sha256','0'*64)]:
            a=copy.deepcopy(self.author);a[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)

    def test_12_scope_mismatch(self):
        a=copy.deepcopy(self.author);a['scope']['total']=60
        with self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)
        a=copy.deepcopy(self.author);a['scope']['explicitly_added_context_keys'].pop()
        with self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)

    def test_13_partial_context_units(self):
        for change in [lambda c:c['whole_current_biographies'].pop(),lambda c:c['actor_mapping'].pop(),lambda c:c['records'].pop(),lambda c:c['whole_current_biographies'][0]['source_languages'].pop('de'),lambda c:c['whole_current_biographies'][0].__setitem__('outro_key','IDS_ISLAND_OUTRO_NINJA')]:
            c=copy.deepcopy(self.source_ctx);change(c)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_authoring(self.author,c)

    def test_14_catalog_overlap_duplicate_count(self):
        for change in [lambda c:c['records'][0].__setitem__('id',next(iter(self.proposals))),lambda c:c['records'].__setitem__(-1,c['records'][0]),lambda c:c['records'].pop()]:
            c=copy.deepcopy(self.catalog);change(c)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_catalog(c,self.proposals)

    def test_15_controls_missing_added_reordered(self):
        cases=[('a\\nb','ab'),('a','a\\n'),('a\\nb','a\\tb'),('a\\n\\nb','a\\nb'),('a\\nb\\n','a\\nb'),('a\\nb','a\\n\\n'),('a','a\\')]
        for source,target in cases:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)

    def test_16_raw_controls_surrogates_markup(self):
        for target in ['a\nb','a\rb','a\tb','a\x00b','a\u2028b','a\u2029b','a\u0085b','\ud800','a<0.9>','a{b}','a%b']:
            with self.subTest(target=repr(target)),self.assertRaises((ValueError,UnicodeEncodeError)):p.check_text('source',target)

    def test_17_numeric_sequence(self):
        for target in ['a2','a11','a1 b3','a2 b1']:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text('source1 source2',target)

    def test_18_quotes_count_and_segment(self):
        for source,target in [('"s"','x'),('"s"\\nt','x\\n"y"'),('s','"x"')]:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)

    def test_19_segment_spaces_nbsp_empty(self):
        for source,target in [(' s','x'),('s ','x'),('a\\n b','x\\ny'),('a \\nb','x\\ny '),('a\xa0','x'),('a\\n\\nb','x\\ny\\nz'),('a\\n','x')]:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text(source,target)

    def test_20_strict_json(self):
        for raw in ['{"id":1,"id":2}','{"x":NaN}','{"x":Infinity}','{"x":-Infinity}']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):p.strict(raw)

    def test_21_baseline_order_raw_missing(self):
        for change in [lambda b:b['records'].reverse(),lambda b:b['records'][0].__setitem__('raw_value','altered'),lambda b:b['records'].pop(),lambda b:b.__setitem__('source_sha256','0'*64)]:
            b=copy.deepcopy(self.base);change(b)
            with self.subTest(change=change),self.assertRaises(ValueError):p.validate_baseline(b,self.raw)

    def test_22_source_overlap_and_raw_span(self):
        for change in [lambda r:r[1].__setitem__('line_offset',r[0]['line_offset']),lambda r:r[0].__setitem__('raw_line_hex','00'),lambda r:r[0].__setitem__('line_size',len(self.raw)+2)]:
            rows=copy.deepcopy(self.rows);change(rows)
            with self.subTest(change=change),self.assertRaises(ValueError):p.recompose(self.raw,rows,{})

    def test_23_unknown_proposal(self):
        with self.assertRaises(ValueError):p.recompose(self.raw,self.rows,{'global_en:UNKNOWN':'x'})

    def test_24_parser_bom_duplicate_bad_suffix(self):
        line=bytes.fromhex(self.rows[0]['raw_line_hex'])
        for raw in [self.raw[2:],self.raw+line,self.raw+b'\x00\x00']:
            with self.subTest(length=len(raw)),self.assertRaises(ValueError):p.parse_inf(raw)

    def test_25_reparse_untouched_changes(self):
        rows=copy.deepcopy(self.rows);rows[0]['raw_line_hex']='00'
        with self.assertRaisesRegex(ValueError,'Untouched'):p.verify_reparse(self.raw,rows,{})

    def test_26_pinned_author_and_historical_drift(self):
        for name in (p.AUTH,p.OLD_AUTH):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')

    def test_27_source_context_catalog_drift(self):
        for name in (p.SOURCE,p.CONTEXT,p.CATALOG):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')

    def test_28_code_and_test_drift(self):
        for name in (p.SELF,p.TEST):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b'\n')

    def test_29_raw_and_canonical_drift(self):
        for name in ('extracted/jam/global_en/strings.inf','extracted/jam/global_fr/strings.inf','extracted/jam/global_de/strings.inf','workspace/text/translation/ko_strings.json'):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')

    def test_30_biography_and_consumer_drift(self):
        for name in ('extracted/jam/front_end_en/specialcasttextlam.inf',p.TRACE+'consumer_evidence_v002.json',p.TRACE+'nc_success_unlock_registration_adjunct.json'):
            with self.subTest(name=name):self.bad_read(name,lambda raw:raw+b' ')

    def test_31_missing_input(self):
        original=Path.read_bytes
        def read(q):
            if q==p.ROOT/p.AUTH:raise FileNotFoundError(q)
            return original(q)
        with patch.object(Path,'read_bytes',new=read),self.assertRaises(FileNotFoundError):p.build()

    def test_32_freeze_scope_tamper(self):
        def mutate(raw):
            obj=p.strict(raw);obj['input_pins_sha256']='0'*64;return p.encoded(obj)
        self.bad_read(p.FREEZE,mutate,'Frozen input pin set differs')

    def test_33_input_drift_during_build(self):
        original=Path.read_bytes;calls=0
        def read(q):
            nonlocal calls
            raw=original(q)
            if q==p.ROOT/p.AUTH:
                calls+=1
                if calls>1:return raw+b' '
            return raw
        with patch.object(Path,'read_bytes',new=read),self.assertRaisesRegex(ValueError,'Input changed during'):p.build()

    def test_34_create_only_guard_and_readback(self):
        with tempfile.TemporaryDirectory(prefix='kfc_epilogue_package_test_') as name:
            root=Path(name);out={root/q:raw for q,raw in [('draft.json',b'a'),('context.json',b'b'),('README.md',b'c')]}
            (root/'context.json').write_bytes(b'sentinel')
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.write_new(out)
            self.assertEqual((root/'context.json').read_bytes(),b'sentinel')
            self.assertFalse((root/'draft.json').exists())
        with tempfile.TemporaryDirectory(prefix='kfc_epilogue_package_test_') as name:
            root=Path(name);out={root/q:b'x' for q in ('draft.json','context.json','README.md')}
            p.write_new(out);p.check_existing(out)
            with self.assertRaises(ValueError):p.write_new(out)

    def test_35_output_set_and_equality_guard(self):
        with tempfile.TemporaryDirectory(prefix='kfc_epilogue_package_test_') as name:
            root=Path(name)
            with self.assertRaises(ValueError):p.write_new({root/'strings.inf':b'x'})
            out={root/q:b'x' for q in ('draft.json','context.json','README.md')};p.write_new(out)
            wrong=dict(out);wrong[root/'draft.json']=b'y'
            with self.assertRaisesRegex(ValueError,'Regeneration differs'):p.check_existing(wrong)

    def test_36_freeze_existing_refused(self):
        with tempfile.TemporaryDirectory(prefix='kfc_epilogue_package_test_') as name:
            root=Path(name);(root/p.PACKAGE).mkdir(parents=True);(root/p.FREEZE).write_bytes(b'sentinel')
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.freeze_code(root)
            self.assertEqual((root/p.FREEZE).read_bytes(),b'sentinel')


if __name__=='__main__':unittest.main(verbosity=2)
