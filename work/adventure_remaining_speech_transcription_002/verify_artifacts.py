import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in json.loads((O/'input_pins.json').read_text()).items():assert sha(pathlib.Path(p))==h,p
for n,h in json.loads((O/'artifact_hashes.json').read_text()).items():assert sha(O/n)==h,n
print('PASS: frozen outputs and original evidence inputs unchanged; no ASR rerun')
j=json.loads((O/'source_identity.json').read_text());a=j['archive']
with pathlib.Path(j['iso']).open('rb') as f:
 f.seek(a['offset']);b=f.read(a['size']);f.seek(a['directory_entry_offset']);dr=f.read(len(bytes.fromhex(j['disc_directory_record_hex'])))
assert hashlib.sha256(b).hexdigest()==j['archive_sha256'] and dr.hex()==j['disc_directory_record_hex']
import struct
assert struct.unpack_from('<I',b,0x220)[0]==7
for m in j['members']:
 s=m['source'];d=json.loads((O/(m['suffix']+'_decode_map.json')).read_text())
 assert tuple(d['record_words'])==struct.unpack_from('<7I',b,s['record_offset'])
 assert hashlib.sha256(b[s['offset']:s['offset']+s['size']]).hexdigest()==s['sha256']
man=json.loads((O/'model_pins.json').read_text());M=O.parents[1]/'work/local_asr_tooling_001/models/medium.en'/man['revision']
for x in man['files']:assert sha(M/x['file'])==x['sha256']
print('PASS: original archive, directory, selected member records and pinned model files; no decoding or ASR')
