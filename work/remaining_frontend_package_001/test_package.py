"""Mutation, fail-closed and byte-exact reproduction checks; no source writes."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import serialize_package as s
class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auth=s.strict((s.ROOT/s.AUTH).read_bytes());cls.ctx=s.strict((s.ROOT/s.CONTEXT).read_bytes())
        cls.base=s.strict((s.ROOT/s.SOURCE).read_bytes());cls.raw=(s.ROOT/cls.base['source_path']).read_bytes()
    def test_exact_reproduction(self):
        outputs,c=s.build();s.check_existing(outputs);self.assertEqual(c['untouched_source_records'],1062)
        d=s.strict(next(b for p,b in outputs.items() if p.name=='draft.json'));self.assertEqual(d['entries'],self.auth['entries']);self.assertEqual(d['notes'],self.auth['notes'])
    def test_authoring_mutations(self):
        for field,value in [('human_approval',True),('selected_for_build',True),('context_sha256','0'*64),('source_only_record_count',63)]:
            a=copy.deepcopy(self.auth);a[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):s.validate_authoring(a,self.ctx)
        for mode in ['delete','duplicate','swap','unknown','empty','extra']:
            a=copy.deepcopy(self.auth)
            if mode=='delete':a['entries'].pop()
            if mode=='duplicate':a['entries'][-1]=a['entries'][0]
            if mode=='swap':a['entries'][0],a['entries'][1]=a['entries'][1],a['entries'][0]
            if mode=='unknown':a['entries'][0]['id']='global_en:UNKNOWN'
            if mode=='empty':a['entries'][0]['draft_text']=''
            if mode=='extra':a['entries'][0]['selected_for_build']=True
            with self.subTest(mode=mode),self.assertRaises(ValueError):s.validate_authoring(a,self.ctx)
    def test_controls(self):
        cases=[('<0.8>Red\\nTeam','<0.9>red\\nteam'),('\\a,\\a,\\g','\\a,\\g,\\a'),('\\a,\\f OR \\a,\\a,\\f','\\a,\\f OR \\a,\\f'),('1\\nStart','2\\nStart'),('Start\\nNow','StartNow'),('Good','Bad\nLine'),('Good','<1>Bad'),('Good','\\qBad'),('Good','Bad\\'),('Good','Bad\u2028Line'),('Good','Bad"'),('A\\n','A'),('A','A ')]
        for a,b in cases:
            with self.subTest(a=a,b=b),self.assertRaises((ValueError,UnicodeError)):s.check_text(a,b)
    def test_json(self):
        for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":Infinity}',b'{']:
            with self.assertRaises(ValueError):s.strict(raw)
    def test_source_mutations(self):
        b=copy.deepcopy(self.base);b['records'][0]['raw_value']='drift'
        with self.assertRaises(ValueError):s.validate_baseline(b,self.raw)
        for raw in [self.raw[2:],self.raw[:-1],self.raw+b'\x00\x00']:
            with self.assertRaises((ValueError,UnicodeError)):s.parse_inf(raw)
        with self.assertRaises(ValueError):s.recompose(self.raw,self.base['records'],{'unknown':'new'})
    def test_raw_reparse_mutations(self):
        rows=self.base['records'];raw=s.recompose(self.raw,rows,{rows[0]['id']:rows[0]['raw_value']+'X'})
        with self.assertRaises(ValueError):s.verify_reparse(raw,rows,{})
    def test_scope_overlap(self):
        cat=s.strict((s.ROOT/s.CATALOG).read_bytes());pending=[s.strict((s.ROOT/q).read_bytes()) for q in s.PENDING];p={e['id']:e['draft_text'] for e in self.auth['entries']}
        pending[0]['entries'][0]['id']=next(iter(p))
        with self.assertRaises(ValueError):s.validate_scopes(cat,pending,p)
    def test_all_pin_drift_before_write(self):
        real=Path.read_bytes
        for q in s.PINS:
            target=s.ROOT/q
            def corrupt(path):return real(path)+b' ' if path==target else real(path)
            with self.subTest(path=q),patch.object(Path,'read_bytes',corrupt),patch.object(s,'write_new') as writer:
                with self.assertRaises(ValueError):s.build()
                writer.assert_not_called()
    def test_frozen_code_and_freeze_drift(self):
        real=Path.read_bytes
        for q in (s.SELF,s.TEST,s.FREEZE):
            target=s.ROOT/q
            def corrupt(path):
                raw=real(path)
                if path==target:
                    if q==s.FREEZE:
                        f=s.strict(raw);f['human_approval']=True;return s.encoded(f)
                    return raw+b' '
                return raw
            with self.subTest(path=q),patch.object(Path,'read_bytes',corrupt),self.assertRaises(ValueError):s.build()
    def test_create_only(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);outs={p/n:b'new' for n in ('draft.json','context.json','README.md')}
            (p/'context.json').write_bytes(b'existing')
            with self.assertRaises(ValueError):s.write_new(outs)
            self.assertEqual(list(p.iterdir()),[p/'context.json']);self.assertEqual((p/'context.json').read_bytes(),b'existing')
        with self.assertRaises(ValueError):s.freeze_code()
    def test_write_readback_and_reproduction_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);outs={p/n:b'new' for n in ('draft.json','context.json','README.md')};s.write_new(outs);s.check_existing(outs)
            (p/'draft.json').write_bytes(b'drift')
            with self.assertRaises(ValueError):s.check_existing(outs)
if __name__=='__main__':unittest.main(verbosity=2)
