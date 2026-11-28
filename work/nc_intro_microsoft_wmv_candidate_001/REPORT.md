# Microsoft WMV8 local development diagnostic: qualified result

## Artifact and disposition
One ASF/WMV file was created: nc_intro_microsoft_wmv8.wmv, 4,261,025 bytes.
SHA-256: b2745afd0c85d8ff0afe8dcfb68f0ba589327d51161d00e2342241365abbb926.
This is a development VFR/sample-hold diagnostic, NOT a fixed-693-compressed-frame candidate, release, ISO, or native corruption fix. No game playback, UI, emulator, HDD, EEPROM, configuration, installation, upload, source-media write, or ISO generation occurred. All writes are in this directory.

## Exact inputs and implementation
The approved version2 wording/timing and nine-card manifest, original source, approved MP4, failed WMV, prior pipeline dependencies and font were pinned and rechecked unchanged (render_plan.json inputs). render.py executes the established pre-encode pipeline without changing layout, masks, font, scaling, or timing. The output raw I420 is exactly 693 640x368 frames: 546 original-content frames plus 147 held-final-background frames. There is no 40-pixel review header. Input glyph coverage and caption safe bounds passed.

The installed Microsoft CLSID_CWMVXEncMediaObject in wmvxencd.dll encoded CPU-only at below-normal host priority, sequential input. No unsupported internal single-thread guarantee is claimed. VIDEOINFOHEADER requested 1,768,448 bps and 333667 nominal 100-ns ticks/frame; individual timestamps/durations are rational-grid rounded from 30000/1001, not accumulated-rounded timestamps. No bitrate/quality ladder, feature-bit patch, slice patch, or source private-data transplant was used. No explicit RAVG/RMAX/BAVG/VBR override was made; encoder default rate-control policy remains unspecified. Source-like nominal bitrate is a request, not a constant-output-rate claim.

## Type-data and buffer proof
A six-frame synthetic preflight accepted WMV2 with bitcount24/biSizeImage706560; GetOutputCurrentType returned those actual fields. GetOutputSizeInfo independently required706560 bytes. Genuine codec-produced private data is eee8be00, with original-like six feature bits including top-left MV1; slice code4 differs from source code1. Full genuine negotiated VIDEOINFOHEADER is retained in final_encoder_result.json, together with defaults and current returned type.

ASF was serialized by existing PyAV/FFmpeg, using a video stream template solely for container parameters, explicitly replacing extradata with genuine DMO output and bitrate with1768448, and importing original WMA packets. Verification independently reparsed final ASF: 640x368,24bpp,biSizeImage706560, WMV2, genuine eee8be00. BITMAP biSize44 in ASF includes the appended4 codec bytes versus40 in the DMO VIDEOINFOHEADER. No byte patching was done. Both fields relevant to the previously identified native allocation agree with the original-sized706560 buffer. This establishes container mapping, not decoder correctness.

## Important frame-count finding
All693 input timestamps were accepted;555 nonempty packets decoded. Every original input index0..545 was emitted. The138 omitted inputs are exclusively held-tail duplicates. Every omitted raw I420 frame was proven byte-identical to the most recently emitted input, not merely caption-equivalent. See omitted_frame_equivalence.json.

The official WMV7/8 _PRODUCEDUMMYFRAMES=true property returned S_OK but did not add nonempty output; its555 packet payloads exactly match the default encode. A synthetic12-identical-frame probe showed one nonempty frame then timestamped S_FALSE/zero-length outputs. Setting the property after output negotiation invalidates the output type (AllocateStreamingResources0x80040203); setting after input negotiation and before output negotiation still produces zero-length repeat outputs. The probe scripts/logs retain this evidence. A transient probe variable-name collision was corrected before the retained final repeat-probe result; no artifact relies on that failed run.

The initial encode and one same-settings diagnostic replay are retained because the first strict count assertion stopped before serializing detailed metadata. Their compressed payload files are byte-identical. The subsequent documented-property trial is also identical. No repeated media-quality search occurred.

