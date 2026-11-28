"""Focused source-safety and publication tests for level instruction packages."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'workspace/scripts'))
import prepare_level_instruction_batches_001 as m
from draft_checkpoint import Inputs, sha, write_new_outputs
from draft_checkpoint_002 import validate_instruction_text


class Packages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs, cls.outputs, cls.contexts = m.build_packages()
        cls.source = json.loads((ROOT / m.SOURCE_CONTEXT).read_bytes())
        cls.authored = {b: json.loads((ROOT / m.contract(b)['authored_path']).read_bytes()) for b in m.SPECS}
        cls.indexed = {b: {e['id']: e for e in d['entries']} for b, d in cls.authored.items()}

    def test_nine_report_outputs(self):
        self.assertEqual(len(self.outputs), 9)
        self.assertTrue(all(Path(p).suffix in ('.json', '.md') for p in self.outputs))

    def test_exact_37_id_union(self):
        ids = [e['id'] for c in self.contexts.values() for e in c['entries']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(self.source['primary_instruction_ids']))
        self.assertEqual(len(ids), 37)

    def test_all_23_whole_units(self):
        actual = [u for c in self.contexts.values() for u in c['full_functional_units']]
        self.assertEqual(len(actual), 23)
        self.assertEqual({u['id']: u for u in actual}, {u['id']: u for u in self.source['functional_units']})

    def test_counts_tokens_and_no_inf(self):
        for batch, spec in m.SPECS.items():
            c = self.contexts[batch]['mechanical_checks']
            for key, value in [('candidate_records',spec['count']),('whole_functional_units',spec['units']),
                               ('protected_token_count',spec['tokens']),('untouched_records',1115-spec['count'])]:
                self.assertEqual(c[key],value)
            self.assertFalse(c['INF_emitted'])

    def test_exact_authored_prose_notes_and_documents(self):
        for batch, c in self.contexts.items():
            d = json.loads(self.outputs[m.contract(batch)['draft_path']])
            self.assertEqual(d['entries'], [{k: e[k] for k in ('id','draft_text')} for e in self.authored[batch]['entries']])
            self.assertEqual([e['exact_authored_entry'] for e in c['entries']], self.authored[batch]['entries'])
            self.assertEqual([e['semantic_notes'] for e in c['entries']], [e['notes'] for e in self.authored[batch]['entries']])
            self.assertEqual(c['exact_authored_input'], self.authored[batch])
            doc=self.outputs[m.contract(batch)['document_path']].decode('utf-8')
            for entry in self.authored[batch]['entries']:
                self.assertIn(entry['draft_text'],doc)
                for note in entry['notes']: self.assertIn(note,doc)

    def test_shared_closing_roles_count_once(self):
        shared = [e for c in self.contexts.values() for e in c['entries'] if any(len(r['roles']) == 2 for r in e['full_functional_unit_refs'])]
        self.assertEqual(len(shared), 6)
        self.assertTrue(all(e['id'].startswith('global_en:IDS_INSTRUCT_LEVEL_') for e in shared))

    def test_missing_source_keys_retained_not_invented(self):
        for c in self.contexts.values():
            self.assertEqual(c['global_source_evidence']['missing_table_source_keys'],self.source['missing_table_source_keys'])
            self.assertFalse({e['id'].split(':',1)[1] for e in c['entries']} & set(self.source['missing_table_source_keys']))

    def test_review_pending_and_all_states_false(self):
        for batch,c in self.contexts.items():
            d=json.loads(self.outputs[m.contract(batch)['draft_path']])
            self.assertEqual(d['independent_review'],'pending'); self.assertEqual(d['human_approval'],'not_received')
            for obj in [c,d,*c['entries']]:
                for key in ('selected_for_build','distribution_eligible','runtime_verified'): self.assertIs(obj[key],False)

    def test_union_memory_simulation(self):
        for c in self.contexts.values():
            u=c['all_three_batch_union']['mechanical_checks']
            self.assertEqual((u['candidate_records'],u['untouched_records'],u['protected_token_count']),(37,1078,227))
            self.assertTrue(u['no_op_exact_roundtrip'] and u['memory_only_reparse']); self.assertFalse(u['INF_emitted'])

    def test_all_language_and_xbe_evidence_verified(self):
        for c in self.contexts.values():
            checks=c['mechanical_checks']
            self.assertEqual(checks['complete_audit_english_records_verified'],325)
            self.assertEqual(checks['complete_audit_localized_records_verified'],650)
            self.assertEqual(checks['xbe_byte_spans_verified'],2196)

    def test_full_records_and_selected_blocks_exact(self):
        records={r['id']:r for r in self.source['records']}
        for c in self.contexts.values():
            ids={r['id'] for u in c['full_functional_units'] for r in u['full_functional_english_context']}
            self.assertEqual({r['id'] for r in c['full_functional_source_records']},ids)
            for record in c['full_functional_source_records']: self.assertEqual(record,records[record['id']])
            for key,blocks in c['full_unit_source_evidence'].items():
                for block in blocks: self.assertIn(block,self.source[key])

    def test_manual_and_candidate_hashes(self):
        for c in self.contexts.values():
            baselines=c['exact_wording_and_manual_baselines']
            self.assertEqual(set(baselines),{'manual','character_names','level_titles','miniseries_titles'})
            for data in baselines.values(): self.assertEqual(sha((ROOT/data['path']).read_bytes()),data['sha256'])

    def test_serializer_and_draft_hashes(self):
        for c in self.contexts.values():
            self.assertEqual(c['serializer_sha256'],sha((ROOT/m.SELF).read_bytes()))
            self.assertEqual(c['input_sha256'][m.SELF],c['serializer_sha256'])
            self.assertEqual(c['draft_sha256'],sha(self.outputs[c['draft_path']]))

    def test_two_one_entry_revision_lineages(self):
        for batch in ('scifi_tomb_forest','kungfu_studio_survival'):
            r=self.authored[batch]['authored_revision']
            self.assertEqual(self.inputs.hashes[r['prior_path']],r['prior_sha256'])
            self.assertEqual(m.SPECS[batch]['authored_revision'],'002')

    def test_administrative_hashes_historical_only(self):
        for c in self.contexts.values():
            for path in m.ADMINISTRATIVE:
                self.assertNotIn(path,c['input_sha256'])
                self.assertEqual(c['historical_administrative_hashes'][path],self.source['input_sha256'][path])

    def test_exact_objects_region(self):
        r=self.inputs.regions['source-disc:objects.txt']
        self.assertEqual((r['offset'],r['size']),(388517888,298937))
        self.assertEqual(r['sha256'],self.source['source_identity']['objects_member_sha256'])

    def test_reproducible_memory_build(self):
        _,outputs,_=m.build_packages(); self.assertEqual(outputs,self.outputs)

    def test_authored_contract_rejections(self):
        mutations=[lambda d:d['entries'][1].update(id=d['entries'][0]['id']),
            lambda d:d['entries'][0].update(extra=True),lambda d:d['entries'][0].update(notes='bad'),
            lambda d:d.update(human_approval=True),lambda d:d.update(source_baseline_sha256='0'*64),
            lambda d:d['entries'].pop(),lambda d:d['entries'][0].update(draft_text='')]
        for number,change in enumerate(mutations):
            with self.subTest(number=number):
                d=copy.deepcopy(self.authored['titanic_dino']); change(d)
                with self.assertRaises(ValueError): m.validate_authored(d,10)

    def test_invented_missing_key_rejected(self):
        indexed=copy.deepcopy(self.indexed); d=indexed['titanic_dino']; d['global_en:IDS_INSTRUCT_LEVEL_DOJO_CS']=d.pop(next(iter(d)))
        with self.assertRaisesRegex(ValueError,'exact 37'): m.bind_units(self.source,indexed)

    def test_cross_batch_duplicate_rejected(self):
        indexed=copy.deepcopy(self.indexed); a=indexed['titanic_dino']; b=indexed['scifi_tomb_forest']; b[next(iter(a))]=b.pop(next(iter(b)))
        with self.assertRaisesRegex(ValueError,'exact 37'): m.bind_units(self.source,indexed)

    def test_split_unit_rejected(self):
        indexed=copy.deepcopy(self.indexed); a=indexed['titanic_dino']; b=indexed['scifi_tomb_forest']; ka,kb=next(iter(a)),next(iter(b)); ea,eb=a.pop(ka),b.pop(kb); a[kb]=eb; b[ka]=ea
        with self.assertRaisesRegex(ValueError,'split'): m.bind_units(self.source,indexed)

    def test_duplicate_source_scope_rejected(self):
        source=copy.deepcopy(self.source); source['primary_instruction_ids'].append(source['primary_instruction_ids'][0])
        with self.assertRaisesRegex(ValueError,'37 unique'): m.bind_units(source,self.indexed)

    def test_missing_whole_unit_evidence_rejected(self):
        source=copy.deepcopy(self.source); source['level_blocks']=[]
        with self.assertRaisesRegex(ValueError,'Missing whole-unit'): m.select_evidence(source,self.contexts['titanic_dino']['full_functional_units'])

    def test_extended_source_record_bytes_hash_and_framing_rejections(self):
        record=copy.deepcopy(self.source['records'][0]['source_record'])
        data={record['source_path']:(ROOT/record['source_path']).read_bytes()}
        m.verify_extended_record(record,data)
        for change in ({'raw_line_hex':'00'}, {'raw_line_sha256':'0'*64}, {'source_sha256':'0'*64},
                       {'prefix':'bad'}, {'raw_value_utf16le_hex':'00'}, {'empty_value':True}):
            with self.subTest(change=change):
                bad=dict(record,**change)
                with self.assertRaises(ValueError): m.verify_extended_record(bad,data)

    def test_source_token_offset_and_bytes_rejections(self):
        record=next(r['source_record'] for r in self.source['records'] if r['source_record']['controls_in_source_order'])
        data={record['source_path']:(ROOT/record['source_path']).read_bytes()}
        for change in ({'character_offset':-1},{'raw_utf16le_hex':'00'}):
            with self.subTest(change=change):
                bad=copy.deepcopy(record); bad['controls_in_source_order'][0].update(change)
                with self.assertRaises(ValueError): m.verify_extended_record(bad,data)

    def test_pinned_input_hash_rejected(self):
        with self.assertRaisesRegex(ValueError,'Input hash changed'):
            Inputs(ROOT).read(m.SOURCE_CONTEXT,'0'*64)

    def test_build_does_not_create_or_change_outputs(self):
        before={path: (ROOT/path).read_bytes() if (ROOT/path).exists() else None for path in self.outputs}
        m.build_packages()
        after={path: (ROOT/path).read_bytes() if (ROOT/path).exists() else None for path in self.outputs}
        self.assertEqual(before,after)

    def test_unknown_batch_rejected(self):
        with self.assertRaisesRegex(ValueError,'Unknown'): m.contract('../bad')


class MechanicalSafety(unittest.TestCase):
    def test_literal_quote_preservation(self):
        validate_instruction_text('Say "go" 4'+r'\n','Use "X" 4'+r'\n')

    def test_token_quote_number_blank_space_control_rejections(self):
        pairs=[('A','"X"'),(r'A\a\b',r'X\b\a'),(r'A\n\nB',r'X\nY\n'),
               ('4 then 5','5 then 4'),(r'A \nB',r'X\nY'),('A ','X'),('A','X\nY'),
               ('A',chr(0xd800)),(r'A\n',r'X\z')]
        for number,(source,target) in enumerate(pairs):
            with self.subTest(number=number):
                with self.assertRaises((ValueError,UnicodeEncodeError)): validate_instruction_text(source,target)

    def test_block_bytes_hash_and_text_rejections(self):
        block=dict(source='test',byte_offset=0,byte_size=3,raw_hex=b'abc'.hex(),sha256=sha(b'abc'),text='abc')
        m.verify_block(block,{'test':b'abc'})
        for change in ({'raw_hex':'000000'},{'sha256':'0'*64},{'text':'xyz'},{'byte_offset':-1}):
            with self.subTest(change=change):
                bad=dict(block,**change)
                with self.assertRaises(ValueError): m.verify_block(bad,{'test':b'abc'})

    def test_pointer_bytes_hash_rejections(self):
        for span in ({'file_offset':1,'raw_hex':'00'}, {'file_offset':1,'raw_hex':'62','sha256':'0'*64}):
            with self.assertRaises(ValueError): m.verify_xbe_spans(span,b'abc')

    def test_duplicate_json_member_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'): m.strict_json('{"entries":[],"entries":[]}')


class PublicationSafety(unittest.TestCase):
    def test_write_readback_and_check_existing(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            i=Inputs(folder); outputs={'reports/new.json':b'{}\n','docs/new.md':b'# test\n'}
            self.assertEqual(write_new_outputs(i,outputs),write_new_outputs(i,outputs,True))
            self.assertEqual((Path(folder)/'reports/new.json').read_bytes(),b'{}\n')

    def test_no_overwrite_before_any_write(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            root=Path(folder); (root/'old.json').write_bytes(b'old')
            with self.assertRaises(FileExistsError): write_new_outputs(Inputs(root),{'new.json':b'new','old.json':b'changed'})
            self.assertFalse((root/'new.json').exists()); self.assertEqual((root/'old.json').read_bytes(),b'old')

    def test_changed_readback_rejected(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            root=Path(folder); (root/'old.json').write_bytes(b'old')
            with self.assertRaisesRegex(ValueError,'readback'): write_new_outputs(Inputs(root),{'old.json':b'new'},True)
            self.assertEqual((root/'old.json').read_bytes(),b'old')

    def test_output_cannot_be_input(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            root=Path(folder); (root/'input.json').write_bytes(b'input'); i=Inputs(root); i.read('input.json')
            with self.assertRaisesRegex(ValueError,'overlaps'): write_new_outputs(i,{'input.json':b'new'},True)

    def test_no_inf_output(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            with self.assertRaisesRegex(ValueError,'JSON/Markdown'): write_new_outputs(Inputs(folder),{'strings.inf':b'no'})

    def test_source_change_blocks_write(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            root=Path(folder); p=root/'input.json'; p.write_bytes(b'first'); i=Inputs(root); i.read('input.json'); p.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Input changed'): write_new_outputs(i,{'new.json':b'new'})
            self.assertFalse((root/'new.json').exists())

    def test_path_cannot_escape(self):
        with tempfile.TemporaryDirectory(prefix='level_serializer_test_') as folder:
            with self.assertRaises(ValueError): write_new_outputs(Inputs(folder),{'../escape.json':b'no'})


if __name__=='__main__': unittest.main()
