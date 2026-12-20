# Chibi Fidelity Skill

[English](README.md) · [스킬 본문](SKILL.md) · [MIT 라이선스](LICENSE)

> **비율은 바뀌어도, 캐릭터는 그대로.**

일반 등신 원화를 SD(치비) 이모티콘·스티커·반복 GIF 시트·마우스 포인터로 변환할 때, 원본 캐릭터의 얼굴 인상·색온도·입체 구조가 무너지지 않도록 안내하는 에이전트 스킬입니다. 이미지 생성이 가능한 에이전트와 함께 사용하며, 투명 PNG·GIF 변환과 색상 표본 검사를 위한 오프라인 Python 도구 2종을 포함합니다.

## 스킬 적용 전후 비교: 오리지널 캐릭터 3종

언뜻 보기에는 스킬 미적용 결과도 그럴듯한 SD처럼 보이지만, 원화와 나란히 비교하면 피부 색온도 이탈·표정 평준화·각도 복붙·없는 소품 환각이 반복해서 나타납니다. 각 비교는 **같은 일반 등신 원화**, **같은 이미지 모델**, **같은 포즈 요청**으로 진행했습니다.

- **Without Skill (미적용)**: 원화를 첨부해 일반적인 짧은 SD 스티커 요청으로 생성한 결과
- **With Skill (적용)**: [SKILL.md](SKILL.md)와 [원본 인상·입체 구조 프로토콜](references/character-fidelity-protocol.md), [제작 가이드](references/style-guide.md)를 따라 생성한 결과

### 1. 베스퍼 (Vesper) *서고 기록관* — 인상·눈매·한색 피부톤 고증

| 원본 일러스트 (Reference) | 스킬 미적용 (Without Skill) | 스킬 적용 (With Skill) |
| :---: | :---: | :---: |
| <img src="examples/showcase/vesper-ref.jpg" width="256" alt="베스퍼 원본 일러스트"> | <img src="examples/showcase/vesper-without-skill.jpg" width="256" alt="베스퍼 스킬 미적용 SD"> | <img src="examples/showcase/vesper-with-skill.jpg" width="256" alt="베스퍼 스킬 적용 SD"> |

| 확인 포인트 | ❌ 미적용 (Without Skill) | ✅ 스킬 적용 (With Skill) |
| --- | --- | --- |
| **피부 색온도** | 따뜻한 복숭아빛·홍조로 이탈 (`#FBE8D9`, 이마 `B−R` Δ `-30` / 볼 Δ `-44`) | 원화의 한색 도자기 톤 유지 (`#EDE7EA`, 이마 Δ `+1` / 볼 Δ `+3`, 홍조 없음) |
| **눈매·입매** | 둥글고 반짝이는 눈 + 웃는 입매로 양산형 SD화 | 반쯤 감긴 날카로운 호박색 눈매 + 무표정한 일자 입매 유지 |
| **캐릭터 분위기** | 친근하고 어린 마스코트 인상으로 변질 | 차갑고 나른한 서고 기록관의 성인 인상 보존 |

### 2. 브라이어 (Briar) *뿔 달린 레인저* — 3/4 뿔 원근·가림·복장 고증

| 원본 일러스트 (Reference) | 스킬 미적용 (Without Skill) | 스킬 적용 (With Skill) |
| :---: | :---: | :---: |
| <img src="examples/showcase/briar-ref.jpg" width="256" alt="브라이어 원본 일러스트"> | <img src="examples/showcase/briar-without-skill.jpg" width="256" alt="브라이어 스킬 미적용 SD"> | <img src="examples/showcase/briar-with-skill.jpg" width="256" alt="브라이어 스킬 적용 SD"> |

| 확인 포인트 | ❌ 미적용 (Without Skill) | ✅ 스킬 적용 (With Skill) |
| --- | --- | --- |
| **3/4 뿔 원근** | 뒤돌아보는 망토 상체 위에 정면 기준 얼굴·뿔 각도를 그대로 붙임 | 헤어라인 안쪽 뿌리 연결 + 먼 쪽 뿔의 원근 축소·머리 뒤 가림 반영 |
| **누락된 특징** | 먼 쪽 뾰족한 귀와 대각선 가죽 흉부 스트랩·버클이 사라짐 | 양쪽 뾰족한 귀, 대각선 가죽 스트랩·버클, 망토 잎사귀 자수 모두 보존 |
| **표정·손동작** | 홍조 띤 어린 입벌림 미소 + 어색하게 꺾인 엄지 | 능글맞은 닫힌 송곳니 미소 + 자연스러운 엄지 제스처 |

