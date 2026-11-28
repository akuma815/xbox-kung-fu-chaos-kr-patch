import copy,io,json,struct,unittest
from pathlib import Path
from unittest.mock import patch
import build_candidate as b
from PIL import Image,ImageFont
class Contracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.assets,cls.report=b.build_data();cls.bind=json.loads((b.HERE/'input_binding.json').read_bytes());cls.base=b.ROOT/cls.bind['base'];cls.p=b.PROFILES['system'];cls.rs=b.records(cls.assets['fe_font_system.abc'])
 def test_reproduction(self):
  self.assertEqual(self.assets,b.build_data()[0])
  for n,v in self.assets.items():self.assertEqual(v,(b.HERE/'assets'/n).read_bytes())
 def test_create_only(self):
  with self.assertRaises(FileExistsError):b.write_outputs(b.HERE/'assets',self.assets)
  with self.assertRaises(ValueError):b.write_outputs(b.ROOT/'escape',self.assets)
  with self.assertRaises(ValueError):b.write_outputs(b.HERE/'unsafe',{'../escape':b'x'})
 def test_pin_and_wrong_font(self):
  with self.assertRaises(ValueError):b.checked(b.FONT,'0'*64)
  with patch.object(b,'FONT_SHA','0'*64):
   with self.assertRaises(ValueError):b.build_data()
 def test_lookup65536(self):
  expected={b.cp(r):r for r in self.rs[1:]}
  for c in range(65536):
   if c in expected:self.assertEqual(b.lookup(self.rs,c),expected[c])
   else:
    with self.assertRaises(ValueError):b.lookup(self.rs,c)
 def test_abc_duplicate_extra_missing(self):
  data=self.assets['fe_font_system.abc']
  for v in (data+b'x',data[:-24],data[:-24]+data[-48:-24]):
   with self.assertRaises(ValueError):b.records(v)
 def test_old_record_preservation(self):
  old=b.records((self.base/'fe_font_system.abc').read_bytes());m={b.cp(r):r for r in self.rs[1:]}
  self.assertEqual(old[0],self.rs[0]);self.assertEqual([m[b.cp(r)] for r in old[1:]],old[1:]);self.assertEqual(self.assets['fe_font_system.abc'][:22],(self.base/'fe_font_system.abc').read_bytes()[:22])
 def test_rgba_supports_and_decoder(self):
  old=Image.frombytes('RGBA',(512,512),(self.base/'atlas.bc3').read_bytes(),'bcn',3);new=Image.frombytes('RGBA',(512,512),self.assets['atlas.bc3'],'bcn',3)
  self.assertEqual(new.tobytes(),self.assets['atlas.rgba']);self.assertEqual(new.tobytes(),b.decode_bc3(self.assets['atlas.bc3'],512,512))
  for r in b.records((self.base/'fe_font_system.abc').read_bytes()):self.assertEqual(old.crop(b.support(r)).tobytes(),new.crop(b.support(r)).tobytes())
 def test_native_envelope(self):
  old=(self.base/'fe_font_system.native_texture.bin').read_bytes();new=self.assets['fe_font_system.native_texture.bin'];self.assertEqual(old[:116],new[:116]);self.assertEqual(old[-12:],new[-12:]);self.assertEqual(b.native(new,'system'),self.assets['atlas.bc3'])
 def test_writes_missing_extra_overlap_protected(self):
  src=(self.base/'atlas.bc3').read_bytes();meta=json.loads(self.assets['bc3_expected_writes.json']);ws=[dict(w,data=self.assets['atlas.bc3'][w['offset']:w['offset']+w['length']]) for w in meta]
  self.assertEqual(b.apply_writes(src,ws,self.p,self.bind['new_slots']),self.assets['atlas.bc3'])
  for bad in (ws[:-1],ws+[ws[0]],[dict(ws[0],offset=0)]+ws[1:],[dict(ws[0],offset=ws[1]['offset'])]+ws[1:],[dict(ws[0],expected_sha256='0'*64)]+ws[1:]):
   with self.assertRaises(ValueError):b.apply_writes(src,bad,self.p,self.bind['new_slots'])
  allowed=bytearray(len(src))
  for w in ws:
   a=w['offset'];z=a+w['length'];self.assertFalse(any(allowed[a:z]));allowed[a:z]=b'\1'*(z-a)
  self.assertTrue(all(x==y or allowed[i] for i,(x,y) in enumerate(zip(src,self.assets['atlas.bc3']))))
 def test_raster_failures(self):
  f=ImageFont.truetype(str(b.FONT),16)
  for c,cmap in [(0xac00,{}),(32,{32:'space'})]:
   with self.assertRaises(ValueError):b.raster(f,c,cmap,self.p)
  with self.assertRaises(ValueError):b.raster(ImageFont.truetype(str(b.FONT),80),0xac00,{0xac00:'hangul'},self.p)
 def test_demand_tamper(self):
  a=json.loads((b.ROOT/b.AUDIT).read_bytes());c=json.loads((b.ROOT/b.CAT).read_bytes())
  for key,val in [('unique_draft_count',1016),('human_approval_count',1),('font_changed',True)]:
   bad=copy.deepcopy(a);bad[key]=val
   with self.assertRaises(ValueError):b.load_demand(self.bind,bad,c)
  selected=next(e for e in a['entries'] if 'FONT_SYSTEM' in e['required_font_families']);selected['draft_text']+='x'
  with self.assertRaises(ValueError):b.load_demand(self.bind,a,c)
 def test_guard_and_future_capacity(self):
  old=b.records((self.base/'fe_font_system.abc').read_bytes());safe,guard=b.safe_slots(old,set(range(78)));self.assertEqual(safe,list(range(103,225)));self.assertEqual(guard,list(range(78,103)))
  future,guard=b.safe_slots(self.rs,set(range(78))|set(self.bind['new_slots']));self.assertEqual(future,self.report['profile']['safe_future_slots']);self.assertEqual(guard,self.report['profile']['future_guard_slots'])
 def test_exact_dimension_uv_and_metrics(self):
  m={b.cp(r):r for r in self.rs[1:]}
  for c,s in zip(self.bind['new_codepoints'],self.bind['new_slots']):
   x,y=b.slot_xy(self.p,s);self.assertEqual(m[c],struct.pack('<4f3hH',x/512,y/512,(x+19)/512,(y+27)/512,0,18,18,c))
 def test_all_inputs_remain_frozen(self):b.guard(self.bind['pins']);b.frozen()
 def test_limits_and_manifest(self):
  for key in ('runtime_verified','human_approval','design_approval','selected_for_game_build','distribution_eligible'):self.assertFalse(self.report[key])
  self.assertEqual(set(self.assets),set(self.report['expected_outputs']))
  for n,h in self.report['payload_hashes'].items():self.assertEqual(b.sha(self.assets[n]),h)
if __name__=='__main__':unittest.main(verbosity=2)
