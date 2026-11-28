from pathlib import Path
import hashlib, json, sys
from datetime import datetime, timezone

P = Path(__file__).resolve().parents[2]
W = Path(__file__).parent

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def fresh(p, data):
    with p.open('xb') as f:
        f.write(data)

def js(v):
    return (json.dumps(v, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

if len(sys.argv) != 3:
    raise SystemExit('Supply independently reviewed FINAL_REPORT SHA and PACKAGE_FREEZE SHA.')

old = {
    'docs/STATUS.md': '4d903611ab2986a04eef0d234304c6d959b3ea5b05dff9fd60a6b64f45aa3530',
    'README.md': '30172b3a3231a998e6564eb7f7538d881bba977a8e9c866be3e477aa3d4c318f',
}
pins = {
    'workspace/text/translation/nc_intro_user_approval_001.json': '38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0',
    'work/integrated_development_image_015/PACKAGE_FREEZE.json': '3e21fd6ee10be5d2e77edb0594b90a1b4fbf80f859a4dbebee4114f7270f0ea2',
    'work/integrated_image_independent_verify_015/FINAL_REPORT.md': sys.argv[1],
    'work/integrated_image_independent_verify_015/PACKAGE_FREEZE.json': sys.argv[2],
    'work/nc_intro_runtime_route_002/REPORT.md': 'c4ef14a64db30a3f9ad7996c8c4ca14a2dfbd537e1d4a82a38499923160e0422',
    'work/attract_audio_classification_001/REPORT.md': '4d1152a92cf8c1bfa035cc76435873d1fa8b6755399df4f67e97b75a91e3f701',
    'work/attract_audio_classification_001/artifact_hashes.json': 'a9e4b7cbfe5183160e6b6e14193d131c13fed50ab9e657ed368551df24cb1bf9',
}
for rel, expected in {**old, **pins}.items():
    assert sha(P / rel) == expected, rel

iso = 'build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso'
iso_sha = 'bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c'
assert (P / iso).stat().st_size == 3494893568
assert sha(P / iso) == iso_sha
for rel in ['work/remaining_subtitle_scope_002/REPORT.md', 'work/remaining_subtitle_scope_002/matrix.json']:
    pins[rel] = sha(P / rel)

status = '''# 쿵푸 카오스 진행 기록 048

2026-11-08 UTC. 최신 정적 개발 기준은 **ISO015**입니다. 사용자가 확정한 첫 비타이틀 인트로의 한국어 자막을 새 격리 ISO에 넣었고 제작 검사와 별도 독립 정적 검사를 통과했습니다. 실제 게임 실행 관찰 기준은 **ISO008**이며 ISO009~015는 실행하지 않았습니다. 화면·포커스·입력·xemu·HDD·EEPROM·사용자 저장을 조작하지 않았습니다.

## 확정한 첫 영상 자막

사용자 ‘이걸로 확정할께’ (Sentinel_798d7d0bfb6c8191a38a1c364b12e83f)를 정확한 전체 MP4 버전2에 연결했습니다. 승인 원장은 workspace/text/translation/nc_intro_user_approval_001.json입니다. 8개 대사 묶음과 9개 표시 카드의 한국어 문구·검토 시간·해당 표시를 승인한 것이며, 다른 영상의 글자 크기 선호나 영어 원문 전체의 독립 검증, 전체 한글화 승인으로 확대하지 않습니다.

2번은 ‘오늘은 쿵푸 카오스를 찍을 거다!’, 3번은 ‘닌자 일족’, 8번은 ‘불을 켜라는 말이야, 멍청아!’를 유지했습니다. 긴 3번만 두 카드로 나누며 나머지 일곱 카드의 문구·줄바꿈·시간은 그대로입니다. 새 Action! 대사는 추가하지 않았습니다. 전체 문구와 정확한 카드 시각은 승인 원장 및 work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json을 따릅니다.

- 승인 MP4: work/nc_intro_complete_preview_003/nc_intro_complete_review.mp4. SHA256 f9b1c2d449a497ed36b0ac4b52ef7ab91501ab246465297c98f495e13d4504bd.
- 선택 WMV: work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv. 12,248,429바이트, SHA256 0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39.
- WMV는 640×368이며 MP4 검토 표지는 없습니다. 원본 WMA 65패킷과 시간·복원 PCM을 보존했습니다. 영상은 손실 재압축이며 자막 바깥 픽셀의 완전 동일성을 주장하지 않습니다.
- 원래 546개 화면 순서와 147개 검은 화면 유지 프레임을 합친 693프레임입니다. 검은 화면 구간에도 마지막 대사가 이어집니다. 전체 디코딩·9개 자막·파일 수준 음성/시각 검증은 통과했습니다.
- MP4 승인과 별개로 네이티브 WMV의 Xbox 화질·디코더·버퍼·음성 끝 처리·전환·건너뛰기는 미검증입니다. 컨테이너 변경과 인코더/원본 공통 경고는 기존 WMV 보고서에 남아 있습니다.

## ISO015와 검증 범위

build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso

SHA256: bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c

크기: 3,494,893,568바이트. docs/development_selection_015.json이 현재 선택 기록입니다. 이전 선택 기록과 고정 보고서는 역사적 증거로 보존합니다.

커진 영상은 제자리 덮어쓰지 않았습니다. 원본 영상의 전체 5,449,728바이트 할당을 그대로 두고, 오프셋 3,482,644,480 / 섹터 1,700,510에 새 영상을 붙였습니다. 파일표의 섹터·길이 8바이트만 새 영상에 맞췄고 끝의 659바이트는 0 패딩입니다. 이전 ISO014에 비해 video/nc_intro_en.wmv 한 파일만 논리적으로 다릅니다. 다른 399개 파일, 다른 언어 영상, 실행 코드·폰트·기존 한글화 자산을 유지했습니다.

원본부터 누적 변경을 다시 구성해 전체 차이/보호 구간·역복원·새 영역·전체 파일시스템/파일 해시를 검사했습니다. 별도 검증자는 제작 코드를 실행하지 않고 독립 파서와 비교를 사용했습니다. 전체 400파일/23디렉터리에서 원본 대비 변경 9파일·동일 391파일입니다. 이전 1014개 선택 문자열은 그대로이며 영상 8개 대사를 이 숫자에 더하지 않습니다. 승인 WMV와 ISO에서 다시 꺼낸 영상이 정확히 같습니다.

검증 보고서:
- work/integrated_development_image_015/FINAL_REPORT.md 및 PACKAGE_FREEZE.json.
- work/integrated_image_independent_verify_015/FINAL_REPORT.md 및 PACKAGE_FREEZE.json.
- work/nc_intro_complete_independent_verify_001/media_independent_audit.json.

원래 보조 ISO9660의 빈 루트/볼륨 정보는 그대로 보존했습니다. 현재 근거는 XDVDFS와 파일명·동적 길이를 이용하는 해당 게임 로더 경로에 한정되며 모든 ISO9660 도구나 실제 콘솔 호환성을 보장하지 않습니다. 정적 통과는 실제 게임 재생 성공과 다릅니다.

## 다음 실제 게임 확인

원본 메뉴 경로와 최종 문자열: 메인 메뉴 첫 항목 **닌자 챌린지** (IDS_MAIN_MENU_BUTTON_STORY / Ninja Challenge) → storydemo.fes → video/nc_intro → 캐릭터 선택. 시작 타이틀 영상이 아닙니다. 정적 경로 근거는 work/nc_intro_runtime_route_002/REPORT.md이며 최종 ISO015와의 결합은 독립 검사에 기록했습니다.

별도 화면 사용 허가를 받은 뒤 다음을 확인합니다.
1. 정확한 ISO015와 격리 환경에서 닌자 챌린지에 보통 방법으로 들어갑니다. 첫 실행은 입력 없이 자연 종료시킵니다.
2. 9개 카드의 가독성·잘림·음성 싱크를 보고 특히 3a→3b와 검은 화면에서 이어지는 마지막 대사를 확인합니다.
3. 마지막 음성이 잘리지 않고 캐릭터 선택으로 넘어가는지 확인합니다.
4. 보통 Back/재진입이 가능한 경우 다시 들어가 A 건너뛰기와 음성/화면 정리를 확인합니다. 정확한 B 목적지·재생 반복·세이브 조건은 아직 단정하지 않습니다.
5. 이웃한 게임 옵션 메뉴와 기존 한글 표시의 회귀를 확인합니다.

자세한 체크리스트는 work/integrated_development_image_015/RUNTIME_CHECKLIST.md와 독립 보고서에 있습니다. 현재는 실행하지 않았습니다. 기존 캐시 검사는 여섯 group/level 파일만 대상으로 했으며 이 WMV의 선택 경로·캐시 유무를 입증하지 않습니다. 새 저장 생성, 플래그 조작이나 캐시 삭제가 필요하다고 가정하지 않습니다. 원본·실사용 HDD/EEPROM은 건드리지 않습니다.

## 남은 영상·엔딩·이미지

work/remaining_subtitle_scope_002에서 물리 WMV 15개를 대조했습니다. 타이틀 3개는 계속 보류하며 나머지는 12개입니다. 별도의 엔딩 WMV는 목록에 없습니다. attract_en의 실제 복원 음성은 131.007초이며 대표 화면은 액션 몽타주입니다. 원본 수록곡 대조에서 0~128초의 4초 표본 32개가 Kung Fu Fighting과 일치하는 위치를 보였습니다. 마지막 구간과 모든 소리의 의미를 검사한 것은 아닙니다. 첫 로컬 전사 12구간은 반복 토큰/가사 추정이 섞여 신뢰할 대사로 채택하지 않았습니다. 약60초·66~70초의 짧은 말소리 후보는 노래/효과음과 구분되지 않았고 직접 청취하지 않았습니다. 65.5~70.5초의 원본 복원 음성 표본을 로컬에 준비했으며 재생·전송하지 않았습니다. 근거는 work/attract_audio_classification_001/REPORT.md입니다.

미확정 음성을 ‘대사 없음’으로 처리하지 않습니다. intro_en도 곡과 일치하는 몽타주이나 별도 말소리 중첩 여부가 남아 있고, 시작 배너의 음성 내용과 warning의 일본어/활성 경로도 미해결입니다. 다른 언어의 내용을 영어와 같다고 가정하지 않습니다.

공통 3/4/5성 결과 대사 35종(15/15/5)과 모험 장면별 5종은 기계 전사 가설이 있습니다. 교대 재생 대안이며 연속 40문장이나 전체 엔딩 분모가 아닙니다. 이미 끝낸 전사를 반복하지 않습니다. 모험 장면의 두 intro 멤버는 현재 문맥·소비 경로와 원음 전사를 조사 중이며 완료를 주장하지 않습니다. 새 결과는 work/adventure_intro_speech_review_001에 별도로 기록합니다. 별도 낮은 등급/목숨 소진 등의 더 넓은 대사 분모와 실제 선택 경로는 남아 있습니다. 엔딩의 게임 장면·별도 음성에 연결할 자막 표시 기능은 아직 구현하지 않았습니다.

조건부 번역 초안과 미확정 절은 그대로 보존합니다. 공통 3성 대규모 초안은 원문 조사만 했고, 공통 4성 조건부 원고는 대표 표본의 사람 평가와 작성 범위 확인 전까지 채택 보류입니다. 첫 영상 승인을 이 범위 전체의 승인으로 확대하지 않습니다.

타이틀 영상은 보류, 상자 din_crate의 FRAGILE/HANDLE WITH CARE는 사용자 결정에 따라 원본 유지입니다. 선크림 후보는 작은 mip의 품질·잔존 원문이 미해결이고, 영화 포스터는 원문과 인물/문양의 겹침 경계가 미해결이라 모두 미적용입니다. 손글씨 사인 9개는 원문이며 FILM 이름 9개와 별개입니다. E3 잠김 2개, isl_theend 활성화, load_error 소비, KO, 잔여 문자열 18경로와 타 게임 데모 범위도 미확정입니다.

현재 문자열 분모는 원문 1115개 중 선택 1014개/보류 101개이며 영상·이미지 전체 번역률이 아닙니다. TXD mip0 1737개 중 1599개 직접 확인/138개 픽셀 동등성 연결은 전체 mip·작은 글자·소비 경로 완료가 아닙니다. 기존 세부 범위는 진행 기록047과 해당 원장에 남아 있습니다.

사용자가 확인한 로딩·메뉴·캐릭터 선택·장면/시작 설명·라이트/카메라/액션은 ISO008의 관찰입니다. 자동 저장·시작 시 자동 불러오기이며 별도 불러오기 메뉴는 없습니다. 캐릭터 치트 관찰은 전체 해금이나 현재 저장 상태의 증거가 아닙니다. 128MiB xemu 관찰은 64MiB 실제 콘솔 지원 증거가 아닙니다. 원본·이전 빌드·저장 보호, 게임/펌웨어 클라우드 미전송을 유지합니다. 전체 한글화·전체 플레이·최종 사람 검수·배포 준비는 아직 끝나지 않았습니다.
'''

selection = {
    'schema_version': 1,
    'created_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'CURRENT_STATIC_DEVELOPMENT_BASELINE',
    'artifact': iso, 'sha256': iso_sha, 'bytes': 3494893568,
    'previous_baseline': 'docs/development_selection_014.json',
    'evidence_pins': pins,
    'delta_from_014': {
        'differing_files': ['video/nc_intro_en.wmv'], 'all_other_files_identical': 399,
        'new_video_offset': 3482644480, 'new_video_sector': 1700510,
        'new_video_size': 12248429, 'zero_pad_bytes': 659,
        'additional_directory_field_offset': 3292424588, 'additional_directory_field_size': 8,
        'old_video_allocation_preserved_bytes': 5449728,
        'complete_inverse_014_pass': True,
        'code_fonts_text_and_other_graphics_unchanged': True,
    },
    'source_comparison': {'files': 400, 'directories': 23, 'changed_files': 9, 'unchanged_files': 391},
    'population': {'source_strings': 1115, 'selected_strings': 1014, 'held_source_strings': 101,
                   'video_groups': 8, 'video_display_cards': 9, 'not_combined_with_string_denominator': True},
    'approval_scope': 'Exact MP4 version2 Korean wording, reviewed timing and presentation only; native target playback and quality remain unverified.',
    'runtime': 'NOT_RUN', 'last_runtime_baseline': 'ISO008 only; ISO009 through ISO015 not run',
    'runtime_menu_label': '닌자 챌린지',
    'runtime_checklist': 'work/integrated_development_image_015/RUNTIME_CHECKLIST.md',
    'cache_limit': 'Prior six-name group/level cache reports do not cover the WMV.',
    'pending': [
        'Native first-intro playback, audio drain, natural completion, skip, reentry and regressions',
        'Title movie remains paused; crate labels retain original by user decision',
        'Remaining non-title movie audio/content classification and subtitles',
        'In-engine ending caption renderer and verified ending transcript/translation population',
        'Nine autograph graphics, sunscreen mip quality and poster cleanup boundary',
        'E3, island ending image, load_error, KO, remaining routes and broader unresolved population',
        'Whole-playthrough verification, full human review and distribution gates',
    ],
    'human_first_intro_review_approved': True, 'whole_game_human_final_approval': False,
    'native_wmv_quality_approved': False, 'release_eligible': False, 'whole_playthrough_complete': False,
    'restrictions': ['No UI, focus, input or xemu without new permission', 'No original/live HDD, EEPROM or user-save access',
                     'No game/firmware cloud transfer', 'No title-movie work', 'Preserve originals and prior frozen artifacts'],
}

readme = (P / 'README.md').read_text(encoding='utf-8')
split = readme.index('- 한 글리프 PoC:')
prefix = '''# Kung Fu Chaos 한국어화 프로젝트

**최신 정적 개발 기준은 ISO015입니다. 확정한 첫 영상 자막 8개 대사/9개 카드를 원본 보존한 새 ISO에 넣고 제작·독립 정적 검사를 통과했습니다. 실제 실행 기준은 ISO008이며 ISO009~015는 실행하지 않았습니다. [현재 상태](docs/STATUS.md)를 먼저 확인하세요.**

[시험본 선택 기록](docs/development_selection_015.json), [진행 기록048](docs/progress_checkpoint_048.md)을 참고하세요. 기존 선택 문자열1014개·폰트·HUD·이미지·실행 코드는 그대로이며 첫 비타이틀 인트로 영상만 새 영역에 재배치했습니다. 다음 핵심 확인은 별도 허가된 격리 실행에서 닌자 챌린지의 9개 자막·마지막 음성·자연 종료·건너뛰기입니다. 다른 영상/엔딩 자막, 손글씨 사인과 잔여 이미지·미확정 경로는 남아 있습니다. 타이틀 영상은 보류하고 상자 표지는 원본을 유지합니다. 원본·사용자 저장을 보존하며 전체 완료나 배포 가능 상태는 아닙니다.

'''
new_readme = (prefix + readme[split:]).encode('utf-8')

for rel in ['docs/development_selection_015.json', 'docs/progress_checkpoint_048.md', 'docs/STATUS_before_048.md', 'docs/README_before_048.md', 'docs/progress_checkpoint_048_pins.json']:
    assert not (P / rel).exists(), rel
fresh(P/'docs/STATUS_before_048.md', (P/'docs/STATUS.md').read_bytes())
fresh(P/'docs/README_before_048.md', (P/'README.md').read_bytes())
fresh(P/'docs/development_selection_015.json', js(selection))
fresh(P/'docs/progress_checkpoint_048.md', status.encode('utf-8'))
# Only two explicitly mutable entry points are replaced, after exact preimage guards and backups.
assert all(sha(P/r) == h for r,h in old.items())
(P/'docs/STATUS.md').write_bytes(status.encode('utf-8'))
(P/'README.md').write_bytes(new_readme)
assert (P/'docs/STATUS.md').read_bytes() == (P/'docs/progress_checkpoint_048.md').read_bytes()
assert all(sha(P/r) == h for r,h in pins.items())
result = {
    'created_utc': datetime.now(timezone.utc).isoformat(), 'prior_mutable_hashes': old,
    'preserved_evidence_hashes': pins,
    'output_hashes': {r:sha(P/r) for r in ['docs/STATUS.md','README.md','docs/development_selection_015.json','docs/progress_checkpoint_048.md','docs/STATUS_before_048.md','docs/README_before_048.md']},
    'runtime': 'NOT_RUN', 'release_eligible': False,
}
fresh(P/'docs/progress_checkpoint_048_pins.json', js(result))
print(json.dumps(result['output_hashes'], ensure_ascii=False, indent=2))
