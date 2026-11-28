"""Positive/boundary/malformed/stale/overwrite fixtures for frozen development004."""
import copy, io, struct, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'workspace/scripts'))
import build_ui667_resource_004 as b
import build_ui667_iso_004 as iso
from build_ui_trial_iso_003 import patch_chunk,verify_stream

class Contracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.assets,cls.report=b.build_data(False);cls.source=(ROOT/'extracted/disc/global_en.group').read_bytes()
  cls.audit=b.load(b.AUDIT);cls.cat=b.load(b.CAT);base=b.load(b.BASE);cls.raw=(ROOT/base['source_path']).read_bytes();cls.rows=base['records'];cls.selected,_,_=b.select(cls.audit,cls.cat,cls.rows)
  cls.blobs={n:(ROOT/b.DICTIONARY/n).read_bytes()for n in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']}
 def bad(self,fn,*args):
  with self.assertRaises((ValueError,AssertionError,UnicodeError,KeyError,struct.error)):fn(*args)
 def test_reproduce_all_resource_bytes(self):
  aa,rr=b.build_data(False);self.assertEqual(aa,self.assets);self.assertEqual(rr,self.report)
 def test_exact_scope_and_payload_denominators(self):
  self.assertEqual((self.report['selected_strings'],self.report['preserved_strings'],self.report['modified_members'],self.report['preserved_members']),(667,448,5,53))
 def test_stale_input(self):self.bad(b.checked,b'changed','0'*64,'fixture')
 def test_duplicate_audit_identity(self):
  a=copy.deepcopy(self.audit);a['entries'][1]=a['entries'][0];self.bad(b.select,a,self.cat,self.rows)
 def test_selection_source_hash(self):
  a=copy.deepcopy(self.audit);a['entries'][0]['source_line_sha256']='0'*64;self.bad(b.select,a,self.cat,self.rows)
 def test_draft_wording_drift(self):
  a=copy.deepcopy(self.audit);a['entries'][0]['draft_text']+='!';self.bad(b.select,a,self.cat,self.rows)
 def test_unknown_play_selection(self):
  a=copy.deepcopy(self.audit);next(x for x in a['entries']if x['id']=='global_en:IDS_BUTTON_PLAY')['required_font_families']=['FONT_SIMPLE'];self.bad(b.select,a,self.cat,self.rows)
 def test_protected_controls(self):
  self.bad(b.validate,r'First\n\nSecond\h',r'First\nSecond\h')
  self.bad(b.validate,r'First\h',r'First\g');self.bad(b.validate,'3 stars','4 stars')
 def test_no_raw_control_or_surrogate(self):
  self.bad(b.scan,'bad\ntext');self.bad(b.scan,'bad\ud800')
 def test_unchanged_full_roundtrip(self):
  out,p=b.recompose(self.raw,self.rows,{});self.assertEqual(out,self.raw);self.assertEqual(b.verify_parse(out,self.rows,{},p),1115)
 def test_source_overlap(self):
  rows=copy.deepcopy(self.rows);rows[1]['line_offset']=rows[0]['line_offset'];self.bad(b.recompose,self.raw,rows,self.selected)
 def test_unselected_line_corruption(self):
  out,p=b.recompose(self.raw,self.rows,self.selected);target=next((r,o,n)for r,o,n in p if r['id']not in self.selected);raw=bytearray(out);raw[target[1]+len(target[0]['prefix'])*2]^=1;self.bad(b.verify_strings,self.raw,bytes(raw),self.rows,self.selected,p)
 def test_BOM_corruption(self):
  out,p=b.recompose(self.raw,self.rows,self.selected);self.bad(b.verify_strings,self.raw,b'xx'+out[2:],self.rows,self.selected,p)
 def test_ABC_truncation(self):self.bad(b.abc,self.blobs['fe_font_simple.abc'][:-1])
 def test_ABC_nan(self):
  x=bytearray(self.blobs['fe_font_simple.abc']);struct.pack_into('<f',x,28,float('nan'));self.bad(b.abc,bytes(x))
 def test_ABC_unsorted_lookup(self):
  x=bytearray(self.blobs['fe_font_simple.abc']);x[74:76]=x[50:52];self.bad(b.abc,bytes(x))
 def test_missing_required_glyph(self):
  x=bytearray(self.blobs['fe_font_simple.abc']);n=struct.unpack_from('<I',x,24)[0];struct.pack_into('<I',x,24,n-1);bb=dict(self.blobs);bb['fe_font_simple.abc']=bytes(x[:-24]);self.bad(b.metrics,self.audit,bb,self.selected)
 def test_confirmed_metric_overflow_blocks(self):
  x=bytearray(self.blobs['fe_font_simple.abc']);n=struct.unpack_from('<I',x,24)[0]
  for i in range(n):struct.pack_into('<h',x,28+24*i+20,32000)
  bb=dict(self.blobs);bb['fe_font_simple.abc']=bytes(x);self.bad(b.metrics,self.audit,bb,self.selected)
 def test_JAM_truncation_and_tail(self):
  x=self.assets['global_en.group'];self.bad(b.independent_members,x[:-1]);self.bad(b.independent_members,x+b'\0')
 def test_JAM_sector_mismatch(self):
  x=bytearray(self.assets['global_en.group']);struct.pack_into('<I',x,556+8,3);self.bad(b.independent_members,bytes(x))
 def test_JAM_unknown_header_difference(self):
  x=bytearray(self.assets['global_en.group']);x[100]^=1;self.bad(b.verify_plan,self.source,bytes(x),self.report['writes'],self.report['body'])
 def test_overlapping_writers(self):
  w=copy.deepcopy(self.report['writes']);w.insert(1,w[0]);self.bad(b.verify_plan,self.source,self.assets['global_en.group'],w,self.report['body'])
 def test_protected_payload_difference(self):
  x=bytearray(self.assets['global_en.group']);x[5000]^=1;self.bad(b.verify_plan,self.source,bytes(x),self.report['writes'],self.report['body'])
 def test_output_overwrite_and_path_guards(self):
  self.bad(b.write_new,ROOT/'work',{});self.bad(b.write_new,ROOT/'work/analysis',{});self.bad(iso.gate,ROOT/'build/poc_menu_003');self.bad(iso.gate,ROOT/'original')
 def test_ISO_patch_boundaries(self):
  original=bytes(range(64));before=original[15:23];after=b'abcdefgh';parts=[patch_chunk(original[i:i+16],i,15,before,after)for i in range(0,64,16)];expected=original[:15]+after+original[23:]
  self.assertEqual(b''.join(parts),expected);v=verify_stream(io.BytesIO(original),io.BytesIO(expected+b'tail'),64,15,before,after,b'tail');self.assertEqual(v['prefix_compared_bytes'],64)
 def test_ISO_unexplained_write_and_append(self):
  src=b'0'*64;dst=bytearray(src);dst[20]=1;self.bad(verify_stream,io.BytesIO(src),io.BytesIO(dst),64,8,b'00',b'00',b'')
  self.bad(verify_stream,io.BytesIO(src),io.BytesIO(src+b'extra'),64,8,b'00',b'00',b'')
 def test_ISO_source_mismatch(self):self.bad(patch_chunk,b'0'*16,0,8,b'xx',b'yy')

if __name__=='__main__':unittest.main(verbosity=2)
