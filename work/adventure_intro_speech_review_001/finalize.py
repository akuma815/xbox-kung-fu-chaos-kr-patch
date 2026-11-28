import pathlib,json,hashlib,struct
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
checks={}
for n in ['preservation_before.json','input_pins.json']:
 pins=load(n)
 for p,want in pins.items():assert h(pathlib.Path(p))==want,p
 checks[n]=len(pins)
identity=load('source_identity.json'); inv=identity['archive']
with pathlib.Path(identity['iso']).open('rb') as f:
 f.seek(inv['offset']);archive=f.read(inv['size']);assert hashlib.sha256(archive).hexdigest()==identity['archive_sha256']
 f.seek(inv['directory_entry_offset']);assert f.read(len(bytes.fromhex(identity['disc_directory_record_hex']))).hex()==identity['disc_directory_record_hex']
for m in load('archive_member_inventory.json')['members']:assert hashlib.sha256(archive[m['offset']:m['offset']+m['size']]).hexdigest()==m['sha256']
manifest=load('model_pins.json');model=P/'work/local_asr_tooling_001/models/medium.en'/manifest['revision']
for f in manifest['files']:assert h(model/f['file'])==f['sha256']
assert h(O/'run.py')==load('inference_started.json')['script_sha256']
res=load('resource_samples.json');assert load('inference_started.json')['priority']==16384
execution=load('execution.json');assert execution['priority_verified']==16384
(O/'integrity_after.json').write_text(json.dumps(dict(all_pass=True,pins_checked=checks,archive_sha256=identity['archive_sha256'],seven_member_hashes_verified=True,model_files_verified=len(manifest['files']),inference_priority_self_verified_start_and_end=16384,launcher_samples_not_inference=len(res)),indent=2))
intro='''# Adventure intro speech review 001

## Result and limits
Exactly two previously untranscribed source members were extracted and processed once each. Static consumer code establishes rotating alternatives, not consecutive lines. The hypotheses below are not verified speech, approved translations, caption timing or product input. No listening or speaker identification was performed. English was forced, not independently detected. No Korean free prose, SRT, renderer or game integration was created. All five earlier adventure outro and 35 GLOBAL hypotheses were preserved without rerunning them.

## Consumer context before inference
Original extracted XBE SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635 was verified. consumer_evidence.json pins exact source bytes, addresses, disassembly, table rows and the caller jump table. It is original-XBE evidence only, not a product-version comparison or runtime observation.

Selector 0xB5FE0 reads current scene fields +0x1C/+0x20 from global 0x38D9F8. It scans 32-byte rows from 0x364910 to the -1 sentinel. The unique (2,1) row at 0x364930 has count 2, initial counter 0, and pointers at 0x364940/44 to ang_intro_advcs_10 / ang_intro_advcs_11. At 0xB6011..0xB6022 it selects the OLD index then stores (old+1) modulo count. It requests ONE selected name via 0xB4B60 at 0xB6052. With initialized counter and matching scene fields this rotates _10, _11, _10. Archive order places _11 before _10; storage order is not consumption order. Persisted or reset counter state and repeated real visits were not observed.

One raw E8 caller candidate, 0x12D63B, lies within function 0x12D5C0. The jump table at 0x12DA20 maps state field [object+8] value 1 to 0x12D629, which invokes the selector after scene/mode gates. On non-null return it stores wrapper identity at owner+0x5D4. The actual game-event meaning, writers of that state, complete scene-field initialization, and all indirect callers remain unresolved. Thus this is a scene-associated introductory speech path, not an ending-result speech or a confirmed particular camera shot.

Prior closing_speech_path_001/ADDENDUM_002.md and bridge_evidence_002.json establish the generic type-8 archive-to-resident bridge: last backslash and .wav removal, bounded base-name storage and hash lookup, backing archive/member retention, and voice start/stop ownership. Both new names fit the limit, both exact records are type 8, and the table's names match normalization. These facts connect stored identity to the static consumer; they do not prove actual selected language, loaded scene, runtime start, end or audible latency. Existing outro-caption design does not automatically apply here.

## Raw machine hypotheses
'''
parts=[intro]
for suffix in ['intro_10','intro_11']:
 a=load(suffix+'_asr_raw.json');d=load(suffix+'_decode_map.json');m=d['source'];t=d['timing']
 parts.append(f"### {suffix}\n")
 for s in a['segments']:parts.append('- '+json.dumps(s['text'])+f" (PCM-relative segment {s['start']}..{s['end']} s)\n")
 parts.append(f"\nMember {m['name']}; record +{m['record_offset']}; archive +{m['offset']}; ISO {m['iso_offset']}; {m['size']} bytes; SHA-256 {m['sha256']}.\n")
 parts.append(f"Native {t['native_samples']} samples / 22050 = {t['native_seconds']:.12f} s; PCM {t['pcm_samples']} samples / 16000 = {t['pcm_seconds']:.12f} s. Decoder flush {t['decoder_flush_samples']}; resampler flush {t['resampler_flush_samples']} samples. Inference wall {a['wall_seconds']:.6f} s; CPU {a['cpu_seconds']:.6f} s.\n")
 words=[w for s in a['segments'] for w in s['words']];low=sorted(words,key=lambda w:w['probability'])[:5]
 parts.append('Lowest model word scores (not calibrated correctness): '+', '.join(json.dumps(w['word'])+f" {w['probability']:.6f}" for w in low)+'.\n')
 parts.append('Segment metrics: '+ '; '.join(f"avg_logprob={s['avg_logprob']:.9f}, no_speech_prob={s['no_speech_prob']:.9f}" for s in a['segments'])+'.\n\n')
