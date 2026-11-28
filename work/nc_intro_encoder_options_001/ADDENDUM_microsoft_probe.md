# Addendum: native buffer findings and Microsoft WMV8 capability probe

This addendum supersedes the priority of the rate-demand experiment in REPORT.md, which remains unchanged for provenance.

## Revised evidence and priority
The main investigation (work/nc_intro_runtime_corruption_001/REPORT.md) establishes candidate frames through screenshot frame 266 never exceed 55,282 bytes and identifies native allocation from biSizeImage=706,560 bytes in both source and candidate. Therefore neither an earlier >64 KiB frame nor a fixed 64 KiB capacity in that identified buffer explains the observed corruption. Original maximum picture size is a conservative comparative measurement, not a proved decoder capacity threshold. The original report's proposed <=34,186-byte acceptance gate is not a native correctness requirement and should not drive quality loss or repeated encodes.

Candidate GOP/keyframe structure is also materially different (58 I-frames, generally 12-frame intervals, versus six source keyframes). Native bitstream/prediction and fragment delivery remain live hypotheses. No single cause is established.

## Actual installed Microsoft encoder test
A small Python/ctypes host activated only the already-registered Windows WMV7/8 DMO, in-process, CLSID 7e320092-596a-41b2-bbeb-175d10504eb6. No registry, installation, service, persistent setting or game media access was involved.

Confirmed with S_OK results:
- IMediaObject activation.
- IPropertyBag, IPropertyStore and IWMCodecPrivateData query interfaces.
- GetOutputType enumeration: WMV1 and WMV2 (subtype 32564d57-0000-0010-8000-00aa00389b71).
- I420 input at 640x368, 333667 ticks/frame in 100-ns units.
- WMV2 partial output type, private data generation, and final output type acceptance.
- Six synthetic moving-square/gradient frames processed; six compressed output packets retrieved and independently decoded with existing PyAV to six 640x368 yuv420p frames. No game video or ISO was created. Synthetic packet bytes remained in memory.

Packet sizes: 24959, 52, 110, 143, 171, 67 bytes. First output has sync-point status, following five do not. Six frames are deliberately too few to establish GOP policy or throughput performance.

Generated private data: eee8be00. Parsed features: fps29, bitrate1768 in 1024bps units, mspel1, loop-filter0, ABT1, J-type1, top-left MV1, per-MB RL1, slice code4. Thus all six feature bits match original eebfbc80, including actual encoder-produced top-left MV1. This is not a transplanted header. Differences remain in declared bitrate and slice code (original1 versus generated4). The nominal requested VIDEOINFOHEADER bitrate was1768448; the encoder-generated private bitrate is its own result and was not rewritten.

## Output BITMAP/type data: important distinction
Full enumerated and final VIDEOINFOHEADER bytes are in microsoft_wmv8_probe.json, not merely extradata.

Generated default compressed output BITMAPINFOHEADER: biSize40, width640, height368, planes1, bitcount12, WMV2, biSizeImage353280. Private data appended gives a92-byte VIDEOINFOHEADER+private-data allocation. In contrast the existing game's ASF type-data uses biSize44, bitcount24, biSizeImage706560. These are not identical and must not be claimed to be an original-header match.

The Microsoft DMO GetOutputSizeInfo independently requests706560 output-buffer bytes (alignment1), even though its enumerated compressed type's biSizeImage is353280. This host allocated at least the requested capacity; it did not derive the allocation from biSizeImage. Future ASF construction must explicitly resolve this distinction against the native game's allocation rule. Do not copy this default type-data into the game or alter fields by guesswork.

## Recommended next decision
The installed Microsoft encoder is now a demonstrated usable WMV2 producer with the original feature bits. There is no availability blocker and no need to install an encoder.

Before any game-media candidate, prefer one further bounded synthetic compatibility preflight: establish a documented encoder configuration yielding original-like single-slice output and a correctly specified final compressed BITMAP/ASF type-data allocation, preserving true encoder private data. Check whether supported properties/input pixel format explain the 12bpp/353280 default and whether the desired fields are accepted and returned by the encoder. Do not bit-flip slice bits, because slice boundaries affect predictor state. If original-like single-slice output cannot be obtained through supported controls, explicitly decide whether a four-slice native diagnostic is useful rather than silently treating it as equivalent.

Only after that decision should one Microsoft-encoded nine-card diagnostic be built from the immutable original/render plan, maintaining approved text/timing/audio and comparing GOP, packet fragmentation and fields with fixed ISO015. It would test a different encoder implementation, not isolate the top-left flag as a sole cause. No such build is authorized or performed here. Native gameplay success remains untested.

## Reproduce / evidence
Run probe_microsoft_wmv8.py with the existing Python 3.12. It uses only standard-library ctypes plus already-installed PyAV for final in-memory software decode. It writes its JSON/log evidence here; it contains no game source read, remux, UI, emulator or network operation. Probe configuration changes exist only on the temporary COM object and are released on process exit.

- probe_microsoft_wmv8.py
- microsoft_wmv8_probe.json
- microsoft_wmv8_probe.log

Official configuration/private-data guidance:
https://learn.microsoft.com/en-us/windows/win32/medfound/configuringvideoencoding
https://learn.microsoft.com/en-us/windows/win32/medfound/usingvideocodecprivatedata
https://learn.microsoft.com/en-us/windows/win32/medfound/windows-media-video-7-and-8-encoders
Official SDK interface definitions cross-checked read-only:
https://raw.githubusercontent.com/microsoft/win32metadata/main/generation/WinSDK/RecompiledIdlHeaders/um/wmcodecdsp.h

The original report is preserved. The probe establishes local encoder availability, real WMV2 sample generation and software decoding only, not a native fix.

## Follow-up: documented thread control tested once
The official SDK defines g_wszWMVCNumThreads as _NUMTHREADS and Microsoft documents MFPKEY_NUMTHREADS for WMV9. The WMV7/8 supported-property page does not list it. A separate temporary-object probe attempted IPropertyBag::Write(_NUMTHREADS, VT_I4=1) once: returned E_FAIL 0x80004005. No successful encoder thread restriction is claimed. No guessed property name or slice-header modification was used. The default synthetic pipeline still emitted eee8be00 and all six packets decoded; detailed evidence is microsoft_wmv8_thread1_probe.json/.log and probe_microsoft_wmv8_thread1.py.

The host is sequential, but that does not establish the codec's internal thread count. No supported WMV8 slice-count control was identified in the consulted official property list. Therefore further diagnostic use must preserve the real generated slice-code4 bitstream/header, not call it original-equivalent. Precisely, FFmpeg interprets slice code4 at23 macroblock rows as floor(23/4)=5 rows per slice; the numeric code should not be loosely claimed to prove exactly four equal physical slices. Original code1 implies23 rows per slice.

The bounded capability investigation is complete. Before producing game footage, decide between a true slice-code4 Microsoft diagnostic (with explicit type-data compatibility work) or a separately scoped investigation into original-like single-slice output. Do not make single-slice success a promised configuration option.

Additional official source:
https://learn.microsoft.com/en-us/previous-versions/dd443367(v=vs.85)
