# intro_en: bounded source-audio classification

## Supported result
The verified general intro contains the installed recording named `music/kung_fu_fightin_original.wav` throughout most of its measured content. Combined with source credits identifying "Kung Fu Fighting," artist Carl Douglas, and the previously sampled fighting-montage stills, this supports classifying the clip as a licensed-song-backed action montage, rather than treating the failed ASR output as an ordinary dialogue transcript. This is an audio identity result, not a listening claim, lyric transcription, or proof that spoken overlays are absent. No final subtitle exclusion or release decision is made.

The source credits alone were not used to bind the song to the video. Direct waveform matching provides that binding. No new ASR, external reference audio, package/model installation, playback, UI, emulator, title asset, or live HDD/EEPROM access occurred.

## Exact sources and finite candidate scope
Project root: G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos.

- Target: video/intro_en.wmv, ISO offset 3433689088, length 17388981, SHA-256 fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb. The existing local verified copy was rehashed. It is not kfc_logo.
- Existing mono 16 kHz analysis WAV SHA-256 d7bc945d24b7c973f53b4693e193f954b6e0216295a71c2021156f479a462b93. This cumulative decoded-sample clock is the time coordinate below, not original container PTS or runtime time.
- Matching source music/kung_fu_fightin_original.wav: ISO offset 2646276096, length 33357960, SHA-256 b62b5a34b361b16c502235056387983f23685bbf324e9c156669a0b4374e750d. PCM s16le stereo 44100 Hz, decoded at 4 kHz mono for comparison; approximately 189.104 s.
- Negative candidate music/enter_the_dragon_original.wav: ISO offset 2435790848, length 24830788, SHA-256 fe74edc75091c62dc2beabf1502ae5b240a079a6b824004df4c0a6fd235f9b3a. Approximately 140.764 s.
- extracted/jam/front_end_en/credits.inf lines 331–339 identifies the licensed Enter the Dragon theme (Lalo Schifrin) and Kung Fu Fighting (Carl Douglas). Exact line excerpt and file hash are retained. Credits are original extracted source metadata; no claim of a fresh extraction of the entire archive is made.
- Reviewed existing exact English/common archive inventory: 24 archives, 1267 members. The five stereo PCM exceptions all belong to global_common.streams and are global/fireworks/end_1star_01.wav through end_5star_01.wav. Their names, source coordinates and existing hashes are retained in five_pcm_members.json. These are fireworks-end candidates, not evidence of five dialogue/music tracks. They were not decoded or semantically classified by hearing.
- finite_music_inventory.json retains the root music list. Only the two source files whose names plausibly correspond to the licensed credits were decoded. No level-score corpus or unrelated demo assets were searched.

## Measurement and strength
Existing FFmpeg 7.1 decoded each input to 4000 Hz mono float samples. Python/NumPy used FFT cross-correlation to find the strongest absolute normalized zero-mean waveform correlation for each non-overlapping 4-second intro window from 0 to 64 s across each of the two complete candidate tracks. No time stretching or learned features. Candidate coordinate resolution 0.00025 s is algorithmic, not a claim of audible boundary precision.

- Intro 0–4 -> music 12.16525–16.16525 s: correlation +0.952099.
- Intro 4–8 -> music 16.16525–20.16525 s: +0.947709.
- Intro 8–12 -> music 20.16525–24.16525 s: +0.616766; this mixed window spans an alignment change.
- Every window from intro 12–64 s selects music time = intro time +14.532 s. Correlations range +0.1689 to +0.4348, with coherent alignment across all 13 consecutive windows. These are mixed-track matches, not a claim the song is the only signal.
- The other licensed candidate has absolute best-window scores no higher than approximately 0.086, with inconsistent coordinates.
- Independent representation check: 512-sample Hann spectra, 128-sample hop, bins 4–239, log(1+ magnitude), centered per frequency over time. Matched log-spectral correlations are 0.948 and 0.989 in the opening two windows; 0.296–0.498 in 12–64 s. Reversing candidate spectral frame order gives roughly -0.075 to +0.077 over 12–64 s. This is a comparison control, not a calibrated statistical significance test.
- One-second checks at the two already found lags support an alignment transition around 9–10 s, not an exact splice-time determination. The two lag values differ by 2.36675 s, consistent with an edit relative to the full track. No sample-exact edit claim is made.
- At intro 58–59 and 62–63 s, matching correlations are +0.8566 and +0.7316. Music therefore remains numerically identifiable well after the ASR's last guessed words.

All full coordinates and scores are in waveform_matches.json and spectral_and_boundary_checks.json. Scripts contain the exact operations and FFmpeg command arrays/logs are retained. Candidate decoded PCM was held only in memory, not saved as new music files. One CPU thread per FFmpeg/NumPy workload, BELOW_NORMAL priority set and checked for success; no GPU.

## What remains unresolved
The existing ASR segments are machine guesses only. Raw output and source analysis were preserved. Segments 2–12 cover 29.98–56.02 s, with no-speech probability about 0.7655 and shared avg_logprob about -0.72. Their lyric-like words are neither accepted nor reproduced/transcribed/translated here. The long first segment has compression ratio 24.7778 and cannot supply dialogue evidence.

The short candidate utterance windows 56.02–56.32 s and 57.08–57.72 s remain unresolved. Their machine guesses are not verified words, speakers, or proof of speech. The song is also present in the surrounding windows, so matching it cannot determine whether those guesses reflect overlaid character speech, song vocals, or effects. Nor can this method prove that other parts of 0–56 s contain no spoken overlays. Music-bed presence is stronger evidence than speech absence.

The tail 64–68.2667 s was not semantically classified. One-second numerical RMS is very small at 66–68 s, but this is not a human silence determination; the final fractional second is not covered by those 1-second boundary checks. Do not call the entire untranscribed tail silent.

asr_metadata_and_timing.json includes raw segment metrics (without guessed words) and each overlapping native audio-sample mapping frame. Use the prior full ffmpeg_audio_sample_map.json / packet_and_decoded_times.json when converting cumulative PCM positions to source PTS. Do not blindly add a fixed offset; source timing is nonuniform and the decoder has a final flush.

## Smallest useful next step
Human original-audio review of one bounded 55.5–58.2 s span, if separately permitted, to classify the two short candidates as speech, song vocal, or effect and establish any actual words. This recommendation is not authorization to play it. A music identity result does not authorize excluding lyrics/dialogue from the user's chosen localization scope. No subtitle/caption build was started.

## Preservation and delivery limits
Only work/intro_en_audio_classification_001 was created/written. input_integrity_after.json confirms each pinned original/prior evidence file unchanged after comparison; final integrity is recorded separately. Full ISO hash was not recomputed; only the two candidate extents were newly read/hashed, and the target's existing verified copy was rehashed. Original/raw ASR files were not edited. No game source modification, translation, upload, distribution, UI action, or runtime claim. This report and numeric evidence are an investigation artifact, not a release or distributable game patch.