parts.append('''Review questions: confirm _10's exact article/number around "raider", the collectible phrase "golden rings", and "suck you dead" without silently correcting these machine strings. Confirm _11's "channel your inner rodent" and "trapped like a rat in a maze". These are human-review targets, not corrections or uncertainty resolved by high confidence. Raw JSON preserves all tokens, words, probabilities and timings; no gaps or tails are declared silent.

## Decode, model and resource provenance
run.py adapts the prior verified adventure_remaining_speech_transcription_002 decoder and selects only these two members. It validates the original disc directory record, full archive hash, all seven archive records/names/extents/hashes, selected type 8 and exact RIFF sizes. Original archive offset 22917120, size 391168, SHA-256 99b4ce7b9ab9ffe9fc6e31ca6063e17424ca20ea7487c584b0eb362aa929cdb1. Whole original ISO hash is inherited (3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2), not recomputed.

Each source RIFF, including spch metadata, is byte-identical to its original member. fmt is Xbox ADPCM 0x69, mono 22050 Hz, 36-byte blocks, 64 samples/block. Existing PyAV selected adpcm_ima_xbox; actual native sample counts equal data_bytes/36*64. Generic IMA-WAV 65-sample assumptions were not used. Decode maps preserve packet hashes, positions, timestamps, native/resampled frame cumulative ranges and explicit flush. ASR used the exact saved 16 kHz mono PCM. PCM time is not game time, and word/segment times are not adopted caption boundaries.

Existing offline Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3 was used after verifying every model manifest hash. model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. Model files and installed package/decoder versions are pinned. CPU int8, 2 threads, 1 worker, no GPU; beam 5, temperature 0, English forced, no VAD, no previous-text conditioning or prompt. inference_started.json guards against repeats and pins the exact script. Both raw outputs, execution.json and DONE confirm completion. stderr contains only deprecation warnings.
''')
parts.append(f"\nActual inference PID {load('inference_started.json')['pid']} verified priority 16384 before imports and at completion, with WinAPI calls in that process. External sampling mistakenly followed the venv launcher PID {res[0]['pid']} rather than inference PID; those {len(res)} Normal-priority samples are retained but are not inference-priority evidence. Model load {execution['model_load_wall_seconds']:.6f} s; load plus inference {execution['total_wall_seconds']:.6f} s; process CPU {execution['cpu_seconds']:.6f} s. The external working-set/CPU samples likewise describe only the launcher, so no inference-memory or whole-system-impact measurement is claimed. The inference process did self-verify actual BelowNormal class (16384) before importing ASR and again after both clips.\n")
parts.append('''
## Preservation and next discriminating check
integrity_after.json verifies original archive/member identities, directory record, model pins, selected prior artifacts and README/STATUS hashes. All writes stayed inside this new directory. No original/product edits, previous artifact changes, UI/focus/playback, xemu, HDD/EEPROM, titlemovie/mockup access, installation or upload occurred.

The bounded source extraction and two one-pass hypotheses are finished. The smallest source-context check is tracing writes to [object+8] entering 0x12D5C0 case 1 and the (2,1) scene initialization/counter reset to name the actual event without a narrative guess. Wording needs authorized review of these exact original clips or an authoritative transcript. Do not rerun ASR to manufacture agreement. Translation and later caption/runtime work remain separate gates.

Files: consumer_evidence.json; source_identity.json; archive_member_inventory.json; intro_10_source.wav / intro_11_source.wav; each corresponding _16k_mono.wav, _decode_map.json and _asr_raw.json; model_pins.json; execution.json; resource_samples.json; preservation_before.json; integrity_after.json; artifact_hashes.json. verify.py performs read-only frozen-hash checks without ASR.
''')
(O/'REPORT.md').write_text(''.join(parts),encoding='utf8')
(O/'artifact_hashes.json').write_text(json.dumps({p.name:h(p) for p in O.iterdir() if p.is_file() and p.name!='artifact_hashes.json'},indent=2))
print('VERIFIED AND REPORTED')
