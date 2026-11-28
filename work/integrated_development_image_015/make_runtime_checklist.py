import pathlib,json
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
m=json.loads((R/'work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json').read_bytes())
rows=[]
for c in m['cards']:
 i=c['presentation_media_pts_interval'];rows.append(f"- {c['card_id']}: {i['start_seconds']:.6f} to {i['end_seconds']:.6f} seconds; " + ' / '.join(c['proposed_lines']))
s='''# Future ISO015 runtime checklist

Status: NOT_RUN. This document is a checklist, not permission to launch xemu, operate a UI, or touch HDD/EEPROM. Runtime must wait for separate user authorization. Use the exact ISO hash from build/poc_integrated_1014_015/manifest.json; never substitute an earlier build. Record emulator version/settings, image hash and copied-cache/save provenance before observations. Do not touch the frozen HDD baseline to perform these checks.

Native video identity: video/nc_intro_en.wmv, SHA256 0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39,12248429 bytes,640x368 WMV2/WMA. Approval record SHA256 38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0. This is the first non-title intro only.

1. Boot the bound ISO through the intended XDVDFS consumer and enter the first intro via normal authorized play. Record actual loaded media/language and ensure it is the English-suffixed selected file, not cached content or another language fallback.
2. Play without skip. Observe all nine cards against the exact approved lines/times below. Check missing Hangul, clipping, line wrapping, placement, stale cards and readability. Time origin is media PTS; ASF timestamps round to1ms and are not necessarily identical to emulator wall-clock time.
3. Specifically observe the production declaration, ninja-clan wording, and final turn-lights-on line. Approval is contextual Korean wording, not proof of verbatim English transcription.
4. Continue through the held-black tail, the final caption and all original audio to at least23.0799546485 media seconds. Confirm no audio truncation, repeated ending, unexpected silence, decoder hang, loss of the final card or premature transition. The693-picture schedule includes546 source pictures and147 black-held frames. Source WMA/PCM equality is static media evidence, not observed runtime audio success.
5. Let playback finish naturally and observe the following game state, picture, audio and input responsiveness. Record completion time and any stall/error. Larger file/peak-throughput/decoder buffer behavior is untested until this run.
6. On subsequent authorized visits, skip early, during a caption, and near the black tail. Each must reach the expected next state without freeze, lingering subtitle/audio, corrupted menu or loss of input. Leave and re-enter/replay naturally and check all cards/audio reset correctly. Record any unreachable route as NOT_OBSERVED.
7. Exercise representative inherited paths: boot/menu/system warning, frontend/global fonts, loading text, HUD64/feedback and movie grades, character biographies/nine name images, dojo LifeUp/Donkey, both scifi exit images, and four combat-lock descriptions. Preserve existing unresolved dojo source/cache and lock-writer/normal-reachability limitations. See ISO014 independent RUNTIME_RECIPE.md for exact four combat-lock conditions and precedence checks. No inherited static result proves runtime015.
8. Record screenshots/video/logs bound to exact ISO015 and state. Separate PASS, FAIL, BLOCKED and NOT_OBSERVED per check. A single successful playback is not full-game or release approval. Any missing/degraded caption or broken completion reopens this media integration; do not silently reduce quality or overwrite the current image.

## Exact approved display cards

'''+ '\n'.join(rows)+'\n'
(W/'RUNTIME_CHECKLIST.md').write_text(s,encoding='utf-8')
