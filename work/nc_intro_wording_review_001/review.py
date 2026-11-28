import hashlib, json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = Path(__file__).resolve().parent
draft_path = root / 'work/nc_intro_context_review_003/partial_korean_working_draft.json'
source_path = root / 'work/nc_intro_subtitles_001/quality_review_002/review_transcript.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = '9be5f25c81fdd2d75254d59a24bb50cf4e43ab6acce5dcb11f72fb24443f85b8'
draft = json.loads(draft_path.read_text(encoding='utf-8'))
source = json.loads(source_path.read_text(encoding='utf-8'))
checks = {'draft_sha256_matches_assignment': sha(draft_path) == expected,
          'source_sha256_matches_draft_binding': sha(source_path) == draft['inputs'][0]['sha256'],
          'ordered_ids_match': [c['cue_id'] for c in draft['cues']] == [c['cue_id'] for c in source['cues']],
          'all_original_source_fields_unchanged': all(all(d.get(k) == v for k,v in s.items()) for d,s in zip(draft['cues'],source['cues'])),
          'eight_source_groups': len(source['cues']) == len(draft['cues']) == 8,
          'only_five_proposals': [i+1 for i,c in enumerate(draft['cues']) if c['korean_working_proposal'] is not None] == [1,4,5,6,7],
          'all_ineligible_unapproved_unselected': all(all(c[k] is False for k in ['translation_eligible','auditory_verified','human_approved','selected_for_build','distribution_eligible','presentation_interval_selected']) for c in draft['cues'])}
frames = json.loads((root/'work/nc_intro_visual_context_001/frames.json').read_text(encoding='utf-8'))
viewed = [f for f in frames['frames'] if f['requested_decoder_seek_seconds'] in [4,16]]
checks['viewed_still_hashes_match'] = all(sha(root/f['path']) == f['sha256'] for f in viewed)
checks['approved_lights_term_retained'] = draft['cues'][4]['korean_working_proposal'] == '라이트!'
checks['four_no_repetitions_retained'] = draft['cues'][6]['korean_working_proposal'] == '아니, 아니, 아니, 아니!'
result = {'scope':'Independent five-unit wording review, not human approval or source verification',
          'draft_sha256':sha(draft_path),'source_sha256':sha(source_path),'checks':checks,
          'all_pass':all(checks.values()),'actually_viewed_decoded_stills':viewed,
          'limits':'No audio listening, final layout, subtitle display timing, glyph/encoding, or runtime verification. No source or draft writes.'}
(out/'machine_identity_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert result['all_pass'], result
print(json.dumps(result,ensure_ascii=True,indent=2))
