import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ConsumerAuditTests(unittest.TestCase):
 def test_evidence_bytes_and_coverage(self):
  d=json.loads((ROOT/'work/analysis/ui_font_consumers_001.json').read_text(encoding='utf-8'));b=(ROOT/'extracted/disc/default.xbe').read_bytes()
  self.assertEqual(hashlib.sha256(b).hexdigest(),d['source_xbe_sha256'])
  self.assertEqual(len(d['entries']),21);self.assertEqual(sum(len(x['references']) for x in d['entries']),97)
  self.assertFalse(d['runtime_verified'])
  for e in d['evidence']:
   raw=bytes.fromhex(e['bytes_hex']);self.assertEqual(raw,b[e['file_offset']:e['file_offset']+len(raw)])
   self.assertEqual(raw,b''.join(bytes.fromhex(i['bytes_hex']) for i in e['instructions']))
  for path,digest in d['source_files'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)
  byid={x['id']:x for x in d['entries']}
  self.assertEqual(byid['global_en:IDS_ATTRACT_BUTTON']['required_font_families'],['FONT_SIMPLE'])
  self.assertEqual(byid['global_en:IDS_MAIN_MENU_TITLE']['required_font_families'],['FONT_ORNATE'])
  for x in d['entries']:
   for r in x['references']:
    if r['attribute']=='lock':self.assertTrue(r['unresolved'])
  self.assertEqual({k:len(v) for k,v in d['required_repertoires'].items()},{'FONT_ORNATE':35,'FONT_SIMPLE':95})
if __name__=='__main__':unittest.main()