### 3. 노리 (Nori) *태엽 공방 배달원* — 기계 관절·소품·환각 방지

| 원본 일러스트 (Reference) | 스킬 미적용 (Without Skill) | 스킬 적용 (With Skill) |
| :---: | :---: | :---: |
| <img src="examples/showcase/nori-ref.jpg" width="256" alt="노리 원본 일러스트"> | <img src="examples/showcase/nori-without-skill.jpg" width="256" alt="노리 스킬 미적용 SD"> | <img src="examples/showcase/nori-with-skill.jpg" width="256" alt="노리 스킬 적용 SD"> |

| 확인 포인트 | ❌ 미적용 (Without Skill) | ✅ 스킬 적용 (With Skill) |
| --- | --- | --- |
| **환각(없는 요소)** | 원화에 없는 **갈색 반장갑**이 맨 왼손에 임의 생성됨 | 원화 그대로 **맨 왼손** 유지 |
| **의수·소품 고증** | 세라믹·황동 의수 팔꿈치가 꼬이고 소형 스패너가 거대한 몽키스패너로 변형 | 어깨 장갑·기어 팔꿈치 관절과 소형 고정 스패너 형태 일치 |
| **눈매·확대경** | 별빛 아기 눈 + 과대 팽창한 고글과 들뜬 확대경 | 날카로운 청록 눈매·치아 미소 + 경첩으로 밀착된 확대경 |

9장 전체의 원화·미적용·스킬 적용 프롬프트 전문은 [examples/artwork.md](examples/artwork.md)에서 확인할 수 있습니다.

## 지원 작업 범위

| 작업 유형 | 담당 구성 | 설명 |
| --- | --- | --- |
| **정지 SD 스티커·이모티콘** | 스킬 + `asset_pipeline.py` | 인상·색온도·실루엣 고증 및 흰 테두리 포함 512px 투명 PNG 출력 |
| **다중 포즈 일관성 세트** | 스킬 (`SKILL.md`) | 첫 완성본을 기준 컷으로 삼아 포즈마다 원근과 가림을 다시 계산 |
| **2×2 반복 GIF 시트** | 스킬 + `asset_pipeline.py` | 4컷 시트 설계 가이드 및 512px·128px 반복 GIF(동작 프리셋·용량 검사) 출력 |
| **부분 수정** | 스킬 (`style-guide.md`) | 이미 잘 나온 인상·복장은 보존하고 오류 부위와 맞닿은 경계만 수정 |
| **마우스 포인터 디자인** | 스킬 (`style-guide.md`) | 클릭 지점 확보, 상태별 가독성, 소형화 지침 제공(OS 커서 패키징은 외부 도구 사용) |
| **색온도 이탈 검사** | `palette_check.py` | 원본과 후보의 동일 표면 RGB 중앙값·`delta_rgb`·`B−R` 변화 계측 |

## 설치 및 에이전트 사용법

대상 프로젝트의 스킬 디렉터리에 저장소를 클론해 `chibi-fidelity-skill/SKILL.md` 구조가 되도록 배치합니다.

```sh
# 일반 에이전트 / Codex / Antigravity / Orca
git clone https://github.com/KadenID/chibi-fidelity-skill.git .agents/skills/chibi-fidelity-skill

# Claude Code (프로젝트 스킬 폴더)
git clone https://github.com/KadenID/chibi-fidelity-skill.git .claude/skills/chibi-fidelity-skill
```

로컬 파일을 읽을 수 있는 에이전트라면 [SKILL.md](SKILL.md)를 직접 지정해 불러올 수도 있습니다.

사용 권한이 있는 레퍼런스를 첨부하거나(검색 가능한 에이전트라면 기존 캐릭터명을 지정해) 이미지 생성이 가능한 에이전트에 원하는 동작을 요청합니다.

> $chibi-fidelity-skill로 첨부한 캐릭터가 3/4 각도에서 안경을 고쳐 쓰는 2.2등신 SD 스티커를 만들어 줘. 한색 도자기 피부톤과 반쯤 감긴 눈매, 무표정한 입매, 비대칭 머리핀 위치, 반무테 안경 원근을 그대로 유지해 줘.

기존 캐릭터인데 레퍼런스가 첨부되지 않은 경우, 스킬은 텍스트 기억만으로 장식이나 복장을 추측하지 않고 **공식 이미지를 최우선으로 직접 찾아 분석**하도록 안내합니다(완성도 높은 팬아트는 공식 디자인을 덮어쓰지 않는 범위에서 각도·표정 보조 참고로만 활용).

