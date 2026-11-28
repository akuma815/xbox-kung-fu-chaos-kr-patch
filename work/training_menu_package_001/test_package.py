"""Positive and adversarial contracts. No writes to original game inputs."""
import copy
import pathlib
import sys
import tempfile
import unittest
sys.dont_write_bytecode=True
import serialize_package as p

class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=p.ROOT
        cls.auth=p.strict((cls.root/p.AUTH).read_bytes())
        cls.ctx=p.strict((cls.root/p.CTX).read_bytes())
        cls.ui=p.strict((cls.root/p.UI).read_bytes())
        cls.xberaw=(cls.root/p.XBE).read_bytes()
        cls.xbe=p.Xbe(cls.xberaw)
        cls.menu=p.blocks((cls.root/'extracted/jam/front_end_en/traininggame.fes').read_bytes())
        cls.scope,cls.units=p.join_units(cls.ctx,cls.menu,cls.xbe)
        cls.source=p.strict((cls.root/p.SOURCE).read_bytes())
        cls.raw=(cls.root/cls.source['source_path']).read_bytes()
        cls.rows=cls.source['records']
        cls.proposals=p.validate_author(cls.auth,cls.scope)
        cls.catalog=p.strict((cls.root/p.CAT).read_bytes())
        cls.epilogue=p.strict((cls.root/p.EPI).read_bytes())
        sys.path.insert(0,str(cls.root/'workspace/scripts'))
        from preflight_draft_text_001 import scan,recompose,verify_parse
        cls.scan=staticmethod(scan);cls.recompose=staticmethod(recompose);cls.verify_parse=staticmethod(verify_parse)
    def test_complete_positive(self):
        self.assertEqual(len(self.proposals),21)
        self.assertEqual(len(self.units),10)
        p.disjoint(self.proposals,self.catalog,self.epilogue)
    def test_duplicate_json_property(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):p.strict('{"a":1,"a":2}')
    def test_duplicate_author_id(self):
        a=copy.deepcopy(self.auth);a['entries'][1]=a['entries'][2]
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_partial_pair(self):
        a=copy.deepcopy(self.auth);a['entries'].pop()
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_extra_scope(self):
        a=copy.deepcopy(self.auth);a['entries'][0]['id']='global_en:OTHER'
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_approval_injection(self):
        a=copy.deepcopy(self.auth);a['human_approval']=True
        with self.assertRaises(ValueError):p.validate_author(a,self.scope)
    def test_control_order_and_parameter(self):
        for target in ['word<0.8>','<0.9>word','word',r'<0.8>word\a']:
            with self.subTest(target=target),self.assertRaises(ValueError):p.check_text('<0.8>word',target,self.scan)
        p.check_text('<0.8>word','<0.8>다른 말',self.scan)
    def test_physical_control(self):
        with self.assertRaises(ValueError):p.check_text('word','word\nnext',self.scan)
    def test_digit360(self):
        with self.assertRaises(ValueError):p.check_text('360 Degrees','36도',self.scan)
        p.check_text('360 Degrees','360도',self.scan)
    def test_quote_nbsp_trailing(self):
        for a,b in [('"word"','word'),('one\xa0two','one two'),('word ','word')]:
            with self.subTest(source=a),self.assertRaises(ValueError):p.check_text(a,b,self.scan)
    def test_unknown_escape(self):
        with self.assertRaises(ValueError):p.check_text('word',r'word\q',self.scan)
    def test_source_byte_corruption(self):
        r=copy.deepcopy(self.rows[0]);r['raw_line_hex']='00'+r['raw_line_hex'][2:]
        with self.assertRaises(ValueError):p.source_record(self.raw,r)
    def test_source_offset_corruption(self):
        r=copy.deepcopy(self.rows[0]);r['line_offset']+=2
        with self.assertRaises(ValueError):p.source_record(self.raw,r)
    def test_source_decoded_corruption(self):
        r=copy.deepcopy(self.rows[0]);r['raw_value']+='x'
        with self.assertRaises(ValueError):p.source_record(self.raw,r)
    def test_partial_menu(self):
        with self.assertRaises(ValueError):p.join_units(self.ctx,self.menu[1:],self.xbe)
    def test_wrong_menu_gamevalue(self):
        menu=copy.deepcopy(self.menu);next(b for b in menu if b['tag']=='OPTION')['attributes']['gamevalue']='TRAINING_MODE_TAUNT'
        with self.assertRaises(ValueError):p.join_units(self.ctx,menu,self.xbe)
    def test_partial_lesson_roles(self):
        ctx=copy.deepcopy(self.ctx);ctx['training_units'][1]['sequence'].pop()
        with self.assertRaises(ValueError):p.join_units(ctx,self.menu,self.xbe)
    def test_rewired_pointer(self):
        raw=bytearray(self.xberaw);offset=self.xbe.offset(0x35ff9c,4);raw[offset]^=1
        with self.assertRaises(ValueError):p.join_units(self.ctx,self.menu,p.Xbe(bytes(raw)))
    def test_unbacked_va(self):
        with self.assertRaises(ValueError):self.xbe.offset(0xdeadbeef)
    def test_catalog_overlap(self):
        c=copy.deepcopy(self.catalog);c['records'][0]['id']=next(iter(self.proposals))
        with self.assertRaisesRegex(ValueError,'Catalog overlap'):p.disjoint(self.proposals,c,self.epilogue)
    def test_epilogue_overlap(self):
        e=copy.deepcopy(self.epilogue);e['entries'][0]['id']=next(iter(self.proposals))
        with self.assertRaisesRegex(ValueError,'Pending epilogue overlap'):p.disjoint(self.proposals,self.catalog,e)
    def test_frozen_input_drift(self):
        with self.assertRaises(ValueError):p.pinned(b'changed',p.sha(b'original'),'fixture')
    def test_consumer_routes_positive(self):
        c=p.inspect_consumers(self.xbe,self.ui,(self.root/p.STYLE).read_bytes(),self.ctx)
        self.assertEqual(c['styles']['STYLE_SUBTITLE']['index'],3)
        self.assertEqual(c['styles']['STYLE_SUBTITLE']['scale'],0.8)
        self.assertEqual(c['styles']['STYLE_OPTION']['font'],'FONT_ORNATE')
        self.assertEqual(c['styles']['STYLE_TITLE']['index'],0)
        self.assertEqual(c['styles']['STYLE_STATIC']['index'],18)
    def test_wrong_font_style(self):
        raw=(self.root/p.STYLE).read_bytes();start=raw.index(b'CFontStyleTemplate STYLE_TITLE');pos=raw.index(b'FONT_ORNATE',start)
        raw=raw[:pos]+b'FONT_SIMPLE'+raw[pos+len(b'FONT_ORNATE'):]
        with self.assertRaises(ValueError):p.inspect_consumers(self.xbe,self.ui,raw,self.ctx)
    def test_mutated_consumer_code(self):
        raw=bytearray(self.xberaw);raw[self.xbe.offset(0x14975d)+3]=3
        with self.assertRaises(ValueError):p.inspect_consumers(p.Xbe(bytes(raw)),self.ui,(self.root/p.STYLE).read_bytes(),self.ctx)
    def test_mutated_training_parser(self):
        raw=bytearray(self.xberaw);raw[self.xbe.offset(0x163733)+3]=2
        with self.assertRaises(ValueError):p.inspect_consumers(p.Xbe(bytes(raw)),self.ui,(self.root/p.STYLE).read_bytes(),self.ctx)
    def test_noop_and_proposal_parser(self):
        out,plan=self.recompose(self.raw,self.rows,{})
        self.assertEqual(out,self.raw);self.assertEqual(self.verify_parse(out,self.rows,{},plan),1115)
        out,plan=self.recompose(self.raw,self.rows,self.proposals)
        self.assertEqual(self.verify_parse(out,self.rows,self.proposals,plan),1094)
    def test_reparse_detects_unselected_change(self):
        out,plan=self.recompose(self.raw,self.rows,self.proposals);out=bytearray(out)
        r,start,size=next(x for x in plan if x[0]['id'] not in self.proposals)
        out[start+len(r['prefix'].encode('utf-16le'))]^=1
        with self.assertRaises(ValueError):self.verify_parse(bytes(out),self.rows,self.proposals,plan)
    def test_overlapping_source_spans(self):
        rows=copy.deepcopy(self.rows);rows[1]['line_offset']=rows[0]['line_offset']
        with self.assertRaises(ValueError):self.recompose(self.raw,rows,self.proposals)
    def test_old_erroneous_citation_rejected(self):
        sys.path.insert(0,str(self.root/'work/combat_training_context_erratum_001'))
        from build_erratum import validate_corrected_context,apply_erratum
        with self.assertRaises(ValueError):validate_corrected_context(self.ctx)
        correct=apply_erratum(self.ctx,p.strict((self.root/p.ERR).read_bytes()));validate_corrected_context(correct)
    def test_create_only_and_output_allowlist(self):
        with tempfile.TemporaryDirectory() as t:
            d=pathlib.Path(t);files={'draft.json':b'{}','context.json':b'{}'}
            p.write_new(files,d);p.check_existing(files,d)
            before={x.name:x.read_bytes() for x in d.iterdir()}
            with self.assertRaises(ValueError):p.write_new(files,d)
            self.assertEqual(before,{x.name:x.read_bytes() for x in d.iterdir()})
            with self.assertRaises(ValueError):p.write_new({'../escape.json':b'{}','context.json':b'{}'},d)
            with self.assertRaises(ValueError):p.write_new({'strings.inf':b'asset'},d)
    def test_partial_existing_destination_no_write(self):
        with tempfile.TemporaryDirectory() as t:
            d=pathlib.Path(t);(d/'context.json').write_bytes(b'old')
            with self.assertRaises(ValueError):p.write_new({'draft.json':b'{}','context.json':b'{}'},d)
            self.assertFalse((d/'draft.json').exists());self.assertEqual((d/'context.json').read_bytes(),b'old')
    def test_changed_regeneration_detected(self):
        with tempfile.TemporaryDirectory() as t:
            d=pathlib.Path(t);(d/'draft.json').write_bytes(b'old')
            with self.assertRaises(ValueError):p.check_existing({'draft.json':b'new'},d)
    def test_frozen_package_build(self):
        frozen=None if (p.HERE/'frozen_code.json').exists() else p.freeze(write=False)
        outputs,checks=p.build(frozen_raw=frozen)
        self.assertEqual(checks['unchanged_records'],1094)
        self.assertEqual(set(outputs),{'draft.json','context.json'})
        if (p.HERE/'draft.json').exists():p.check_existing(outputs)

if __name__=='__main__':unittest.main(verbosity=2)
