# Original-content title codec baseline 001

2026-11-08. One bounded, file-only FFmpeg 7.1 experiment. This is a local diagnostic candidate, not an adopted Korean animation, unchanged-round-trip equivalence, product input, release, or Xbox compatibility result. No source edits, image edits, runtime, playback, UI, installation, save access, or upload occurred. Every auxiliary FFmpeg process used CREATE_NO_WINDOW.

## Finding

The installed WMV2 encoder and ASF muxer can encode the original visual content with all 300 original millisecond object timestamps and preserve the original compressed WMA payloads and audio endpoint. The 76 hold intervals are represented as explicitly encoded repeated pictures rather than source skip objects. All 76 remain exactly identical to the preceding candidate picture when decoded by this FFmpeg build, so this recipe introduces no decoded hold shimmer in this sample.

That does not preserve source video bytes or protected pixels. It also does not preserve the original skip-object structure, video codec-private bytes, stream IDs, preroll, buffering or headers. Only this one original English movie and this one recipe were tested. No broader codec corpus or real Xbox decoder was tested.

## Frozen recipe

experiment.py verifies source SHA-256, decodes only the original movie to 224 unmodified yuv420p frames, and expands the 76 source hold objects by repeating the exact corresponding raw source frame. There is no RGB conversion or image editing. A balanced setpts expression explicitly assigns every timestamp from timed_object_schedule.csv; a nominal raw-input rate is not used to choose output timestamps. summarize.py independently checks source decode PTS against the existing extraction manifest.

Encoding selects WMV2 explicitly, 640x480 yuv420p, q:v 2, GOP 300, one video thread, encoder timebase 1/1000, passthrough timestamps, 20480-byte ASF packets, and original audio stream copy. q:v 2 is an experimental setting, not user-approved quality. No shortest, output duration cap, or 224-frame CFR collapse is used. The exact command arrays and return codes are in commands.json; the exact PTS expression is in pts_filter.txt. Recipe reconstruction and output are limited to this directory.

## Timing and audio

- Source: 300 video objects, 224 decoded new pictures plus 76 skip holds. Candidate: 300 objects and 300 decoded pictures.
- Every normalized video object PTS is identical, including the last at 9974 ms. Every candidate decoded frame PTS matches the corresponding source object.
- All 29 compressed WMA media-object payload hashes and normalized timestamps are identical, as is WMA type-specific data.
- Decoded PCM SHA-256 is identical: c072b4089c06f617e6c70f9e2248f5bc7f782a4fb6490a9eb5f16336d06788c5.
- Audio decoded endpoint remains 10.098526077097505 seconds. Source container duration 12.970 seconds was not used as a presentation-length target. Final video display completion remains a runtime consumer question, not inferred from a duration header.

## Container and codec changes

- Size: 2,786,393 to 4,301,643 bytes. Packets: 136 to 210. Both use fixed 20480-byte packets.
- Preroll: 6486 to 3100 ms. Play-duration field: 194560000 to 131980000 (100 ns units). Send-duration field: 129700000 to 100980000 (100 ns units). Creation-date and bitrate fields also change; inspect result.json and both ASF reports. Candidate maximum-bitrate header 264024 is not a measured peak bitrate or evidence of decoder buffer suitability.
- Source WMA/video stream IDs 1/2 become 2/1. Video remains WMV2 640x480, but codec-private bytes change efffac80 to 40c3b480. WMA bytes remain identical.
- Source and candidate header-object membership, every reassembled media-object payload hash/size/PTS, and packet send ranges are recorded in source_asf.json and candidate_asf.json. This is not an assertion of buffer-model equivalence.

## Numerical visual baseline

Metrics compare all 300 presentation objects equally, not weighted by wall-clock duration. Full-frame values cover all YUV420 samples. Protected-region values cover luma only in the existing provisional review envelopes, not accepted edit masks. Full per-object errors and PSNR are retained in pixel_metrics.json; no visual approval or semantic segmentation is inferred.

- All YUV: 43,201,124 / 138,240,000 samples changed (31.2508%); MAE 0.49450, maximum absolute error 19/255.
- Copyright luma: 2,456,965 / 4,627,200 samples changed (53.0983%); MAE 1.04799, max 19.
- Settled TM luma: 171,036 / 288,144 changed (59.3578%); MAE 1.11743, max 13.
- Moving TM luma: 97,274 / 148,608 changed (65.4568%); MAE 1.05027, max 12.
- Whole-frame-protected initial/flash/fade/tail objects: 7,166 / 7,372,800 YUV samples changed; max 5. Thus exact protected-pixel identity fails even outside title lettering.
- Protected film top/right strips also differ, with full aggregate counts in verification_summary.json.
- All 76 source-hold transitions have zero candidate-to-previous-candidate YUV sample differences. This preserves decoded same-picture behavior on this FFmpeg build despite changing compressed structure.

## Boundaries and next decision

This answers the narrow schedule/audio feasibility question positively without major codec work. It does not satisfy exact round-trip equivalence or authorize accepting lossy protected pixels. Before a Korean movie can be adopted, human-selected animation scope and codec tolerance, exact pre-encode protected masks/clean references, consumer buffer/header compatibility and runtime presentation must still be resolved. This experiment supplies a loss baseline rather than selecting any of those choices. No additional encoder variants were tried.

## Integrity and reproduction

Source SHA-256 before and after: 0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40.
Candidate SHA-256: 6dd9bb5a248c4a3b86d567ff33f835a9845e3187dcb446eca0acb092c1a36c3e.
FFmpeg binary SHA-256: 2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3. Exact binary path, Python identity and input hashes are recorded in result.json. Version output is in version.txt.

For reproduction, copy experiment.py and summarize.py into a fresh sibling work directory and run experiment.py then summarize.py with the same Python and FFmpeg binary. The script refuses to overwrite an existing candidate/result. It reads the same immutable original and frozen schedule. No repeat encode was performed here; reproducible inputs/recipe are recorded, but independent second-build byte identity is not claimed. Output logs can contain process-address variation. All local candidate/source bytes must remain local and excluded from source-control/distribution.