## 저장소 구조

```text
chibi-fidelity-skill/
├── SKILL.md                                 # 핵심 작업 절차 및 검수 순서
├── references/
│   ├── character-fidelity-protocol.md       # 원본 인상 잠금, 입체 연결, 원근·가림, 수정 기준
│   └── style-guide.md                       # 프롬프트 조립, GIF 시트, 부분 수정, 마우스 포인터
├── scripts/
│   ├── asset_pipeline.py                    # 투명 PNG 및 512px·128px 반복 GIF 출력기
│   └── palette_check.py                     # 표면 RGB 및 색온도(B−R) 표본 검사기
├── examples/
│   ├── showcase/                            # 오리지널 캐릭터 3종 비교 이미지 (원화·미적용·적용)
│   ├── art/ & preview/                      # 오프라인 새싹 로봇 데모 입력 및 출력 미리보기
│   ├── demo.json & manifest.example.json    # 파이프라인 매니페스트 템플릿
│   └── artwork.md                           # 전체 예시 제작 프롬프트 기록
├── tests/test_tools.py                      # 오프라인 단위·회귀 테스트
├── LICENSE & THIRD_PARTY_NOTICES.md         # MIT 라이선스 및 참고 프로젝트 고지
└── licenses/                                # 참고 프로젝트 원본 라이선스 사본
```

## 오프라인 출력 및 색상 검사 도구

포함된 Python 도구 2종은 이미지 생성 모델이나 API 키 없이 Python 3.10+ 환경에서 바로 실행할 수 있습니다.

<p align="center">
  <img src="examples/preview/heart.png" width="136" alt="하트를 든 새싹 로봇">
  <img src="examples/art/sprout-sheet.png" width="136" alt="2×2 원화 시트">
  <img src="examples/preview/wave.gif" width="136" alt="손을 흔드는 반복 GIF">
</p>

*오프라인 파이프라인 데모(새싹 로봇): 512px 투명 PNG, 2×2 동작 시트, 128px 반복 GIF.*

```sh
python -m pip install -r requirements.txt
python scripts/asset_pipeline.py --manifest examples/demo.json --out-dir output
```

- 출력 위치: `output/static/heart.png`(흰 테두리 512px PNG), `output/gif/wave.gif`(512px 반복 GIF), `output/gif_slack_128/wave_128.gif`(128px GIF 및 용량 검사), `output/preview/`.
- 내 그림을 변환하려면 [examples/demo.json](examples/demo.json)을 `manifest.json`으로 복사해 경로를 바꾼 뒤 `python scripts/asset_pipeline.py --manifest manifest.json --out-dir output/custom --size 512`를 실행합니다. 배경 모드(`alpha`/`green`/`auto`), 테두리(`border`), 바닥 밀착(`flush_bottom`), 상반신 크롭(`bust_crop_ratio`), GIF 타이밍(`wave`/`impact`/`love`/`panic`/`reveal`) 예시는 [examples/manifest.example.json](examples/manifest.example.json)을 참고하세요.

### 색상 표본 확인

베스퍼 원본 일러스트와 SD 결과물의 이마 피부 영역을 비교해 색온도 이탈 여부를 확인할 수 있습니다(`vesper-without-skill.jpg`를 넣으면 `temp_delta_b_minus_r: -30`이, `vesper-with-skill.jpg`를 넣으면 `+1`이 출력됩니다).

#### PowerShell

Windows PowerShell에서는 JSON 안쪽 따옴표를 이스케이프합니다. Bash 등에서는 [영문 문서의 명령](README.md#check-color-drift)을 사용하세요.

```powershell
python scripts/palette_check.py --ref examples/showcase/vesper-ref.jpg --points '{\"skin\":[0.48,0.25]}' --audit examples/showcase/vesper-with-skill.jpg --ref-key skin --audit-point 0.48,0.32
```

자동 테스트 실행:

```sh
python -m unittest discover -s tests -v
```

## 라이선스와 출처

[MIT 라이선스](LICENSE) · [참고 프로젝트와 제3자 고지](THIRD_PARTY_NOTICES.md) · [예시 제작에 쓴 프롬프트](examples/artwork.md)

쇼케이스 오리지널 캐릭터 3종(베스퍼·브라이어·노리)과 새싹 로봇은 이 저장소를 위해 새로 제작한 오리지널 예시입니다. 외부 캐릭터나 원화를 예시로 공개할 때는 별도로 이용 권한을 확인하세요.
