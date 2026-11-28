import pathlib,json,hashlib,sys
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
v=json.loads((O/'verification.json').read_text('utf8'));r=json.loads((O/'render_plan.json').read_text('utf8'));m=v['compatible_preview']
c=av.open(m['output']);fs=list(c.decode(audio=0));c.close();v['audio']['preview_last_sample_end_seconds']=float(fs[-1].pts*fs[-1].time_base)+fs[-1].samples/fs[-1].sample_rate
v['visual_review']={'actual_decoded_compatible_frames_inspected':[126,135,193,194],'actual_decoded_lossless_frames_inspected':[],'result':'Readable complete Korean glyphs; original English and branding retained; no overlap or clipping seen; added caption absent on blurred exit. Normal-speed playback and runtime overscan not tested.'}
assert all(sha(pathlib.Path(k))==s for k,s in v['prior_pins'].items())
(O/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf8')
report=f'''# JAM affiliation caption: development review only

## Result
One proposed additive layout is ready for local review: `{m['output']}`.
SHA-256: {m['sha256']}; {m['bytes']} bytes. Standard H.264 yuv420p CRF16 + AAC192k MP4, 640x480. No native WMV, ISO, game input or user state was changed. The wording/layout is unapproved and not distribution eligible.

Caption: **Argonaut Games PLC 그룹 소속**. The original English sentence, Just Add Monsters logo, character and moving shadow remain. Source WMV SHA-256: {r['source_sha256']}.

## Revision002 conservative layout choice\nCaption shifted upward2px, with a24px(5%) bottom margin. This is a chosen preview safe-area design, not user approval or proven console capacity. Revision001 remains unchanged. Exact wording/font14px/frame timing/fade are unchanged.\n\n## Layout and timing
- Existing project-preview Windows font Malgun Gothic Bold (`malgunbd.ttf`),14px, gray110/255, centered. Font SHA-256 {r['font_sha256']}. All characters verified in cmap; no replacement or missing glyph. Font file not redistributed.
- Half-open ink bounds x213..425,y442..456. The source English soft bounds end at y432:10px gap,24px bottom margin. Underlying source pixels within the caption bounds are at least249/255 across all active pictures; no source shadow or glyph is covered there.
- All209 pictures and exact source PTS retained. Caption visible on frames124..193, presentation interval[4.133,7.033)s. Frame193 at6.433s remains held for0.600s, matching the source gap. Caption is absent from frame194(7.033s), before the blurred exit, through final black frame208(7.500s). No added fade-out over the blur.
- Entrance opacity matches measured original-text core contrast: frames124..131 approximately12.15%,24.33%,36.70%,49.15%,61.39%,73.62%,85.95%,98.84%; full from132. Render plan records every frame and measurement. This is source media scheduling, not measured Xbox wall-clock/skip behavior.

## Preservation and verification
Lossless RGB H.264 proof master `jambanner_korean_caption_review.mp4` preserves every decoded source RGB pixel outside the exact caption mask on every picture; all inactive pictures are entirely identical. The compatible MP4 is deliberately a lossy video transcode for common playback, so it does not claim RGB identity. Its minimum full-frame RGB PSNR against the proof master is {m['minimum_rgb_psnr']:.3f}dB; picture count and exact timestamps match. Both master and compatible final files were fully decoded. Compatible representative decoded frames126,135,193,194 were visually inspected: complete caption, no clipping or overlap, English/logo/shadow intact, cleared exit.

Audio uses the original WMV stream as its input and was re-encoded as lossy AAC192k. No listening, speaker playback or ASR occurred; speech versus music/effects remains unresolved. All342,016 source samples/channel are covered after measured1024-sample encoder priming. Correlations are0.99986649/0.99986316, RMS ratios0.99825722/0.99840569. This is NOT compressed WMA or decoded PCM identity. Measured source-to-preview audio frame-boundary difference is at most22.6644ms at one irregular source timestamp; exact intended source audio PTS is not claimed. Most named source frame boundaries differ by less than1ms. Every measured boundary is retained in verification.json. Decoded preview audio ends at{v['audio']['preview_last_sample_end_seconds']:.9f}s; player holds the source final black picture naturally during the audio tail. The compatible preview copies AAC packets and their timestamps exactly from the proof master. A future native candidate must separately preserve original compressed WMA.

## Files and limits
- render_plan.json: wording, source/font pins, glyph check, exact caption bounds, source PTS, per-frame opacity and background measurements.
- verification.json: RGB identity proof, full compatible decode, all timestamps, lossy video metrics, decoded PCM comparison and audio boundary map.
- compatible_decoded_contact_sheet.png and compatible_*.png: screenshots from the final compatible MP4, not just planned composites.
- build_preview.py, make_compatible.py: reproducible local-only build procedure using already installed project tools, two codec threads, below-normal priority.

All files in the previous two banner evidence directories and sealed preview001 were hashed before and after and remain unchanged. No paused title work, warning, crate label, emulator, UI/input, HDD, EEPROM, saves, settings, installation, upload or external transmission. No denied/pending/uncertain action. This is a proposed review artifact only: no human layout approval, normal-speed viewing, hearing, Xbox output/overscan, native video compatibility or integrated localization claim.
'''
(O/'REPORT.md').write_text(report,'utf8')
(O/'artifact_hashes.json').write_text(json.dumps({p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in O.iterdir() if p.is_file() and p.name!='artifact_hashes.json'},indent=2),'utf8')
print('finished',m['sha256'], 'audioend',v['audio']['preview_last_sample_end_seconds'])