A sample-and-hold model proves all693 approved presentation positions retain the intended exact cue state, with every caption start, end and blank interval represented by a real encoded transition. Last black frame is input685 at22.856s; approved input692 is also identical black. Original audio packets, order, timestamps, durations and complete decoded PCM including flush match exactly. Valid PCM ends23.079954648526076s. Final ASF duration23.405s equals the prior approved-pipeline WMV duration and extends beyond the approved final presentation tick23.089733s. This is sufficient for offline sample-hold scheduling equivalence, NOT proof that the game holds the final video sample until audio drain. No output timestamps or end durations were invented or rewritten.

## Verification
- Strict full FFmpeg video/audio decode with -xerror -err_detect explode: exit0.
-555/555 genuine nonempty packets decoded at their expected approved-grid times; no original motion inputs omitted.
-All9 decoded captions and lines visually reviewed in decoded_contact.jpg, upright geometry and safe margins intact; caption clearing verified at real transition packets.
-Blank output is visually black, not mathematically exact: cleared luma ranges15..18,13..19,and14..21 with means essentially16; chroma128. This low-amplitude lossy residual is recorded without claiming perfect pixel clearing.
-All original WMA packet properties and payload hashes, PCM hashes/sample counts/timing, and frozen input pins match.
-Fixed693-encoded/decoded-frame gate did not pass. Human picture-quality approval and native sample-hold/audio-drain/skip/re-entry compatibility remain open.

## Resource comparison
Source:4,964,933 compressed video bytes; maximum picture34,186 bytes; peak rolling1s6,695,928 bits.
Failed FFmpegq2:12,001,488 video bytes; maximum78,011 bytes; peak1s13,466,808 bits.
Microsoft diagnostic:4,034,096 video bytes; maximum47,002 bytes; peak1s2,695,208 bits.
These are comparative measurements, not a native decoder-capacity threshold. Source demux has689 video packets but546 decoded content pictures; packet counts must not be confused with presentation pictures.

## Remaining decision
Use this pinned VFR diagnostic only if its stated sample-hold/native end-drain uncertainty is acceptable for the next controlled test. Otherwise investigate the installed WMV8 repeated-frame representation further before any packaging. Do not call the ISO015 corruption fixed until the exact candidate is tested on the actual target.

## Official sources
https://learn.microsoft.com/en-us/windows/win32/medfound/windows-media-video-7-and-8-encoders
https://learn.microsoft.com/en-us/windows/win32/medfound/mfpkey-producedummyframesproperty
https://learn.microsoft.com/en-us/windows/win32/medfound/storingcompressedmediainavifiles
https://raw.githubusercontent.com/microsoft/win32metadata/main/generation/WinSDK/RecompiledIdlHeaders/um/wmcodecdsp.h

## Exact final-duration gate (latest parent clarification)
The approved full video timeline ends at23.1231s (693/29.97002997). The final real encoded black sample begins22.8561667s; its DMO duration remains the genuine one-frame duration, not an invented extension. ASF reports23.405s driven by the original compressed audio packet timeline, matching the prior pipeline artifact. The sample-hold content and caption transition proof is complete, but an independent ASF description guaranteeing exactly23.1231s final video hold has NOT been established. Consequently this file is retained as a diagnostic intermediate only, not promoted as a ready-to-package candidate. The precise blocker is container/native end-of-video hold semantics, not missing Korean wording, lost motion, audio alteration, decoder errors, or authorization denial. No further encoding or time rewriting is attempted.

## Empty DMO samples versus ASF dummy packets
The property-specific official page defines dummy frame entries but does not promise a nonzero byte count. The separate ASF/AVI page describes8-byte dummy frames. This actual installed WMV8 returns S_FALSE/zero bytes with the submitted timestamp/status for duplicates. This is not classified as codec failure: preserving that empty sample at the host/ASF-writer boundary remains unresolved. Read-only source inspection found143 small ASF packets, each5 bytes (8effffff28), accounting for689 source packets versus546 decoded pictures. Source packet syntax is not assumed reusable with the new slice4 bitstream. No source dummy packet was transplanted and no dummy syntax was fabricated. source_small_dummy_packets.json records those actual packets/timestamps.
