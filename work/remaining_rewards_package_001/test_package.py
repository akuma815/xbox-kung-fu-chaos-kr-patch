"""Protected-field and adversarial tests; no game mutation or human approval.
Artifact assertions bind current outputs; fixture tests protect mechanical contracts.
"""
from pathlib import Path
import argparse, copy, io, json, sys, unittest
from unittest.mock import patch
import serialize_package as p

class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out,cls.checks=p.build()
        cls.ctx=p.strict(cls.out[p.HERE/'context.json']);cls.draft=p.strict(cls.out[p.HERE/'draft.json'])
        cls.author=p.strict((p.ROOT/p.AUTH).read_bytes());cls.old=p.strict((p.ROOT/p.OLD_AUTH).read_bytes())
        cls.source_ctx=p.strict((p.ROOT/p.CONTEXT).read_bytes())
        cls.base=p.strict((p.ROOT/p.SOURCE).read_bytes());cls.raw=(p.ROOT/cls.base['source_path']).read_bytes();cls.rows=cls.base['records']
        cls.proposals={e['id']:e['draft_text'] for e in cls.author['entries']}
        cls.catalog=p.strict((p.ROOT/p.CATALOG).read_bytes());cls.pending=p.strict((p.ROOT/p.PENDING).read_bytes())
        cls.tables={l:{r['key']:(i+1,r) for i,r in enumerate(p.parse_inf((p.ROOT/f'extracted/jam/global_{l}/strings.inf').read_bytes()))} for l in ('en','fr','de')}
    def bad_read(self,target,transform,expected='Pinned input changed'):
        original=Path.read_bytes;wanted=p.ROOT/target
        def read(q):
            raw=original(q);return transform(raw) if q==wanted else raw
        with patch.object(Path,'read_bytes',new=read),self.assertRaisesRegex(ValueError,expected):p.build()
    def test_01_exact_authoring_and_lineage(self):
        self.assertEqual(self.draft['entries'],self.author['entries']);self.assertEqual(self.draft['notes'],self.author['notes'])
        self.assertEqual(self.ctx['exact_authored_input'],self.author)
        changed=[e['id'] for e in self.old['entries'] if self.proposals[e['id']]!=e['draft_text']]
        self.assertEqual(changed,['global_en:LOCK_LEVEL_5_DELETED_S'])
        self.assertEqual(self.ctx['historical_authoring_binding']['unchanged_drafts'],92)
        for e in self.ctx['entries']:self.assertEqual(e['exact_authored_text'],self.author['entries'][e['authored_entry_index']]['draft_text'])
    def test_02_whole_context_and_relations(self):
        self.assertEqual(self.ctx['exact_source_context'],self.source_ctx)
        self.assertEqual(len(self.source_ctx['level_context']['functional_units']),23)
        self.assertEqual(len(self.source_ctx['miniseries_context']['functional_groups']),27)
        self.assertEqual(set(x for u in self.ctx['logical_units'] for x in u['authored_ids']),set(self.proposals))
        self.assertEqual(len(self.source_ctx['all_reward_records']),126)
    def test_03_scope_and_physical_orders(self):
        self.assertEqual(len(self.ctx['entries']),93);self.assertEqual(self.ctx['authored_order'],list(self.proposals))
        self.assertEqual(self.ctx['physical_source_order'],[r['id'] for r in self.rows if r['id'] in self.proposals])
        p.validate_catalog(self.catalog,self.pending,self.proposals)
    def test_04_noop_and_candidate(self):
        self.assertEqual(p.recompose(self.raw,self.rows,{}),self.raw);self.assertEqual(p.verify_reparse(self.raw,self.rows,{}),1115)
        candidate=p.recompose(self.raw,self.rows,self.proposals)
        self.assertEqual(p.verify_reparse(candidate,self.rows,self.proposals),1022);self.assertEqual(p.sha(candidate),self.checks['simulation_sha256'])
        for k in ('INF_emitted','JAM_emitted','XBE_emitted','font_emitted','ISO_emitted','font_metrics_computed'):self.assertIs(self.checks[k],False)
    def test_05_multilingual_spans(self):
        self.assertEqual(p.verify_context_records(self.source_ctx,self.tables),1569)
        for e in self.ctx['entries']:
            for lang,row in e['same_disc_comparison'].items():
                data=(p.ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes()
                self.assertEqual(data[row['line_offset']:row['line_offset']+row['line_size']].hex(),row['raw_line_hex'])
    def test_06_all_new_flags_false(self):
        for obj in [self.draft,self.ctx,self.checks,*self.ctx['entries'],*self.ctx['logical_units'],*[e['mechanical_checks'] for e in self.ctx['entries']]]:
            for key in p.FALSE_FLAGS:self.assertIs(obj[key],False)
        self.assertEqual(self.ctx['independent_review_status'],'pending')
    def test_07_presentation_limits_separate(self):
        units={u['unit_id'].split('/')[-1]:u for u in self.ctx['logical_units']}
        missing=[k for k,u in units.items() if u['presentation_evidence_state']=='individual_notification_queue_unresolved']
        self.assertEqual(set(missing),{'LOCK_GAME_VARIETY_S',*[f'LOCK_VAR_{a}_{i}_S' for a in ('SPANKY','CAPTAIN','WU') for i in (2,3)]})
        self.assertEqual(units['IDS_LOCK_TYPE_LEVEL']['presentation_evidence_state'],'not_displayed_in_inspected_kind0_branch; alternate_consumer_unresolved')
    def test_08_all_inputs_bound_without_live_docs(self):
        for name,pin in p.PINS.items():self.assertEqual(p.sha((p.ROOT/name).read_bytes()),pin)
        self.assertFalse({'README.md','docs/STATUS.md'}&set(self.ctx['inputs']))
        self.assertEqual(set(p.PINS)-set(self.ctx['inputs']),set())
    def test_09_exact_reproduction(self):
        out,checks=p.build();self.assertEqual(out,self.out);self.assertEqual(checks,self.checks)
        if (p.HERE/'draft.json').exists():p.check_existing(out)
    def test_10_partial_duplicate_unknown_order(self):
        for change in [lambda a:a['entries'].pop(),lambda a:a['entries'].__setitem__(-1,copy.deepcopy(a['entries'][-2])),lambda a:a['entries'][0].__setitem__('id','global_en:UNKNOWN'),lambda a:a['entries'].reverse()]:
            a=copy.deepcopy(self.author);change(a)
            with self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)
    def test_11_author_metadata_escalation(self):
        for k,v in [('human_approval',True),('selected_for_build',True),('context_sha256','0'*64),('supersedes_authored_sha256','0'*64)]:
            a=copy.deepcopy(self.author);a[k]=v
            with self.assertRaises(ValueError):p.validate_authoring(a,self.source_ctx)
    def test_12_missing_context_units(self):
        for change in [lambda c:c['level_context']['functional_units'].pop(),lambda c:c['miniseries_context']['functional_groups'].pop(),lambda c:c['records'].pop(),lambda c:c['logical_units'].pop(),lambda c:c['all_reward_records'].pop()]:
            c=copy.deepcopy(self.source_ctx);change(c)
            with self.assertRaises(ValueError):p.validate_authoring(self.author,c)
    def test_13_consumer_order_mutations(self):
        for change in [lambda c:c['source_order']['actor_numeric_table_order'].reverse(),lambda c:c['source_order']['miniseries_character_menu_left_to_right'].reverse(),lambda c:c['consumer'].__setitem__('operative_subtitle_route','generic+0x74'),lambda c:c['source_order'].__setitem__('miniseries_episode_menu_order',[3,2,1])]:
            c=copy.deepcopy(self.source_ctx);change(c)
            with self.assertRaises(ValueError):p.validate_authoring(self.author,c)
    def test_14_catalog_and_pending_overlap(self):
        for change in [lambda c:c['records'][0].__setitem__('id',next(iter(self.proposals))),lambda c:c['records'].__setitem__(-1,c['records'][0]),lambda c:c['records'].pop()]:
            c=copy.deepcopy(self.catalog);change(c)
            with self.assertRaises(ValueError):p.validate_catalog(c,self.pending,self.proposals)
        d=copy.deepcopy(self.pending);d['entries'][0]['id']=next(iter(self.proposals))
        with self.assertRaises(ValueError):p.validate_catalog(self.catalog,d,self.proposals)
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
        for change in [lambda b:b['records'].reverse(),lambda b:b['records'].pop(),lambda b:b['records'][0].__setitem__('raw_line_hex','00'),lambda b:b['records'][0].__setitem__('prefix','X="')]:
            b=copy.deepcopy(self.base);change(b)
            with self.assertRaises(ValueError):p.validate_baseline(b,self.raw)
    def test_22_source_overlap_raw_span(self):
        r=copy.deepcopy(self.rows);r[1]['line_offset']=r[0]['line_offset']
        with self.assertRaises(ValueError):p.recompose(self.raw,r,{})
        r=copy.deepcopy(self.rows);r[0]['raw_line_hex']='00'
        with self.assertRaises(ValueError):p.recompose(self.raw,r,{})
    def test_23_unknown_proposal(self):
        with self.assertRaises(ValueError):p.recompose(self.raw,self.rows,{'unknown':'x'})
    def test_24_parser_bom_duplicate_bad_suffix(self):
        for data in [self.raw[2:],b'\xff\xfe'+('[strings]\r\nA="x"\r\nA="y"\r\n').encode('utf-16le'),self.raw+b'\0\0']:
            with self.assertRaises(ValueError):p.parse_inf(data)
    def test_25_reparse_untouched_change(self):
        r=copy.deepcopy(self.rows);r[0]['raw_line_hex']='00'
        with self.assertRaisesRegex(ValueError,'Untouched'):p.verify_reparse(self.raw,r,{})
    def test_26_authored_source_context_catalog_pending_drift(self):
        for name in (p.AUTH,p.OLD_AUTH,p.SOURCE,p.CONTEXT,p.CATALOG,p.PENDING,p.CONTEXT_VERIFY):self.bad_read(name,lambda b:b+b' ')
    def test_27_code_test_and_canonical_drift(self):
        for name in (p.SELF,p.TEST,'workspace/text/translation/ko_strings.json'):self.bad_read(name,lambda b:b+b'\n')
    def test_28_source_assets_and_predicate_drift(self):
        for name in ('extracted/jam/global_en/strings.inf','extracted/jam/global_fr/strings.inf','extracted/jam/global_de/strings.inf','extracted/disc/default.xbe','work/remaining_reward_context_001/predicate_trace/predicate_evidence.json'):self.bad_read(name,lambda b:b+b' ')
    def test_29_missing_input(self):
        original=Path.read_bytes
        def read(q):
            if q==p.ROOT/p.AUTH:raise FileNotFoundError(q)
            return original(q)
        with patch.object(Path,'read_bytes',new=read),self.assertRaises(FileNotFoundError):p.build()
    def test_30_freeze_tamper(self):
        def mutate(b):
            d=p.strict(b);d['input_pins_sha256']='0'*64;return p.encoded(d)
        self.bad_read(p.FREEZE,mutate,'Frozen input pin set differs')
    def test_31_input_drift_during_serialization(self):
        original=Path.read_bytes;calls=0
        def read(q):
            nonlocal calls
            b=original(q)
            if q==p.ROOT/p.AUTH:
                calls+=1
                if calls>1:return b+b' '
            return b
        with patch.object(Path,'read_bytes',new=read),self.assertRaisesRegex(ValueError,'Input changed during'):p.build()
    def test_32_multilingual_mutations(self):
        for key,value in [('raw_value','changed'),('line_offset',0),('raw_line_sha256','0'*64),('literal_backslash_n_segments',['wrong']),('controls',[{'character_offset':0,'token':'\n'}]),('numbers',['99'])]:
            c={'records':copy.deepcopy(self.source_ctx['records'][:1]),'related_context_records':[]};c['records'][0]['languages']['fr'][key]=value
            with self.assertRaises(ValueError):p.verify_context_records(c,self.tables)
    def test_33_current_context_wording_mutation(self):
        c={'related_context_records':copy.deepcopy(self.source_ctx['related_context_records'][:1])}
        c['related_context_records'][0]['current_catalog014_draft']['draft_text']='wrong'
        with self.assertRaisesRegex(ValueError,'snapshot differs'):p.validate_current_wordings(c,self.catalog,lambda q:p.strict((p.ROOT/q).read_bytes()))
    def test_34_output_set_and_confinement(self):
        with self.assertRaises(ValueError):p.write_new({p.HERE/'strings.inf':b'x'})
        with self.assertRaisesRegex(ValueError,'outside isolated'):p.write_new({p.ROOT/n:b'x' for n in ('draft.json','context.json','README.md')})
    def test_35_create_only_and_readback(self):
        out={p.HERE/n:b'x' for n in ('draft.json','context.json','README.md')}
        with patch.object(Path,'exists',return_value=True),patch.object(Path,'open') as opener:
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.write_new(out)
            opener.assert_not_called()
        with patch.object(Path,'exists',return_value=False),patch.object(Path,'open') as opener,patch.object(Path,'read_bytes',return_value=b'x'):
            p.write_new(out);self.assertEqual([c.args for c in opener.call_args_list],[('xb',)]*3)
        with patch.object(Path,'exists',return_value=False),patch.object(Path,'open'),patch.object(Path,'read_bytes',return_value=b'y'):
            with self.assertRaisesRegex(ValueError,'readback differs'):p.write_new(out)
    def test_36_existing_outputs_and_freeze_refused(self):
        with patch.object(Path,'read_bytes',return_value=b'wrong'):
            with self.assertRaisesRegex(ValueError,'Regeneration differs'):p.check_existing({p.HERE/'draft.json':b'right'})
        with patch.object(Path,'exists',return_value=True):
            with self.assertRaisesRegex(ValueError,'Refusing existing'):p.freeze_code()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(PackageTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():raise SystemExit(1)
    outputs,checks=p.build();p.check_existing(outputs)
    report=dict(schema_version=1,task='remaining_rewards_package_001',status='PASS',
        test_count=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        test_command='python -B work/remaining_rewards_package_001/test_package.py',
        reproduction_command='python -B work/remaining_rewards_package_001/serialize_package.py --check',
        byte_exact_reproduction=True,checks=checks,
        artifacts={q.relative_to(p.ROOT).as_posix():p.sha(b) for q,b in outputs.items()},
        code={q:p.sha((p.ROOT/q).read_bytes()) for q in (p.SELF,p.TEST,p.FREEZE)},
        authored_binding=dict(path=p.AUTH,sha256=p.PINS[p.AUTH]),
        source_context_binding=dict(path=p.CONTEXT,sha256=p.PINS[p.CONTEXT]),
        source_context_verification_binding=dict(path=p.CONTEXT_VERIFY,sha256=p.PINS[p.CONTEXT_VERIFY]),
        protected_input_files=len(p.PINS),inputs_unchanged=True,independent_semantic_review='pending',
        full_screen_runtime_status='NOT_RUN',**p.FALSE_FLAGS)
    raw=p.encoded(report);path=p.HERE/'verification.json'
    if args.write_report:
        p.require(not path.exists(),'Refusing existing verification')
        with path.open('xb') as handle:handle.write(raw)
        p.require(path.read_bytes()==raw,'Verification readback differs')
    elif path.exists():p.require(path.read_bytes()==raw,'Verification regeneration differs')
    print(json.dumps(dict(status='PASS',tests=result.testsRun,verification_sha256=p.sha(raw),artifacts=report['artifacts']),indent=2))
if __name__=='__main__':main()
