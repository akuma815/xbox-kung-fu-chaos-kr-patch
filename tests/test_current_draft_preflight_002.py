"""Read-only independent checks of current318 proposals and nine biographies."""
import hashlib
import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads((ROOT/p).read_bytes())
class CurrentDraftChecks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.report=read('qa/logs/draft_text_preflight_002.json')
  cls.base=read('workspace/text/source/global_en_strings.json')
  cls.source={r['id']:r for r in cls.base['records']}
  cls.values={};cls.bindings={}
  for b in cls.report['bindings']:
   d=read(b['draft_path']);v={e['id']:e['draft_text']for e in d['entries']}
   if b['id']in cls.values:raise ValueError('Duplicate binding')
   cls.values[b['id']]=v[b['id']];cls.bindings[b['id']]=b
 def test_exact_current_denominator(self):
  self.assertEqual((len(self.source),len(self.values)),(1115,318))
  self.assertEqual(self.report['untouched_records'],797)
  self.assertEqual(len(set(self.values)&set(self.source)),318)
 def test_all_input_hashes(self):
  for p,h in self.report['inputs'].items():self.assertEqual(sha((ROOT/p).read_bytes()),h,p)
 def test_source_ranges_and_separate_rebuild(self):
  raw=(ROOT/self.base['source_path']).read_bytes();pos=0;parts=[];untouched=0
  for r in self.base['records']:
   start=r['line_offset'];end=start+r['line_size'];self.assertGreaterEqual(start,pos)
   self.assertEqual(raw[start:end],bytes.fromhex(r['raw_line_hex']))
   parts.append(raw[pos:start])
   if r['id']in self.values:parts.append((r['prefix']+self.values[r['id']]+r['suffix']).encode('utf-16le'))
   else:parts.append(raw[start:end]);untouched+=1
   pos=end
  parts.append(raw[pos:]);joined=b''.join(parts)
  self.assertEqual(untouched,797)
  self.assertEqual(len(joined),self.report['proposal_simulation_size'])
  self.assertEqual(sha(joined),self.report['proposal_simulation_sha256'])
  self.assertEqual(len(joined[2:].decode('utf-16le').splitlines()),1116)
 def test_protected_token_sequences(self):
  count=0
  for identity,v in self.values.items():
   source=self.source[identity]['raw_value'];pattern=r'<0\.[789]>|\\[nhfarsjtgbx]'
   self.assertEqual(re.findall(pattern,source),re.findall(pattern,v),identity)
   self.assertFalse(any(ord(c)<32 for c in v),identity)
   count+=len(re.findall(pattern,v))
  self.assertEqual(count,84)
 def test_new_scopes_disjoint(self):
  old={r['id']for r in read('workspace/text/reports/draft_worklist_007.json')['records']}
  level={e['id']for e in read('workspace/text/translation/level_titles_draft_001.json')['entries']}
  compact={e['id']for e in read('workspace/text/translation/compact_ui_draft_001.json')['entries']}
  self.assertEqual((len(old),len(level),len(compact)),(244,46,28))
  self.assertFalse(old&level or old&compact or level&compact)
  self.assertEqual(old|level|compact,set(self.values))
 def test_no_product_claim(self):
  for k in ['simulated_INF_saved','product_selection_changed','human_approval','distribution_eligible','runtime_verified','semantic_or_layout_approval']:self.assertIs(self.report[k],False)
 def test_biography_catalog_is_separate(self):
  b=read('workspace/text/reports/biography_worklist_001.json')
  self.assertEqual((b['profile_count'],b['logical_units'],b['source_physical_rows']),(9,119,434))
  self.assertEqual(b['human_approved_units'],0);self.assertEqual(b['build_selected_units'],0)
  for p,h in b['inputs'].items():self.assertEqual(sha((ROOT/p).read_bytes()),h,p)
 def test_full_biography_row_links(self):
  catalog=read('workspace/text/reports/biography_worklist_001.json');base=read('workspace/text/source/frontend_en_longtext_001.json');assets={a['name']:a for a in base['assets']};units=0;physical=0
  for p in catalog['profiles']:
   d=read(p['draft_path']);r=read(p['independent_review']);self.assertEqual(r['reviewed_draft']['sha256'],sha((ROOT/p['draft_path']).read_bytes()))
   a=assets[d['source_asset']];rows={r['id']:r for r in a['rows']};seen=set();physical+=len(rows)
   for e in d['entries']:
    self.assertFalse(seen.intersection(e['original_row_ids']));seen.update(e['original_row_ids']);units+=1
    self.assertEqual(sha(b''.join(bytes.fromhex(rows[i]['raw_hex'])for i in e['original_row_ids'])),e['source_raw_sha256'])
    self.assertIsNone(e['target_physical_rows'])
  self.assertEqual((units,physical),(119,434))
if __name__=='__main__':unittest.main()
