# WMV2 encoder options: bounded recommendation

## Result
Installed FFmpeg 7.1 cannot select the original top-left motion-vector predictor flag through its WMV2 CLI. Both the 7.1 official source and current trunk encode_ext_header hardcode top_left_mv_flag=0. Local encoder help exposes no override. Changing only extradata to advertise 1 is unsafe: in the decoder, when eligible neighboring vectors differ by at least 8, that flag causes an additional predictor-selection bit to be consumed. This is bitstream syntax, not descriptive metadata. No extradata edits were made.

A bounded-rate FFmpeg candidate is feasible, but it remains a separate valid bitstream with the flag at 0. It tests the resource-demand hypothesis, not predictor equivalence or proven native compatibility.

## Smallest first candidate
Start from the immutable original source and the existing nine-card render pipeline, preserving the approved strings, overlay masks, all 693 presentation frames, timing/holds, 640x368, 30000/1001, yuv420p, stream ordering, single-thread setup, copied WMA and ASF packet_size 20480. Do not transcode the already-lossy q2 candidate. Copy the renderer into a NEW candidate work directory, changing only its output/log locations and the video rate-control options below. Do not run the existing build.py because it targets existing artifacts.

Replace '-q:v 2' with:

-b:v 1700000 -maxrate:v 2400000 -bufsize:v 262144 -qmin:v 2 -qmax:v 31

Retain '-c:v wmv2'. Do not set minrate, force frames to skip, change GOP, resize, or modify the caption text/timing to meet the budget.

Rationale: 1.7 Mb/s targets the original-like nominal rate; 2.4 Mb/s is conservatively below the original metadata VBR Peak 2468158; 262144 bits is 32768 bytes, slightly below original observed maximum compressed picture 34186 bytes. These are initial experimental limits, NOT guarantees of actual maximum picture size, rolling-one-second payload, native decoder buffer suitability, or comparable visual quality. VBV buffer bits are not an ASF packet size and the original's 8740 ms Buffer Average must not be substituted blindly.

Local synthetic smoke test: 30 generated testsrc2 frames at the exact geometry/rate encoded to null with these options, exit 0. FFmpeg reported max/min/avg 2400000/0/1700000 and buffer 262144, no warning in that small test. This proves option acceptance only; no game footage was encoded and no native decoder was run.

Before any candidate reaches the game, independently inspect every compressed video picture and rolling-second payload using the same accounting as the main diagnosis. Reject the first candidate if max picture exceeds 34186 bytes, measured one-second payload exceeds the original 6.70 Mb/s baseline, VBV warnings occur, frame/PTS/audio preservation fails, or subtitle quality is unusable. Do not iterate a blind quality ladder. If it fails these gates, report the failed gate and decide whether two-pass rate allocation or the alternate encoder is worth a controlled experiment. A full software decode must pass, but cannot close the native corruption issue.

If it passes static gates, one native test of this pinned candidate can distinguish whether reducing demand is sufficient in the observed route. A pass still does not isolate bitrate alone, since rate control changes quantization and encoded decisions as well as demand. A fail does not prove top-left flag is the cause.

## Microsoft encoder alternative
Microsoft documents a genuine WMV7/8 encoder: CLSID_CWMVXEncMediaObject, IMediaObject/IMFTransform, output WMV2 and I420/IYUV/YV12 inputs. This is relevant and is distinct from WMV9 / WMV3.

Targeted local read-only check found the x64 COM registration {7e320092-596a-41b2-bbeb-175d10504eb6} pointing to C:\Windows\System32\wmvxencd.dll; both System32 and SysWOW64 copies exist, version 10.0.19041.6093. No component was instantiated, registered, installed, or reconfigured. Registration/file presence does not prove successful activation or usable output on this machine.

Installed FFmpeg exposes only native wmv1/wmv2; its Media Foundation encoders are h264_mf/hevc_mf and audio variants, not wmv2_mf. Thus this alternative is not a different FFmpeg codec switch. It requires a small DMO/MFT host (or an already-existing Windows Media Format writer), encoding the same approved rendered frames and importing the encoder-returned codec private data, then copying the original audio and producing/verifying the ASF container. Microsoft lists rate controls RAVG, RMAX, BAVG, BMAX, PASSESUSED and FOURCC, but does not promise the original top-left flag or Xbox compatibility. A bounded isolated capability probe would be the next step before building any candidate; do not promise a Microsoft-encoded fix based on its vendor name.

Do not switch to WMV3, H.264 or a new container. Custom FFmpeg predictor implementation would require corresponding per-picture/macroblock syntax and prediction changes with tests, not merely exposing the existing hardcoded field; that is outside this smallest experiment.

## Evidence and limits
Original and candidate identities and runtime symptoms were supplied by parent/main debugger. This worker read the existing build.py/render_plan.json/encode log to confirm the renderer command and executable location. No original or candidate media bytes changed, no playback/UI/emulator occurred, and writes were confined to this directory. The only encoding was synthetic frames to null.

Official sources checked 2026-11-08:
- https://ffmpeg.org/doxygen/7.1/wmv2enc_8c_source.html : encode_ext_header, lines 58-67; WMV2 flag hardcoded at source line 65.
- https://www.ffmpeg.org/doxygen/trunk/wmv2enc_8c_source.html : same flag hardcoded in current source at line 64.
- https://ffmpeg.org/doxygen/7.1/wmv2dec_8c_source.html : wmv2_pred_motion lines 375-383; syntax consequence of top_left_mv_flag.
- https://learn.microsoft.com/en-us/windows/win32/medfound/windows-media-video-7-and-8-encoders : encoder interfaces, formats and rate-control properties.
- https://sources.debian.org/src/mingw-w64/3.2.0-2/mingw-w64-headers/include/wmcodecdsp.h/ : CLSID numeric lookup cross-checked against local registration.

Local evidence: ffmpeg_version.txt, wmv2_encoder_help.txt, ffmpeg_full_help.txt, synthetic_rate_option_smoke.txt, windows_wmv8_registration.txt, windows_wmv8_dll_versions.txt. Installed FFmpeg executable is C:\Users\akuma\AppData\Local\Programs\Python\Python312\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe, libavcodec 61.19.100.

No native-compatible predictor flags, original-like measured game-content demands, successful Windows codec activation, or corruption fix is claimed by this investigation.
