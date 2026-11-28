"""Independent read-only checks and reviewer-authored semantic findings.

Default prints a summary; --json prints the full review. --write exclusively
creates two new review artifacts and refuses to replace existing files.
No preparation/build helper is imported. No UI, emulator, input or game writes.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DRAFT = 'workspace/text/translation/level_titles_draft_001.json'
CONTEXT = 'workspace/text/reports/level_titles_001/context.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
INVENTORY = 'work/analysis/remaining_name_context_001.json'
MANUAL = 'work/analysis/deferred_character_names_001.json'
PINNED = {
    DRAFT: '300030f79995c779fefa58ca1b268ce02e44be83439be9fb6cb6b88f9b2ad918',
    CONTEXT: '84c69230a6e350c732a6eba7f679cf5a0a299d70d73cd6d536a9fbf3bcbb0d63',
    SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    INVENTORY: '375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291',
    MANUAL: 'b1ee04202100608ba825e75db098d6a5e3f68c62a1ec29bc9b3c60997a7cfd2b',
    'extracted/jam/global_en/strings.inf': '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441',
    'extracted/jam/global_fr/strings.inf': '8ddba944500a94b2b8969a2b2af7e101a0114e5b5b0f39b1491a0b4ad14ed41d',
    'extracted/jam/global_de/strings.inf': '34f16642829790f0bd6a08294bef014116d627655788858c652227c195925033',
}
# Deliberately explicit expected population, independently of the draft IDs.
PAIRS = [
    'TITANIC_MAIN', 'TITANIC_CLOSING', 'TITANIC_DELETED',
    'DINOSAUR_MAIN', 'DINOSAUR_CLOSING', 'DINOSAUR_DELETED',
    'SCIFI_MAIN', 'SCIFI_CLOSING', 'SCIFI_DELETED',
    'ADVENTURE_MAIN', 'ADVENTURE_CLOSING', 'ADVENTURE_DELETED',
    'FOREST_MAIN', 'FOREST_CLOSING', 'FOREST_DELETED',
    'KUNGFU_MAIN', 'KUNGFU_CLOSING', 'KUNGFU_DELETED',
    'WAREHOUSE_MAIN', 'WAREHOUSE_DELETED',
    'NC_SURVIVAL_1', 'NC_SURVIVAL_2', 'NC_SURVIVAL_3',
]
MANUAL_TITLES = {
    'TITANIC_MAIN': (25, 'Cicantic Crack', '타이타닉'),
    'DINOSAUR_MAIN': (13, 'ENTER THE DINO', '공룡의 습격'),
    'ADVENTURE_MAIN': (25, 'Night of The Living Fog', '안개 짙은 밤의 결투'),
    'FOREST_MAIN': (25, 'The Good, The Bad, And The Ugly Princess', '좋은 것과 나쁜 것, 그리고 못생긴 공주'),
    'KUNGFU_MAIN': (25, 'Legend of The Drunken Bastards', '어느 주정뱅이의 전설'),
}

# Human-readable independent judgments, not automated linguistic fitness rules.
# Tuple: disposition, evidence/interpretation, options and impact, recommendation.
JUDGMENTS = {
 'TITANIC_MAIN': (
  'manual_adaptation_requires_selection',
  '매뉴얼 p.25에는 Cicantic Crack(타이타닉)이 보인다. 대상 EN은 Gigantic Crack이고 FR은 거대한 난파, DE는 큰 틈/골을 뜻한다. EN 지침은 침몰하는 대형 여객선을 명시한다. 매뉴얼 대응은 강하지만 영어 철자가 정확히 일치하지 않으며 타이타닉은 crack의 말장난을 직접 옮기지 않는다.',
  ['타이타닉: 매뉴얼과 일관되지만 원문 crack 의미는 사라진다.', '거대한 균열: 원문 표면 의미를 보존하나 매뉴얼 제목과 달라지고 영화적 효과는 약해진다.'],
  '매뉴얼 명칭 우선 방침을 사람이 선택하면 현 후보를 유지할 수 있다. 정확한 영어 일치 또는 대상 ISO의 공식 한국어 제목이라고 승인하지 않는다.'),
 'TITANIC_CLOSING': (
  'supported_candidate_requires_approval',
  'EN 지침 IDS_INSTRUCT_LEVEL_TITANIC_CS가 Avoid the mischievous seal!이라고 명시한다. FR Phoque와 DE Robbe도 동물이다. 따라서 봉인보다는 동물 해석이 강하게 뒷받침된다. 물개의 정확한 종과 추가 중의성은 확인되지 않았다.',
  ['운명의 물개: 현재 근거에 맞는 일반적인 제목 후보.', '운명의 바다표범: 더 구체적인 동물 명칭이므로 해당 외형/종 근거 없이 자동 대체하지 않는다.'],
  '운명의 물개를 후보로 유지한다. 동물이라는 판단과 정확한 종 판정은 구분한다.'),
 'TITANIC_DELETED': (
  'supported_candidate_requires_approval',
  'EN의 big/little 대비와 iceberg를 보존한다. 지침의 빙산 위에서 상대를 밀어내는 행동도 뒷받침한다. FR/DE는 별도의 희극적 표현을 쓰므로 특정 영화의 한국 개봉 제목을 강제할 근거가 아니다.',
  ['작은 빙산의 큰 소동: 크기 대비를 자연스럽게 살린다.', '작은 빙산 위의 큰 소동: on의 장소 의미를 더 명시하지만 길어진다.'],
  '현 후보를 유지할 수 있다. 한국어 어순에 따라 원문 첫 행/둘째 행 의미 배치가 달라졌으므로 줄 수 보존을 배치 승인으로 보지 않는다.'),
 'DINOSAUR_MAIN': (
  'manual_adaptation_requires_selection',
  '매뉴얼 p.13의 ENTER THE DINO(공룡의 습격)를 직접 확인했다. EN 지침의 angry Tyrannosaurus Rex는 습격의 분위기와 어울리지만 Enter 자체가 습격이라는 뜻은 아니다. FR/DE 역시 다른 방식으로 각색한다.',
  ['공룡의 습격: 매뉴얼 표기와 일치.', '공룡 등장: Enter 표면 의미는 가깝지만 제목의 극적 효과가 약해지고 매뉴얼과 달라진다.'],
  '매뉴얼 기반 후보로 유지하되, 대상 게임에서 승인된 명칭이라는 상태는 부여하지 않는다.'),
 'DINOSAUR_CLOSING': (
  'supported_candidate_requires_approval',
  'EN 지침은 거대한 climbing fish와 던지는 turtle을 명시한다. 원문의 두 동물과 방향 대비를 옮겼고 FR/DE의 축약 제목이 EN의 동작을 삭제할 이유는 아니다.',
  ['기어오르는 물고기, 떨어지는 거북이: 동작 대비 보존.', '오르는 물고기, 떨어지는 거북이: 짧지만 climb의 구체성이 약해진다.'],
  '현 후보를 유지할 수 있다. 물고기가 날거나 거북이가 죽는다는 의미를 추가하지 않는다.'),
 'DINOSAUR_DELETED': (
  'supported_candidate_requires_approval',
  'Fish와 fury를 모두 보존한다. EN 지침에는 살을 먹는 크고 작은 물고기가 나오고 FR도 물고기의 분노를 쓴다. DE의 상하이 표현은 별도 각색이며 EN에 지명을 추가할 근거가 아니다.',
  ['분노의 물고기: 원문 의미가 직접적이다.'],
  '현 후보를 유지할 수 있다. 특정 영화 패러디 및 그 한국 개봉 제목 대응은 확인된 사실로 쓰지 않는다.'),
 'SCIFI_MAIN': (
  'wordplay_decision_required',
  '복수의 날은 핵심 의미를 전하지만 Revengeance의 비일상적이고 과장된 형태를 평범하게 만든다. FR Vengeance Day와 DE 원문 유지도 한국어 각색 하나를 결정해 주지 않는다. EN의 외계인 도시 습격은 장르 근거이지 특정 영화 인용의 확증은 아니다.',
  ['복수의 날: 이해하기 쉽지만 원문의 특이한 어감이 사라진다.', '리벤전스 데이: 이름의 낯선 소리를 유지하려는 후보이나 발음/표기 근거와 한국어 가독성이 약하다.'],
  '의미 중심 현 후보와 말장난 보존 목표 사이의 선택을 사람에게 남긴다. 조어의 정확한 어원이나 실재 영화 인용을 단정하지 않는다.'),
 'SCIFI_CLOSING': (
  'supported_candidate_requires_approval',
  'EN 제목은 the Brain Snatcher 단수이며 현 후보의 자의는 그 구조를 유지한다. FR의 복수 및 DE Hirnfresser(뇌를 먹는 자)는 독립 각색이다. 해당 지침은 도망치는 외계 실험체 포획을 설명할 뿐 뇌를 먹는다고 하지 않는다.',
  ['뇌를 훔치는 자의 침공: EN의 탈취 의미와 단수 유지.', '뇌 도둑의 침공: 더 간결하지만 별명처럼 들린다.'],
  '현 후보는 의미상 지지된다. 뇌를 먹는 자로 바꾸거나 복수로 통일할 근거는 부족하다.'),
 'SCIFI_DELETED': (
  'style_and_allusion_decision_required',
  '최악의 근접 조우는 close encounter와 worst를 전달하지만 한국어로 기술적인 표현에 가깝다. FR/DE도 만남과 최악의 종류를 쓰며, 특정 영화의 확정 인용을 입증하지는 않는다. 관련 잠금 문구의 Encounters 복수와 제목의 Encounter 단수는 원문 차이로 보존한다.',
  ['최악의 근접 조우: close를 명시하지만 다소 딱딱하다.', '최악의 조우: 간결하나 close의 뉘앙스가 약해진다.', '최악의 만남: 자연스럽지만 SF 제목 같은 어감이 줄어든다.'],
  '사람의 제목 어감 선택이 필요하다. 이 비교만으로 원문의 close 의미를 지워 수정하지 않는다.'),
 'ADVENTURE_MAIN': (
  'manual_adaptation_requires_selection',
  '매뉴얼 p.25는 안개 짙은 밤의 결투를 직접 뒷받침한다. EN/FR/DE는 모두 살아 있는 안개라는 뜻이다. 현 후보는 living을 짙은으로 바꾸고 결투를 추가한다. EN 지침의 deadly fog와 haunted tomb는 공포 분위기를 지지하지만 living의 삭제를 강제하지 않는다.',
  ['안개 짙은 밤의 결투: 매뉴얼 우선 각색.', '살아 있는 안개의 밤: 원문 의인화가 살아 있지만 매뉴얼 명칭과 달라진다.'],
  '매뉴얼 일관성과 원문 의인화 중 무엇을 우선할지 사람이 선택해야 한다. 차이를 숨기지 않는다.'),
 'ADVENTURE_CLOSING': (
  'supported_candidate_requires_approval',
  '도굴꾼은 Tomb Robber의 역할을 정확하게 전한다. EN 지침의 무덤에서 황금 고리를 훔치는 행동, FR/DE의 도굴 의미와도 맞는다.',
  ['도굴꾼: 간결하고 직접적인 후보.'],
  '현 후보를 유지할 수 있다. 다른 작품의 고유명칭이나 인물명으로 바꾸지 않는다.'),
 'ADVENTURE_DELETED': (
  'heat_death_agency_decision_required',
  'EN 지침은 burning pots와 Mouths of Doom, 설명은 human sacrifice를 언급한다. 열기와 위험은 실제 원문 근거가 있으나 기름에 튀기는 행위는 명시되지 않는다. 죽도록 튀겨라는 죽도록의 관용적 과장과 타동사 명령형을 추가한다. FR의 지옥에서 1분과 DE의 지옥에서 타라/익어라는 대안 각색이며 EN의 주체·대상을 확정하지 않는다.',
  ['죽도록 튀겨라: 강렬하고 장난스럽지만 죽음의 과장, 조리 방식, 명령형 선택이 더해진다.', '화끈한 한판: 열기와 싸움을 살리지만 fry의 단어 장난을 잃는 별도 각색.', '프라이 하드: 소리를 남기는 별도 후보이나 한국어만으로 뜻이 드러나지 않는다.'],
  '현 후보를 자동 승인하지 말고 열기 중심/직역적 조리 농담/음역 중 방향을 선택받는다. 죽음을 무조건 원문과 무관하다고 판단하지도 않는다.'),
 'FOREST_MAIN': (
  'manual_adaptation_requires_selection',
  '매뉴얼 p.25의 한국어 문구와 일치한다. EN의 the good/the bad가 사람인지 추상적 성질인지 제목만으로 확정되지 않으며 FR은 인물에 가까운 표현, DE는 추상적 중성 표현을 사용한다. 따라서 좋은 것/나쁜 것은 매뉴얼 근거가 있는 선택이지 유일한 직역은 아니다.',
  ['좋은 것과 나쁜 것, 그리고 못생긴 공주: 매뉴얼 일관성.', '좋은 놈, 나쁜 놈, 그리고 못생긴 공주: 인물 해석과 거친 말투를 새로 도입하므로 승인 없이 대체하지 않는다.'],
  '매뉴얼 기반 후보로 유지한다. 특정 한국 영화 제목을 역으로 적용하거나 인물 지시를 확정하지 않는다.'),
 'FOREST_CLOSING': (
  'supported_candidate_requires_approval',
  'EN 지침은 떨어지기 직전의 공주를 catch하고 다시 던지는 행동을 실제로 포함한다. 따라서 잡아라는 구출하라보다 제목에 충실하다. FR/DE의 잡다/붙잡다도 이를 지지하지만 공주를 납치하라는 의미는 아니다.',
  ['공주를 잡아라: 동작과 제목 어감 유지.', '공주를 받아라: 날아오거나 떨어지는 공주를 받는 행동에 더 좁게 맞추지만 제목 범위를 한정한다.'],
  '현 후보를 유지할 수 있다. 다른 FOREST_MAIN의 구출 목표와 섞지 않는다.'),
 'FOREST_DELETED': (
  'supported_candidate_requires_approval',
  'EN 지침은 배우들이 서 있는 poles를 명시한다. FR mâts와 DE Stangen도 장대/기둥이며 폴란드인을 뜻하는 해석은 배제된다. 넷과 하나라는 수량을 보존했다. 공주 하나는 물건처럼 세는 장난스러운 말투이며 필수 오역은 아니다.',
  ['장대 넷과 공주 하나: 수량과 짧은 병렬 구조 유지.', '장대 넷과 공주 한 명: 사람 단위가 자연스럽지만 딱 떨어지는 병렬 농담이 약해진다.'],
  '현 후보를 유지할 수 있다. 공주 하나의 희극적 말투는 사람 검토에서 선택한다.'),
 'KUNGFU_MAIN': (
  'manual_adaptation_requires_selection',
  '매뉴얼 p.25의 어느 주정뱅이의 전설과 일치한다. EN Bastards는 복수에 모욕적 어감이 있고 FR/DE도 복수 술꾼을 가리킨다. 어느 ...의는 한 사람 쪽으로 좁히며 bastards의 모욕을 순화한다. 매뉴얼을 따른 의도적 각색 후보이지 완전한 수/어조 보존이 아니다.',
  ['어느 주정뱅이의 전설: 매뉴얼 일관성과 완곡한 단수.', '주정뱅이들의 전설: 복수를 되살리지만 모욕은 여전히 순화하고 매뉴얼과 달라진다.', '술 취한 망나니들의 전설: 복수와 거친 어감을 더 살리는 새로운 각색.'],
  '매뉴얼 우선 여부와 수/어조 손실 수용을 사람에게 명시적으로 선택받는다.'),
 'KUNGFU_CLOSING': (
  'naturalness_decision_required',
  '소수의 훌륭한 스턴트맨들은 few/good/stuntmen을 지키지만 한국어 제목으로는 번역투가 강하다. EN 지침과 설명은 스턴트맨 구조를 확인하며 구조 목표가 40/65명이라는 사실은 제목의 A Few를 규칙 숫자로 바꾸는 근거가 아니다. FR/DE는 제목을 따로 각색한다.',
  ['소수의 훌륭한 스턴트맨들: 의미 요소가 명시적이지만 다소 딱딱하다.', '몇 명의 멋진 스턴트맨: 더 자연스럽지만 good의 평가 어감이 바뀐다.'],
  '두 표현을 사람에게 비교 제시한다. 원작 인용이 확정되었다고 하거나 구조 인원 숫자에 맞춰 제목을 고치지 않는다.'),
 'KUNGFU_DELETED': (
  'supported_candidate_requires_approval',
  'Waterwhirl, FR의 수중 소용돌이, DE Wasserwirbel은 물과 회전을 결합한다. 지침은 회전하는 장대를 말하므로 제목을 반드시 자연 지형의 거대한 소용돌이로 해석할 필요는 없다.',
  ['물소용돌이: 짧은 합성어 후보.', '물의 소용돌이: 일반적인 명사구로 읽히지만 길어진다.'],
  '현 후보를 유지할 수 있다. 합성어 형태는 자동 맞춤법 오류로 판정하지 않는다.'),
 'WAREHOUSE_MAIN': (
  'supported_candidate_requires_approval',
  'EN 관용적 제목은 누구나 비평가 노릇을 한다는 냉소를 담을 수 있다. FR은 직역, DE는 영화 비평을 명시한다. EN 지침은 질투하는 동료 배우들과 싸우는 장면이므로 실제 직업이 평론가인 등장인물이 있다는 뜻은 아니다.',
  ['누구나 평론가: 간결하고 영화 문맥에 맞는다.', '다들 평론가 납셨네: 냉소가 강해지는 신규 어조 각색이므로 별도 승인 필요.'],
  '현 후보를 유지할 수 있다. WAREHOUSE를 화면 이름 창고로 바꾸거나 실제 평론가 직업을 추정하지 않는다.'),
 'WAREHOUSE_DELETED': (
  'unresolved_wordplay_requires_context_or_choice',
  'EN 지침의 The filming is over는 종결/피날레 해석을 지지한다. 하지만 Big End의 정확한 농담은 미해결이다. DE dicke Ende는 나쁜 결말 등 관용적 여지가 있으며 FR main de fer는 철권/강한 지배로 각색되어 최종 의미를 결정하지 못한다. 대단원은 결말 해석을 이미 선택하는 문구다.',
  ['샤오 팅의 대단원: 영화 제작의 마지막이라는 문맥과 맞지만 end의 다른 농담은 지운다.', '샤오 팅의 빅 엔드: 모호성을 소리로 남기지만 한국어 뜻 전달이 약하다.'],
  '추가 장면/대사/제작 자료 또는 사람이 모호성 손실을 수용하는 명시적 선택 전까지 판단을 보류한다. 샤오 팅의 죽음이나 특정 신체 부위를 뜻한다고 확정하지 않는다.'),
 'NC_SURVIVAL_1': (
  'tone_decision_required',
  'Riot, FR émeute, DE Krawall은 소란 또는 폭동에 가까운 강도를 가진다. 촬영장 대소동은 자연스러운 희극 제목이지만 폭력적 뉘앙스가 줄 수 있다. Set은 촬영장으로 옮기는 것이 영화 문맥에 맞는다.',
  ['촬영장 대소동!: 희극적이고 자연스럽다.', '촬영장 폭동!: riot의 강도를 더 살리지만 정치적 집단 행동처럼 읽힐 수 있다.'],
  '현 후보는 타당한 희극적 각색 후보이다. 강도 완화를 사람이 선택하게 한다.'),
 'NC_SURVIVAL_2': (
  'supported_candidate_requires_approval',
  '세 언어가 모두 촬영 구호에서 action 대신 attack/공격을 쓴다. 현 후보는 순서, 세 번의 느낌표, 공격이라는 반전을 지킨다.',
  ['조명! 카메라! 공격!: 의미와 구호 구조를 보존한다.'],
  '현 후보를 유지할 수 있다. 익숙한 촬영 구호라는 이유로 공격을 액션으로 자동 교정하지 않는다.'),
 'NC_SURVIVAL_3': (
  'style_decision_required',
  'Behind-The-Scenes, FR en coulisses, DE hinter den Kulissen은 촬영/공연의 막후를 뜻하고 brawl은 난투극에 맞는다. 촬영 막후의는 다소 문어적이며 구체적인 촬영 종료 시간이나 공간을 단정할 필요는 없다.',
  ['촬영 막후의 난투극: 영화 문맥이 명시되지만 문어적이다.', '막후의 난투극: 더 간결하나 제목 단독으로는 영화 문맥이 약해진다.'],
  '사람의 제목 어감 검토에 넘긴다. 촬영이 끝난 뒤라고 시간을 새로 확정하지 않는다.'),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def token_list(value):
    return re.findall(r'<0\.[789]>|\\[a-z]', value)

def plain(value):
    return re.sub(r'^<0\.[789]>', '', value).replace('\\n', ' ')

def parse_inf(data):
    assert data[:2] == b'\xff\xfe', 'Missing UTF-16LE BOM'
    offset, records = 2, {}
    for line in data[2:].decode('utf-16-le').splitlines(keepends=True):
        encoded = line.encode('utf-16-le')
        match = re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*)[ \t]*=[ \t]*"(.*)"[ \t]*\r?\n?', line)
        if match:
            key, value = match.groups()
            assert key not in records, key
            records[key] = dict(text=value, line_offset=offset,
                                line_size=len(encoded), raw_line_hex=encoded.hex(),
                                raw_line_sha256=sha(encoded))
        offset += len(encoded)
    assert offset == len(data)
    return records

def audit():
    checks = []
    def check(name, good, detail):
        checks.append(dict(check=name, passed=bool(good), detail=detail))
    before = {p: sha((ROOT / p).read_bytes()) for p in PINNED}
    for p, expected in PINNED.items():
        check('pinned_hash:' + p, before[p] == expected, before[p])
    draft, context, source, inventory, manual = map(load, [DRAFT, CONTEXT, SOURCE, INVENTORY, MANUAL])
    # Snapshot all existing translations, source JSON and previous title reports.
    guarded = sorted(set(list((ROOT / 'workspace/text/translation').glob('*.json'))
                         + list((ROOT / 'workspace/text/source').glob('*.json'))
                         + [ROOT / 'docs/level_titles_draft_001.md']))
    guards = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p.read_bytes()) for p in guarded}
    languages = {lang: parse_inf((ROOT / f'extracted/jam/global_{lang}/strings.inf').read_bytes())
                 for lang in ('en', 'fr', 'de')}
    sr = {e['id']: e for e in source['records']}
    dr = {e['id']: e for e in draft['entries']}
    cr = {e['id']: e for e in context['entries']}
    check('source_population_and_no_duplicate_ids', len(source['records']) == len(sr) == source['record_count'] == 1115, len(sr))
    check('independent_inf_population_each_language', all(len(v) == 1115 for v in languages.values()), {k: len(v) for k, v in languages.items()})
    full_errors = []
    en_bytes = (ROOT / 'extracted/jam/global_en/strings.inf').read_bytes()
    for e in source['records']:
        b = bytes.fromhex(e['raw_line_hex'])
        p = languages['en'].get(e['key'], {})
        if not (e['id'] == 'global_en:' + e['key'] and
                b == en_bytes[e['line_offset']:e['line_offset'] + e['line_size']] ==
                (e['prefix'] + e['raw_value'] + e['suffix']).encode('utf-16-le') and
                p.get('text') == e['raw_value'] and p.get('line_offset') == e['line_offset'] and
                p.get('line_size') == e['line_size'] and p.get('raw_line_hex') == e['raw_line_hex']):
            full_errors.append(e['id'])
    check('all_1115_source_records_match_actual_inf_and_redecoded_values', not full_errors and set(languages['en']) == {e['key'] for e in source['records']}, full_errors)
    expected_ids = {'global_en:' + prefix + pair + '_TITLE' for pair in PAIRS for prefix in ('IDS_', 'TIT_')}
    check('exact_23_pairs_46_draft_and_context_ids', set(dr) == set(cr) == expected_ids and len(draft['entries']) == len(context['entries']) == 46, dict(draft=len(draft['entries']), context=len(context['entries'])))
    ip = {p['id'].split(':', 1)[1]: p for p in inventory['level_title_pairs']}
    check('inventory_scope_only_four_training_pairs_excluded', set(ip) - set(PAIRS) == {'NC_TRAIN_' + str(n) for n in range(1, 5)} and len(ip) == 27, sorted(set(ip) - set(PAIRS)))
    check('draft_and_context_source_identity', draft['source_baseline'] == SOURCE and draft['source_baseline_sha256'] == before[SOURCE] and context['draft_sha256'] == before[DRAFT] and all(before.get(p) == h for p, h in context['input_sha256'].items()), 'Direct hashes compared, not only copied identities.')
    token_counts = Counter()
    entry_checks, pair_checks = [], []
    for entry_id in sorted(expected_ids):
        d, c, s = dr[entry_id], cr[entry_id], sr[entry_id]
        value = d['draft_text']
        tokens, original_tokens = token_list(value), token_list(s['raw_value'])
        token_counts.update(original_tokens)
        language_ok = all(c['languages'][lang] == languages[lang][s['key']] for lang in ('en', 'fr', 'de'))
        prefix_ok = value.startswith('<0.9>') == s['raw_value'].startswith('<0.9>')
        residual = re.sub(r'<0\.[789]>|\\[a-z]', '', value)
        safe = not any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in value) and '\\' not in residual and '<' not in residual and '>' not in residual
        ok = c['source_record'] == s and c['source_line_sha256'] == sha(bytes.fromhex(s['raw_line_hex'])) and language_ok and tokens == original_tokens == c['protected_controls'] and prefix_ok and safe
        proposed_segments = re.sub(r'^<0\.[789]>', '', value).split('\\n')
        source_segments = re.sub(r'^<0\.[789]>', '', s['raw_value']).split('\\n')
        blank_shape_ok = [not x for x in proposed_segments] == [not x for x in source_segments]
        ok = ok and c['proposed_segments'] == proposed_segments and blank_shape_ok
        entry_checks.append(dict(id=entry_id, passed=ok, source_tokens=original_tokens, draft_tokens=tokens,
                                 source_record_identical=c['source_record'] == s,
                                 en_fr_de_actual_bytes_match=language_ok,
                                 no_raw_controls_unknown_slashes_or_tags=safe,
                                 scale_at_original_leading_position=prefix_ok,
                                 source_segments=source_segments, proposed_segments=proposed_segments,
                                 empty_segment_shape_preserved=blank_shape_ok,
                                 semantic_line_placement='separate_unapproved_layout_choice'))
    check('all_46_entry_identity_byte_language_and_token_checks', all(e['passed'] for e in entry_checks), [e['id'] for e in entry_checks if not e['passed']])
    check('all_27_tokens_preserved_raw_not_lf', sum(token_counts.values()) == 27 and all(e['source_tokens'] == e['draft_tokens'] for e in entry_checks), dict(token_counts))
    for p in PAIRS:
        f, t = 'global_en:IDS_' + p + '_TITLE', 'global_en:TIT_' + p + '_TITLE'
        pair_checks.append(dict(pair=p, passed=plain(dr[f]['draft_text']) == dr[t]['draft_text'] and plain(sr[f]['raw_value']) == sr[t]['raw_value'] and ip[p]['formatted_id'] == f and ip[p]['plain_id'] == t))
    check('all_23_formatted_plain_pairs_equal_after_proposed_flattening', all(p['passed'] for p in pair_checks), [p for p in pair_checks if not p['passed']])
    check('unapproved_and_unselected_state_retained', draft['human_approval'] == 'not_received' and draft['independent_review'] == 'pending' and draft['state'] == 'in_progress_unapproved' and not any(draft[k] for k in ('selected_for_build', 'distribution_eligible', 'runtime_verified')), 'Review completion is recorded only in new artifacts; original draft remains untouched.')
    manual_evidence = []
    for pair, (page, english, korean) in MANUAL_TITLES.items():
        hit = [x for x in manual['selected_printed_terms'] if x['printed_page'] == page and x['english_printed'] == english and x['korean_printed'] == korean]
        matched = len(hit) == 1 and dr['global_en:TIT_' + pair + '_TITLE']['draft_text'] == korean
        manual_evidence.append(dict(pair=pair, printed_page=page, english_printed=english, korean_printed=korean,
                                    evidence_record_and_draft_match=matched,
                                    independently_visually_inspected=True,
                                    exact_english_spelling_match=pair != 'TITANIC_MAIN',
                                    comparison_policy='Case and display formatting ignored; Cicantic versus Gigantic remains a substantive spelling difference.'))
    manual_files = [dict(path=manual['manual']['local_pdf_path'], sha256=manual['manual']['sha256'], role='archival_pdf')]
    for img in manual['manual']['rendered_pages']:
        if img['printed_pages'] in ('12-13', '24-25'):
            manual_files.append(dict(path=img['path'], sha256=img['sha256'], role='independently_viewed_render'))
    for item in manual_files:
        item['actual_sha256'] = sha(Path(item['path']).read_bytes())
    check('five_manual_title_evidence_bindings', all(x['evidence_record_and_draft_match'] for x in manual_evidence), manual_evidence)
    check('local_manual_pdf_and_two_viewed_images_hashes_match', all(x['actual_sha256'] == x['sha256'] for x in manual_files), manual_files)
    reviews = []
    support_ids = set()
    for p in PAIRS:
        f, t = 'global_en:IDS_' + p + '_TITLE', 'global_en:TIT_' + p + '_TITLE'
        disposition, finding, options, recommendation = JUDGMENTS[p]
        support = []
        if not p.startswith('NC_'):
            area, kind = p.rsplit('_', 1)
            part = {'MAIN': 'MF', 'CLOSING': 'CS', 'DELETED': 'DS'}[kind]
            support = ['global_en:IDS_' + area + '_' + part + '_DESC',
                       'global_en:IDS_INSTRUCT_LEVEL_' + ('DINO' if area == 'DINOSAUR' else area) + '_' + part]
            support = [x for x in support if x in sr]
            support_ids.update(support)
        reviews.append(dict(pair=p, ids=[f, t], source=sr[t]['raw_value'],
                            french=cr[t]['languages']['fr']['text'],
                            german=cr[t]['languages']['de']['text'],
                            draft_formatted=dr[f]['draft_text'], draft_plain=dr[t]['draft_text'],
                            disposition=disposition, finding=finding,
                            options=options, recommendation=recommendation,
                            supporting_source_ids=support,
                            required_human_wording_approval=True,
                            explicit_layout='proposed_only_not_approved',
                            font_coverage='not_tested', runtime_verified=False,
                            consumer_state='not_exhaustively_resolved', distribution_eligible=False))
    supporting = [dict(source_record=sr[x], source_line_sha256=sha(bytes.fromhex(sr[x]['raw_line_hex']))) for x in sorted(support_ids)]
    check('all_23_pairs_received_independent_semantic_review', len(reviews) == 23 and set(JUDGMENTS) == set(PAIRS), len(reviews))
    after = {p: sha((ROOT / p).read_bytes()) for p in PINNED}
    guards_after = {p: sha((ROOT / p).read_bytes()) for p in guards}
    check('pinned_source_and_all_guarded_existing_artifacts_unchanged', before == after and guards == guards_after, dict(pinned_files=len(PINNED), guarded_existing_artifacts=len(guards)))
    return dict(schema_version=1, review_id='level-titles-review-001', date='2026-11-07',
                scope='23 non-training title pairs, 46 records; not all game text or all playable levels',
                review_kind='independent_semantic_and_mechanical_review_not_human_approval',
                reviewer_provenance='Separate reviewer context; source-language meanings and actual source bytes reconsidered independently of author rationale.',
                passed=all(c['passed'] for c in checks), checks=checks,
                summary=dict(pairs=23, records=46, source_records_checked=1115, protected_token_occurrences=sum(token_counts.values()),
                             token_counts=dict(token_counts), manually_evidenced_titles=5,
                             dispositions=dict(Counter(r['disposition'] for r in reviews))),
                input_sha256=before, after_sha256=after, guarded_existing_artifacts_sha256=guards,
                source_iso_identity=inventory['source_profile']['source'], source_iso_rehashed=False,
                source_iso_limit='ISO identity inherited from source_profile; this review directly rehashes the extracted EN/FR/DE INFs, not the ISO.',
                manual_files=manual_files, manual_title_evidence=manual_evidence,
                entry_checks=entry_checks, pair_checks=pair_checks, pair_reviews=reviews,
                supporting_original_records=supporting,
                remaining_gates=['Human wording choices and approval for all 23 pairs',
                                 'Big End ambiguity and intended wordplay remain unresolved',
                                 'Approved interpretation/adaptation policy for five manual-derived titles',
                                 'Exhaustive consumer mapping, actual font/encoding coverage, verified geometry and explicit line placement',
                                 'Exact artifact runtime verification and release input eligibility'],
                limits=['All 27 tokens remain raw U+005C U+006E newline syntax or leading scale syntax. Lexical preservation is not consumer applicability or layout approval.',
                        'Possible film-title allusions are not authenticated. Similarity is not proof of intended reference or a required Korean release-title adaptation.',
                        'FR and DE are comparison evidence, not automatic overrides of EN.',
                        'Five manual-derived Korean strings were visually rechecked; archival manual evidence is not exact target revision proof or human approval.',
                        'Training pairs, save aliases, miniseries labels, repeated prose references and other previously authored drafts are excluded from wording review.',
                        'No prose, prior report, font, game file, canonical ledger, window, process, emulator or input state is modified. Only three new review artifacts may be created.',
                        'No font coverage, line width, presentation, runtime or product-build eligibility is granted.'],
                human_approval='not_received', selected_for_build=False, distribution_eligible=False, runtime_verified=False)

def markdown(report):
    s = report['summary']
    lines = ['# 레벨 제목 독립 검토 001', '',
             '훈련 제목을 제외한 23쌍, 46개 레코드에 대한 독립 검토입니다. 초안은 수정하지 않았으며 아래 판단은 사람의 문구 승인이나 글꼴·배치·실행 승인이 아닙니다.', '',
             '## 결과', '',
             f"- 기계 검사: {'통과' if report['passed'] else '실패'}. 원본 1,115개와 실제 EN INF를 전수 대조했고 EN/FR/DE INF 및 검토 입력의 해시를 확인했습니다.",
             f"- 46개 레코드의 원본 신원과 다국어 바이트, 23개 서식/일반 제목 대응, 보호 토큰 {s['protected_token_occurrences']}개를 검사했습니다. 토큰별 수: {s['token_counts']}.",
             '- 보호된 줄바꿈은 실제 LF가 아닌 U+005C U+006E입니다. 한국어 줄 위치는 후보일 뿐이며, 토큰 수가 같다는 이유로 배치를 승인하지 않습니다.',
             '- 매뉴얼 두 페이지를 직접 확인하여 한국어 제목 5개를 대조했습니다. Cicantic Crack과 Gigantic Crack은 정확히 일치하지 않습니다.',
             '- Seal은 원본 지침의 mischievous seal로 동물 해석이 강화됩니다. Fry Hard는 열기/위험 근거가 있으나 튀기기·죽도록·명령형의 선택이 남습니다. Big End는 촬영 종료 문맥이 있어도 농담의 의미가 확정되지 않습니다.',
             '- Revengeance의 특이한 말맛, 매뉴얼 각색의 의미 변화, 스턴트맨 제목의 자연스러움도 사람 판단 대상으로 남깁니다.', '',
             '## 재현', '',
             '프로젝트 폴더에서 python workspace/scripts/review_level_titles_001.py 또는 --json을 실행하면 원본을 바꾸지 않고 다시 검사합니다. --write는 새 JSON/문서가 없을 때만 만들며 기존 파일 덮어쓰기를 거부합니다.', '',
             '검토 기준 초안 SHA-256: ' + report['input_sha256'][DRAFT],
             '검토 기준 문맥 SHA-256: ' + report['input_sha256'][CONTEXT], '',
             '## 제목별 판단', '']
    for r in report['pair_reviews']:
        lines += ['### ' + r['pair'], '', '- EN: ' + r['source'], '- FR: ' + r['french'], '- DE: ' + r['german'],
                  '- 후보: ' + r['draft_plain'], '- 서식 후보(원시 토큰 표기): ' + r['draft_formatted'],
                  '- 판단: ' + r['finding'], '- 대안과 영향:']
        lines += ['  - ' + o for o in r['options']]
        lines += ['- 권고: ' + r['recommendation'], '- 원본 추가 근거: ' + (', '.join(r['supporting_source_ids']) or '해당 EN/FR/DE 제목 레코드'), '']
    lines += ['## 남은 한계', ''] + ['- ' + x for x in report['remaining_gates']]
    lines += ['', 'ISO 전체는 이번 검토에서 다시 해시하지 않았습니다. 추출된 EN/FR/DE INF는 직접 확인했습니다. 매뉴얼 PDF/렌더 해시는 JSON에 포함되며 제3자 보관본이 대상 ISO와 같은 리비전이라는 증거는 아닙니다.',
              '', '모든 문구는 미승인입니다. 반복된 잠금 안내·세이브 별칭 등 전체 게임 용어 일관성 검토, 글꼴/폭/줄 배치, 소비 경로와 실행 검증은 별도로 남아 있습니다.', '']
    return '\n'.join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    report = audit()
    if args.write:
        targets = [ROOT / 'work/analysis/level_titles_review_001.json', ROOT / 'docs/level_titles_review_001.md']
        if any(p.exists() for p in targets):
            raise SystemExit('Refusing to overwrite an existing review artifact.')
        if not report['passed']:
            raise SystemExit(json.dumps([c for c in report['checks'] if not c['passed']], ensure_ascii=False, indent=2))
        content = [json.dumps(report, ensure_ascii=False, indent=2) + '\n', markdown(report)]
        for p, value in zip(targets, content):
            with p.open('x', encoding='utf-8', newline='\n') as f:
                f.write(value)
    print(json.dumps(report if args.json else dict(passed=report['passed'], summary=report['summary'], failed_checks=[c for c in report['checks'] if not c['passed']]), ensure_ascii=False, indent=2))
    raise SystemExit(0 if report['passed'] else 1)

if __name__ == '__main__':
    main()
