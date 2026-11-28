# Adventure intro speech review 001

## Result and limits
Exactly two previously untranscribed source members were extracted and processed once each. Static consumer code establishes rotating alternatives, not consecutive lines. The hypotheses below are not verified speech, approved translations, caption timing or product input. No listening or speaker identification was performed. English was forced, not independently detected. No Korean free prose, SRT, renderer or game integration was created. All five earlier adventure outro and 35 GLOBAL hypotheses were preserved without rerunning them.

## Consumer context before inference
Original extracted XBE SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635 was verified. consumer_evidence.json pins exact source bytes, addresses, disassembly, table rows and the caller jump table. It is original-XBE evidence only, not a product-version comparison or runtime observation.

Selector 0xB5FE0 reads current scene fields +0x1C/+0x20 from global 0x38D9F8. It scans 32-byte rows from 0x364910 to the -1 sentinel. The unique (2,1) row at 0x364930 has count 2, initial counter 0, and pointers at 0x364940/44 to ang_intro_advcs_10 / ang_intro_advcs_11. At 0xB6011..0xB6022 it selects the OLD index then stores (old+1) modulo count. It requests ONE selected name via 0xB4B60 at 0xB6052. With initialized counter and matching scene fields this rotates _10, _11, _10. Archive order places _11 before _10; storage order is not consumption order. Persisted or reset counter state and repeated real visits were not observed.

One raw E8 caller candidate, 0x12D63B, lies within function 0x12D5C0. The jump table at 0x12DA20 maps state field [object+8] value 1 to 0x12D629, which invokes the selector after scene/mode gates. On non-null return it stores wrapper identity at owner+0x5D4. The actual game-event meaning, writers of that state, complete scene-field initialization, and all indirect callers remain unresolved. Thus this is a scene-associated introductory speech path, not an ending-result speech or a confirmed particular camera shot.

Prior closing_speech_path_001/ADDENDUM_002.md and bridge_evidence_002.json establish the generic type-8 archive-to-resident bridge: last backslash and .wav removal, bounded base-name storage and hash lookup, backing archive/member retention, and voice start/stop ownership. Both new names fit the limit, both exact records are type 8, and the table's names match normalization. These facts connect stored identity to the static consumer; they do not prove actual selected language, loaded scene, runtime start, end or audible latency. Existing outro-caption design does not automatically apply here.

## Raw machine hypotheses
### intro_10
- " This time, you star as raider of the haunted tomb!" (PCM-relative segment 0.0..2.64 s)
- " You must steal golden rings before scary vampires suck you dead!" (PCM-relative segment 3.04..6.58 s)

Member adventure_closing_scene\ang_intro_advcs_10.wav; record +640; archive +167936; ISO 23085056; 84600 bytes; SHA-256 bed52d36030da72e3cf417a4e28a825248252440a8de9e0f58c58e3d717954ee.
Native 150016 samples / 22050 = 6.803446712018 s; PCM 108856 samples / 16000 = 6.803500000000 s. Decoder flush 0; resampler flush 17 samples. Inference wall 5.388803 s; CPU 10.765625 s.
Lowest model word scores (not calibrated correctness): " you" 0.719459, " suck" 0.727110, " raider" 0.763574, " haunted" 0.832365, " This" 0.839191.
Segment metrics: avg_logprob=-0.284833709, no_speech_prob=0.005861695; avg_logprob=-0.284833709, no_speech_prob=0.005861695.

### intro_11
- " Time to channel your inner rodent, because for this scene, you are trapped like a rat in a maze!" (PCM-relative segment 0.0..4.9 s)

