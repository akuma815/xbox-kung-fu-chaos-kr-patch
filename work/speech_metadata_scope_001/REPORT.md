# Speech metadata scope 001

## Result
Exactly the two already-extracted adventure grade-four alternatives were examined. Neither spch payload contains a readable transcript or caption. Both are a count followed by fixed four-byte binary records. This check supplies no authoritative source words and does not upgrade the earlier machine transcription.

A useful additional invariant: interpreting each record only descriptively as little-endian uint16 plus two bytes, the uint16 values sum to exactly 65535 in both alternatives. The third byte is exclusively 0 or 127; when zero, the fourth byte is also zero. This is consistent with normalized interval/envelope data, but timing units, mouth animation, amplitude and phoneme interpretations remain hypotheses until a consumer is identified. No phoneme labels or text IDs were established.

## Exact bounded source evidence
All offsets below are relative to each preserved source WAV, not decoded PCM. RIFF length plus 8 equals file length. Each file contains exactly fmt, data, spch, with no unparsed tail or hidden additional chunk. The format payload is 20 bytes and identifies Xbox ADPCM 0x0069, mono 22050 Hz.

- 01_source.wav: 49416 bytes; SHA-256 750a5e253aa33bd2494f3cec8c2193a73cdf0d2134c30da34c183e994e1d9f0a. Original ISO extent begins at 22921216, from the earlier independently verified extraction identity. fmt header 12, payload 20..40; data header 40, payload 48..49296; spch header 49296, payload 49304..49416, 112 bytes. Count 27 at 49304, records 49308..49416.
- 02_source.wav: 41908 bytes; SHA-256 241fe77e4c07889e1d85200ff212233ccae15a2b9b2022f93fba1b3119007402. Original ISO extent begins at 23265280. fmt header 12, payload 20..40; data header 40, payload 48..41808; spch header 41808, payload 41816..41908, 92 bytes. Count 22 at 41816, records 41820..41908.

Intervals are half-open. evidence.json preserves every non-audio chunk byte, each chunk hash and extent, all 49 record bytes and offsets, complete member identity, and the prior source-identity record. No printable ASCII sequence of four or more bytes occurs in either spch payload. The structural evidence is more informative than that heuristic absence: all bytes are accounted for by the count and fixed records. No source transcript was recovered, and no words were reconstructed from filenames or ASR.

## Consumer boundary
Original extracted XBE SHA-256 is ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. The already-established standalone WAV reader 0x1A2310..0x1A2476 explicitly builds only RIFF, fmt and data chunk requests. It calls the generic chunk finder at 0x1A2570. This check captures both exact instruction ranges, bytes and hashes. The reader does not request spch in this path.

A single exact whole-XBE literal check found neither spch nor hcps bytes. That is not an exhaustive consumer proof: a loader may use positional access, transformed data, computed identifiers or another representation. A narrow inspection of manager+0x1744 references led to constructor, lookup and diagnostic enumeration, not a concrete spch registration/consumer. No inferred graph edge is promoted. Therefore the actual spch consumer remains unresolved; the evidence cannot establish that the game never uses this metadata.

## Stop and claim limits
Stop equivalent audio/chunk scans. These two original spch chunks are not a replacement for reviewed English source words. Normalized timing/envelope is a plausible hypothesis, not verified caption timing or phoneme decoding. No claim is made that all game audio lacks subtitles, that other archives lack source text, or that an unused path was proved. This result neither changes nor implements the separate owned-caption design from closing_speech_path_001.

Only work/speech_metadata_scope_001 was written. No new audio extraction, audio decode, listening, ASR, translation, integration, image change, title/movie access, asset edit, ISO read, runtime/UI/input, HDD/EEPROM change, install or external service occurred. The source ISO provenance is reused from the pinned prior extraction, not reverified against the ISO in this pass. No new transcript artifact exists.

## Reproduction
Run `python -B work/speech_metadata_scope_001/analyze.py` from the project root. It verifies source hashes, exact RIFF boundaries, the fixed-record invariants, XBE identity, exact reader ranges, prior-input hashes and byte-identical evidence.json. Both initial generation and independent reread reproduction passed. This is static analysis and artifact verification, not runtime verification.
