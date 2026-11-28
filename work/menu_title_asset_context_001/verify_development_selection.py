from pathlib import Path
import json,hashlib,struct
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
D=json.loads((O/'development_selection.json').read_text('utf8'));H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'work/expanded_text_resources_006/global_en.group').read_bytes();assert H(b)==D['resource006_archive_sha256']
with (R/D['final_iso']).open('rb') as f:
 f.seek(D['final_iso_directory_offset']);raw=f.read(8);assert raw.hex()==D['final_iso_directory_hex'];sector,size=struct.unpack('<II',raw)
 f.seek(sector*2048);assert f.read(size)==b
m=D['strings_member'];inf=b[m['offset']:m['offset']+m['size']];assert H(inf)==D['strings_sha256'];assert inf==(R/'work/expanded_text_resources_006/strings.inf').read_bytes()
assert D['exact_line'] in inf.decode('utf-16').splitlines()
cat=(R/'workspace/text/reports/draft_worklist_017.json').read_bytes();assert H(cat)=='85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8'
print('PASS: catalog017, resource006 and final ISO005 embedded strings match; runtime unobserved.')