Member adventure_closing_scene\ang_intro_advcs_11.wav; record +584; archive +55296; ISO 22972416; 64424 bytes; SHA-256 1e3a6ed78ac6e5e48574a75f7ce42a1e45aa4bc2e88589b2a55bf1acab77730b.
Native 114176 samples / 22050 = 5.178049886621 s; PCM 82849 samples / 16000 = 5.178062500000 s. Decoder flush 0; resampler flush 16 samples. Inference wall 5.023431 s; CPU 10.062500 s.
Lowest model word scores (not calibrated correctness): " rat" 0.690951, " Time" 0.833755, " are" 0.972068, " in" 0.972927, " because" 0.977910.
Segment metrics: avg_logprob=-0.206447968, no_speech_prob=0.003532364.

Review questions: confirm _10's exact article/number around "raider", the collectible phrase "golden rings", and "suck you dead" without silently correcting these machine strings. Confirm _11's "channel your inner rodent" and "trapped like a rat in a maze". These are human-review targets, not corrections or uncertainty resolved by high confidence. Raw JSON preserves all tokens, words, probabilities and timings; no gaps or tails are declared silent.

## Decode, model and resource provenance
run.py adapts the prior verified adventure_remaining_speech_transcription_002 decoder and selects only these two members. It validates the original disc directory record, full archive hash, all seven archive records/names/extents/hashes, selected type 8 and exact RIFF sizes. Original archive offset 22917120, size 391168, SHA-256 99b4ce7b9ab9ffe9fc6e31ca6063e17424ca20ea7487c584b0eb362aa929cdb1. Whole original ISO hash is inherited (3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2), not recomputed.

Each source RIFF, including spch metadata, is byte-identical to its original member. fmt is Xbox ADPCM 0x69, mono 22050 Hz, 36-byte blocks, 64 samples/block. Existing PyAV selected adpcm_ima_xbox; actual native sample counts equal data_bytes/36*64. Generic IMA-WAV 65-sample assumptions were not used. Decode maps preserve packet hashes, positions, timestamps, native/resampled frame cumulative ranges and explicit flush. ASR used the exact saved 16 kHz mono PCM. PCM time is not game time, and word/segment times are not adopted caption boundaries.

Existing offline Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3 was used after verifying every model manifest hash. model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. Model files and installed package/decoder versions are pinned. CPU int8, 2 threads, 1 worker, no GPU; beam 5, temperature 0, English forced, no VAD, no previous-text conditioning or prompt. inference_started.json guards against repeats and pins the exact script. Both raw outputs, execution.json and DONE confirm completion. stderr contains only deprecation warnings.

Actual inference PID 31216 verified priority 16384 before imports and at completion, with WinAPI calls in that process. External sampling mistakenly followed the venv launcher PID 23756 rather than inference PID; those 30 Normal-priority samples are retained but are not inference-priority evidence. Model load 2.609532 s; load plus inference 13.023772 s; process CPU 24.625000 s. The external working-set/CPU samples likewise describe only the launcher, so no inference-memory or whole-system-impact measurement is claimed. The inference process did self-verify actual BelowNormal class (16384) before importing ASR and again after both clips.

## Preservation and next discriminating check
integrity_after.json verifies original archive/member identities, directory record, model pins, selected prior artifacts and README/STATUS hashes. All writes stayed inside this new directory. No original/product edits, previous artifact changes, UI/focus/playback, xemu, HDD/EEPROM, titlemovie/mockup access, installation or upload occurred.

The bounded source extraction and two one-pass hypotheses are finished. The smallest source-context check is tracing writes to [object+8] entering 0x12D5C0 case 1 and the (2,1) scene initialization/counter reset to name the actual event without a narrative guess. Wording needs authorized review of these exact original clips or an authoritative transcript. Do not rerun ASR to manufacture agreement. Translation and later caption/runtime work remain separate gates.

Files: consumer_evidence.json; source_identity.json; archive_member_inventory.json; intro_10_source.wav / intro_11_source.wav; each corresponding _16k_mono.wav, _decode_map.json and _asr_raw.json; model_pins.json; execution.json; resource_samples.json; preservation_before.json; integrity_after.json; artifact_hashes.json. verify.py performs read-only frozen-hash checks without ASR.
