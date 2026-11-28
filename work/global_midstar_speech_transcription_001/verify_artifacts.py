import pathlib,json,hashlib,struct,wave
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p,h in read(O/'input_pins.json').items():assert sha(pathlib.Path(p))==h,p
for p,h in read(O/'artifact_hashes.json').items():assert sha(O/p)==h,p
for p,h in read(P/'work/global_ending_speech_inventory_001/input_pins.json').items():assert sha(P/p)==h,p
j=read(O/'source_identity.json');a=j['archive']
with pathlib.Path(j['iso']).open('rb') as f:
 f.seek(a['offset']);b=f.read(a['size']);f.seek(a['directory_entry_offset']);dr=f.read(len(bytes.fromhex(j['disc_directory_record_hex'])))
 for r in read(P/'work/global_ending_speech_inventory_001/code_evidence.json')['ranges']:
  f.seek(r['iso_offset']);d=f.read(len(bytes.fromhex(r['hex'])));assert d.hex()==r['hex']
assert hashlib.sha256(b).hexdigest()==j['archive_sha256'] and dr.hex()==j['disc_directory_record_hex']
assert struct.unpack_from('<I',b,0x220)[0]==485 and len(j['members'])==30
assert struct.unpack_from('<I',b,0x22c+485*28)[0]==28
for m in j['members']:
 s=m['source'];n=m['suffix'];d=read(O/(n+'_decode_map.json'));raw=b[s['offset']:s['offset']+s['size']]
 assert tuple(d['record_words'])==struct.unpack_from('<7I',b,s['record_offset'])
 assert hashlib.sha256(raw).hexdigest()==s['sha256']==sha(O/(n+'_source.wav'))
 assert raw==(O/(n+'_source.wav')).read_bytes()
 t=d['timing'];assert t['native_samples']==sum(x['samples'] for x in d['native_frames'])==s['encoded_samples']
 assert t['pcm_samples']==sum(x['samples'] for x in d['resampled_frames'])
 assert t['decoder_flush_samples']==sum(x['samples'] for x in d['native_frames'] if x['decoder_flush'])
 assert t['resampler_flush_samples']==sum(x['samples'] for x in d['resampled_frames'] if x['resampler_flush'])
 with wave.open(str(O/(n+'_16k_mono.wav'))) as w:assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,16000,t['pcm_samples'])
 asr=read(O/(n+'_asr_raw.json'));assert asr['status']=='machine_only_unreviewed' and not asr['translation_eligible']
 assert asr['pcm_sha256']==d['pcm_sha256']==sha(O/(n+'_16k_mono.wav'))
man=read(O/'model_pins.json');M=P/'work/local_asr_tooling_001/models/medium.en'/man['revision']
for x in man['files']:assert sha(M/x['file'])==x['sha256']
assert read(O/'inference_started.json')['script_sha256']==sha(O/'run.py')
execution=read(O/'execution.json')
assert (execution['device'],execution['compute_type'],execution['cpu_threads'],execution['num_workers'],execution['passes_per_member'],execution['priority_verified'])==('cpu','int8',2,1,1,16384)
assert all(s['priority']=='BelowNormal' for s in read(O/'actual_resource_samples.json'))
print('PASS: exact source archive, directory, members/code, prior inputs, frozen artifacts, decode accounting, one-pass evidence and model pins. No decoding or ASR rerun.')
