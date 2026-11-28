from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

P = Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
W = P / 'work/iso016_selection_record_001'
def sha(b):
    return hashlib.sha256(b).hexdigest()
def read(n):
    return (P / n).read_bytes()
def create(n, b):
    with (P / n).open('xb') as f:
        f.write(b)
def js(o):
    return (json.dumps(o, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

expected = {
 'README.md': '33e683de6bb9bccffdb8ba8c968959fdd386d095d7c59225d8a5b03fd0d67ded',
 'docs/STATUS.md': '092805d98fdf748ab0667733d6f23ad5742f7bf1997bb7f0e5e7a064e647f707',
 'work/integrated_development_image_016/PACKAGE_FREEZE.json': 'b3c0ec40d9473da8ce021ca8341962f9264410e09261094292ef7ff8ed41654c',
 'work/integrated_image_independent_verify_016/PACKAGE_FREEZE.json': 'b7e4fdcddbdd692d013c5eca23d4d49945b402be9303b364a5fdac0d806cc705',
 'work/nc_intro_microsoft_independent_verify_001/artifact_manifest.json': '0c70b8220b06ae86806ce37e726a17353c0dc39679091aa5f456fdd6b0e13845',
 'workspace/text/translation/nc_intro_iso016_development_selection_001.json': '2816f48e3bf658e3d47a8cde414f15b701cd76ae341018ca62807296338a47ab',
 'workspace/text/translation/nc_intro_user_approval_001.json': '38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0',
 'docs/iso015_video_corruption_001.json': '02a136679837df227c91fd75865ab5c275911a65989a6044bfc25f9fb56d70f0',
 'docs/current_runtime_hdd.json': '9549b7065ff7be6546a334b0742e0ccd3e2680f3a9991e1b9fa52269909c34cc',
 'docs/build_retention_001.json': 'ffb01b38e9b512493de338b1af7100af4cc6fd3a2a744952f25108b09f292fd9',
}
for n, h in expected.items():
    assert sha(read(n)) == h, n
for n in ['work/integrated_development_image_016/PACKAGE_FREEZE.json', 'work/integrated_image_independent_verify_016/PACKAGE_FREEZE.json']:
    data = json.loads(read(n))
    for relative, identity in data['files'].items():
        b = (P / n).parent.joinpath(relative).read_bytes()
        assert sha(b) == identity['sha256'], relative
        assert len(b) == identity['bytes'], relative

now = datetime.now(timezone.utc).isoformat()
iso = 'build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso'
iso_sha = '9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf'
assert (P / iso).stat().st_size == 3486906368
# Full artifact hashing is already sealed in the producer and independent reviewer.
# This record does not reread the active HDD or repeat the multi-GB verification.
selection = {
 'schema_version': 1, 'created_utc': now,
 'selection_id': 'KFC-DEVELOPMENT-ISO016',
 'status': 'CURRENT_STATIC_COMPARISON_TEST_BASELINE',
 'artifact': iso, 'sha256': iso_sha, 'bytes': 3486906368,
 'previous_selection': 'docs/development_selection_015.json',
 'source_composition': 'Immutable source and sealed source-derived write graph, never a patched ISO as build input',
 'evidence_pins': {n:h for n,h in expected.items() if n not in ['README.md', 'docs/STATUS.md']},
 'independent_report': 'work/integrated_image_independent_verify_016/FINAL_REPORT.md',
 'independent_report_sha256': sha(read('work/integrated_image_independent_verify_016/FINAL_REPORT.md')),
 'delta_from_015': {
   'changed_logical_files': ['video/nc_intro_en.wmv'], 'identical_files': 399,
   'video_sha256': '68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d',
   'video_bytes': 4261025, 'offset': 3482644480, 'sector': 1700510, 'zero_padding': 863,
   'original_movie_allocation_preserved': True,
 },
 'static': {'producer': 'PASS_STATIC_DEVELOPMENT_ONLY', 'independent': 'PASS_STATIC_DEVELOPMENT_ONLY', 'files': 400, 'directories': 23, 'source_changed_files': 9, 'source_identical_files': 391, 'retained_input_pins_independent': 5902, 'retired_images_absent': 15},
 'population': {'source_strings': 1115, 'selected_strings': 1014, 'held_strings': 101, 'video_groups': 8, 'video_cards': 9},
 'media': {'video_packets': 562, 'decoded_pictures': 555, 'terminal_skip_packets': 7, 'middle_duplicate_positions_held': 131, 'approved_presentation_positions': 693, 'original_wma_packets_and_pcm_unchanged': True},
 'approval_scope': 'Exact version2 Korean wording, reviewed timing and presentation remain approved. Native codec quality is not human-approved or proven.',
 'runtime': 'NOT_RUN', 'reported_corruption_fixed': False, 'release_eligible': False,
 'current_issue': 'docs/iso015_video_corruption_002.json',
 'runtime_checklist': 'work/integrated_development_image_016/RUNTIME_CHECKLIST.json',
 'next': 'Fresh authorized test of the exact016 on Ninja Challenge: former card3a corruption, all nine cards, last spoken line, natural character-selection transition, then skip/re-entry.',
 'preservation': {'retain015_as_failure_reference': True, 'retired_ISOs_not_recreated': True, 'active_hdd_record': 'docs/current_runtime_hdd.json', 'no_ui_hdd_eeprom_or_config_action_in_this_build': True},
}
issue = {
 'issue_id': 'ISO015-NCINTRO-RUNTIME-CORRUPTION-001', 'revision': 2, 'created_utc': now,
 'state': 'OPEN_AWAITING_NATIVE_COMPARISON',
 'prior_observation': 'docs/iso015_video_corruption_001.json',
 'prior_observation_sha256': expected['docs/iso015_video_corruption_001.json'],
 'observation': 'User screenshot of ISO015 shows card3a with colored bands and rectangular corruption. The same decoded frame is clean offline.',
 'technical_findings': [
  'No relocation or changed non-video file defect was found by full source and filesystem checks.',
  'A simple compressed-picture over64KiB cause is not supported at the observed timestamp.',
  'FFmpeg WMV2 and source differ in prediction flags and burst size; no individual failure mechanism is established.',
  'Installed Microsoft WMV8 produced matching source feature flags, with slice code4 versus source1. Native acceptance remains unproved.',
  'Tail7 preserves all555 real packet bytes/pixels and original WMA/PCM. Seven terminal all-skip packets extend beyond the final audio endpoint.',
 ],
 'rejected_changes': [
  'Blind copy of codec-private flags without matching compressed syntax',
  'Insertion of skip packets into middle holds: native rounding-state behavior is not established',
  'Repeated old-image reconstruction just to satisfy deleted comparison inputs',
 ],
 'hypotheses_remaining': ['Native decoder compatibility or workload issue', 'Native sample-hold or terminal skip/audio-drain behavior may differ from offline decoding'],
 'comparison_candidate': 'docs/development_selection_016.json',
 'evidence': ['work/nc_intro_runtime_corruption_001/REPORT.md', 'work/nc_intro_microsoft_wmv_candidate_001/REPORT.md', 'work/nc_intro_microsoft_tail_dummy_002/REPORT.md', 'work/nc_intro_microsoft_independent_verify_001/TAIL_ADDENDUM.md', 'work/integrated_image_independent_verify_016/FINAL_REPORT.md'],
 'next': selection['next'],
 'closure': 'Not fixed by static qualification. Native comparison and relevant transition regressions are required; single root cause is still unproved.',
 'current_restrictions': ['No UI/xemu operation without a new applicable permission', 'No active HDD/EEPROM access or mutation', 'Preserve015 and approved subtitle wording/timing', 'No deleted old-ISO regeneration'],
}
old_status = read('docs/STATUS.md').decode('utf-8')
old_readme = read('README.md').decode('utf-8')
remaining = old_status[old_status.index('## 남은 영상·엔딩·이미지'):old_status.index('## 이번 작업 종료 지점')]
status = '''# 쿵푸 카오스 진행 기록 053

2026-11-08 UTC. 최신 정적 비교 시험본은 **ISO016**입니다. ISO015에서 실제 영상 깨짐이 보고돼, 확정 자막의 문구·시각·배치를 유지한 채 Microsoft WMV8로 다시 인코딩한 첫 비타이틀 영상을 새 ISO에 넣었습니다. 제작 검사와 별도 독립 정적 검사가 끝났습니다. **게임에서 깨짐이 해결됐는지는 아직 확인하지 않았습니다.** 현재 결과는 비교 시험용이며 배포 후보가 아닙니다.

## 현재 결과와 다음 판별

원본과 실패 영상의 같은 시점 화면은 오프라인에서 정상 복원됩니다. 단순 64KiB 압축 프레임 초과 설명은 관찰 시점과 맞지 않으며, 코덱 예측 옵션·데이터량·게임 디코더 차이 중 어느 하나를 확정 원인으로 삼지 않았습니다. 기존 FFmpeg 후보와 다른 정식 Microsoft WMV8 결과를 비교 시험 후보로 만들었습니다. 실제 깨짐 이슈는 계속 열려 있고 현재 기록은 docs/iso015_video_corruption_002.json입니다. 첫 신고와 화면은 001 기록 및 qa/screenshots/iso015_user_video_corruption_001.png에 그대로 보존합니다.

다음 핵심 작업은 별도 허가 후 정확한 ISO016으로 닌자 챌린지 영상을 재생하는 것입니다. 현재 백그라운드 빌드나 분석 작업은 모두 끝났으며, 실행 중이라고 표시하지 않습니다. 화면·입력·xemu·설정·실사용 HDD·EEPROM을 이 조사에서 조작하지 않았습니다.

## ISO016과 정적 검증

build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso

SHA256: 9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf

크기: 3,486,906,368바이트. 현재 선택은 docs/development_selection_016.json입니다. 원본에서 누적 변경을 다시 구성했으며 ISO015는 비교 입력으로만 읽었습니다. 삭제한 이전 ISO 15개는 다시 만들지 않았습니다.

- 독립 파서로 400개 파일과 23개 디렉터리를 검사했습니다. ISO015와 비교해 video/nc_intro_en.wmv 한 파일만 바뀌고 나머지 399개는 동일합니다. 1,014개 선택 번역과 폰트·HUD·이미지·실행 코드를 유지했습니다.
- 전체 원본-결과 변경, 보호 구간, 나머지 모든 바이트, 역복원, 원본 영상 할당 보존, 파일 참조, 패딩, EOF 검사를 통과했습니다. 원본 대비 변경은 기존 범위대로 9개 파일입니다.
- 새 영상은 오프셋 3,482,644,480에 4,261,025바이트를 배치하고 뒤에 863바이트 0 패딩을 붙였습니다. ISO에서 다시 꺼낸 영상이 별도 검토한 후보와 정확히 같습니다.
- 독립 검증의 5,902개 보존 입력은 검사 전후 같고, 삭제한 이전 ISO 15개는 계속 없습니다. 원본과 실패 재현용 ISO015는 보존합니다. ISO015 삭제는 승인받은 이전 15개 정리 범위가 아닙니다.
- 보조 ISO9660의 원래 빈 루트/볼륨 메타데이터는 보존했습니다. 현재 파일 구조 근거는 해당 XDVDFS 및 게임 로더 경로에 한정되며 모든 ISO9660 도구나 실제 콘솔 호환성을 보장하지 않습니다.

제작 증거: work/integrated_development_image_016/FINAL_REPORT.md 및 PACKAGE_FREEZE.json.
독립 증거: work/integrated_image_independent_verify_016/FINAL_REPORT.md 및 PACKAGE_FREEZE.json.

## 확정 자막과 새 영상의 제한

사용자가 확정한 전체 MP4 버전2의 8개 대사 묶음·9개 표시 카드를 그대로 유지했습니다. 2번 제작 선언, 3번 닌자 일족, 8번 불을 켜라는 말도 바꾸지 않았습니다. 원문 전체 확정이나 다른 영상·전체 한글화 승인으로 확대하지 않습니다. 승인 원장은 workspace/text/translation/nc_intro_user_approval_001.json이며 정확한 문구·시간·줄바꿈은 work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json을 따릅니다.

선택 영상: work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv
SHA256: 68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d

640×368, 정식 Microsoft WMV8/WMV2 인코딩입니다. 원본과 같은 여섯 기능 비트를 생성했지만 slice 코드는 원본1/후보4로 다릅니다. 헤더만 원본 비트로 억지 교체하지 않았습니다. 원본 WMA 65패킷과 전체 복원 PCM·시간을 보존했습니다. 영상은 손실 재압축이므로 자막 밖 픽셀의 완전 동일성은 주장하지 않습니다.

실제 영상 패킷은 562개이고 복원 화면은 555개입니다. 원래 움직이는 546개 화면은 모두 보존됐으며, 승인 시간 격자의 693개 표시 위치는 반복 화면 유지까지 포함한 수입니다. 693개를 실제 인코딩/디코딩 프레임 수로 쓰지 않습니다. 중간의 동일한 반복 위치 131개는 이전 화면 유지에 의존합니다. 끝 7개는 뒤에 실제 예측 화면이 없는 검은 화면 건너뛰기 패킷으로, 마지막 패킷23.090초가 원음 끝 약23.07996초 뒤까지 이어집니다. 중간에 같은 패킷을 끼워 넣는 것은 네이티브 예측 반올림 상태가 불확실해 하지 않았습니다.

전체 디코딩·693개 원시 입력 재현·자막 9개 화면/전환·원음 보존 검사는 통과했습니다. 그러나 게임의 중간 화면 유지, 끝 패킷, 음성 끝까지 재생, 자연 종료, 건너뛰기·재진입은 미검증입니다. 오프라인 검사로 네이티브 화질 승인이나 깨짐 해결을 대신하지 않습니다. 근거는 work/nc_intro_microsoft_independent_verify_001/REPORT.md와 TAIL_ADDENDUM.md입니다.

## 다음 실제 게임 확인

정적 메뉴 경로는 메인 메뉴 첫 항목 **닌자 챌린지** → storydemo.fes → video/nc_intro → 캐릭터 선택입니다. 시작 타이틀 영상이 아닙니다. route 근거는 work/nc_intro_runtime_route_002/REPORT.md이며 그 경로의 비영상 파일은 ISO016에서도 동일합니다.

1. 별도 허가된 시험에서 실제 선택 ISO016의 경로·해시 및 실행 환경을 먼저 연결합니다. 첫 재생은 입력 없이 자연 종료시킵니다.
2. 약8.9초의 기존 깨짐 지점과 그 앞뒤 움직이는 배경, 3a→3b 전환을 봅니다. 이어 9개 카드 모두의 싱크·잘림·잔상을 확인합니다.
3. 검은 화면에서도 마지막 ‘불을 켜라는 말이야, 멍청아!’가 끝까지 들리고 캐릭터 선택으로 넘어가는지 확인합니다.
4. 정상 방법으로 재진입할 수 있다면 A 건너뛰기와 화면/음성 정리, 반복 재생을 확인합니다. B의 정확한 목적지·반복 조건·저장 조건은 추정하지 않습니다.
5. 인접 메뉴와 기존 한글 표시의 대표 회귀를 확인합니다. 실패하면 발생 시점과 화면을 현재 ISO에 연결하고 무작정 새 ISO를 반복 생성하지 않습니다.

상세 체크리스트: work/integrated_development_image_016/RUNTIME_CHECKLIST.json. 모든 항목은 아직 NOT_RUN입니다. 캐시 삭제나 세이브 초기화가 필요하다고 가정하지 않습니다.

## 정리 결과와 실사용 저장 보호

사용자 확인 후 이전 시험 ISO 15개, 합계52,233,449,472바이트를 영구 삭제했습니다. 관리자 권한 상승은 필요하지 않았습니다. 당시 비ISO160개 기록·자산과 원본·ISO015를 보존했고, 이후 ISO016만 새로 만들었습니다. 과거 검증 기록은 역사적 증거로 보존하되 삭제된 비교 입력은 RETIRED_NOT_RERUN으로 구분합니다. docs/build_retention_001.json 및 work/old_iso_cleanup_001/RESULT.json을 따릅니다.

이전 요청에 따라 xemu 종료 상태에서 현재 HDD의 백업과 작업 사본을 만들고, 그 사본 안의 global_en.group·loader_en.group·front_end_en.group 세 캐시만 제외했습니다. 그때 설정의 HDD 경로 한 줄만 변경했으며 이 영상 조사에서는 설정이나 HDD를 건드리지 않았습니다. 당시 DVD는 ISO015였습니다. 이후 사용자가 변경했는지는 이번 파일 조사로 다시 확인하지 않았습니다.

**현재 기록된 실사용 HDD는 아래 파일입니다. 임시 작업물이 아니며 이후 저장이 담기므로 work 정리에서도 삭제하면 안 됩니다.**
G:\\Downloads\\Korean Traslate Project\\Games\\Kung Fu Chaos\\work\\current_cache_cleanup_001\\xbox_hdd_cache_excluded.qcow2

H:\\xemu-win-release\\xbox_hdd.qcow2와 xbox_hdd_original_backup.qcow2도 보존했습니다. 원래 HDD로 되돌리면 새 사본의 이후 저장은 보이지 않습니다. 정리 직후 해시는 이후 실행에 따라 달라질 수 있으므로 실패로 오인하지 않습니다. 세 캐시 정리가 다른 level/WMV 캐시까지 입증하는 것은 아닙니다. 현재 보존 원장은 docs/current_runtime_hdd.json, 근거는 work/current_cache_cleanup_001/REPORT.md입니다.

'''
status += remaining
status += '''## 이번 작업 종료 지점

ISO016의 영상 재인코딩·기술 검사·원본 기반 빌드·별도 독립 파일 검사와 현재 기록 갱신을 완료했습니다. 다음은 허가된 실제 게임 비교입니다. 미확정 음성과 엔딩 표시 기능, 잔여 이미지·경로도 남아 있으나, 현재 핵심 장애인 첫 영상 깨짐이 해결됐다고 단정하지 않습니다. 반복 ASR나 같은 정적 검사만으로 실행 증거를 대신하지 않습니다. 전체 한글화·플레이 검수·배포는 아직 완료되지 않았습니다.
'''
readme_header = '''# Kung Fu Chaos 한국어화 프로젝트

**최신 정적 비교 시험본은 ISO016입니다. ISO015의 실제 영상 깨짐에 대응해 첫 영상을 Microsoft WMV8로 다시 인코딩했고, 제작·별도 독립 파일 검사를 통과했습니다. 실제 게임의 깨짐 해소는 아직 미검증입니다. [현재 상태](docs/STATUS.md)를 먼저 확인하세요.**

[시험본 선택 기록](docs/development_selection_016.json), [진행 기록053](docs/progress_checkpoint_053.md), [열린 영상 이슈](docs/iso015_video_corruption_002.json)를 참고하세요. 확정한 8개 대사/9개 카드와 원본 음성을 유지했고 다른399개 파일·선택 문자열1014개·폰트·HUD·이미지·실행 코드는 ISO015와 같습니다. 다음은 별도 허가된 닌자 챌린지 재생에서 기존 깨짐 지점, 마지막 음성, 자연 종료, 건너뛰기·재진입 확인입니다. 타이틀 영상은 보류하고 상자 표지는 원본 유지입니다. 전체 완료나 배포 가능 상태는 아닙니다.

**저장 보존 주의:** 기록된 실사용 HDD는 work/current_cache_cleanup_001/xbox_hdd_cache_excluded.qcow2입니다. 임시 파일이 아니므로 삭제하지 마세요. 승인된 이전 ISO15개는 삭제했으며 원본·ISO015·ISO016·기록은 보존합니다. [현재 HDD 기록](docs/current_runtime_hdd.json)

'''
new_readme = readme_header + old_readme[old_readme.index('- 한 글리프 PoC:'):]
outputs = {
 'docs/development_selection_016.json': js(selection),
 'docs/iso015_video_corruption_002.json': js(issue),
 'docs/progress_checkpoint_053.md': status.encode('utf-8'),
 'work/iso016_selection_record_001/README.before.md': read('README.md'),
 'work/iso016_selection_record_001/STATUS.before.md': read('docs/STATUS.md'),
}
for n in outputs:
    assert not (P/n).exists(), n
for n, b in outputs.items():
    create(n,b)
for n,h in expected.items():
    assert sha(read(n)) == h, n
for n,b in [('docs/STATUS.md',status.encode('utf-8')),('README.md',new_readme.encode('utf-8'))]:
    with (P/n).open('wb') as f:
        f.write(b)
    assert read(n) == b
assert read('docs/STATUS.md') == read('docs/progress_checkpoint_053.md')
for n in selection['evidence_pins']:
    assert (P/n).is_file()
for n in issue['evidence']:
    assert (P/n).is_file()
for n in ['docs/development_selection_016.json','docs/iso015_video_corruption_002.json']:
    json.loads(read(n))
report = {'created_utc':now,'status':'RECORDED_STATIC_ONLY','previous_hashes':expected,'output_hashes':{n:sha(read(n)) for n in list(outputs)+['docs/STATUS.md','README.md']},'ui_or_runtime_or_hdd_access':False,'full_iso_hash_repeated_by_record_script':False}
create('work/iso016_selection_record_001/RESULT.json',js(report))
print(json.dumps(report, ensure_ascii=False, indent=2))
