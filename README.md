# 한국 스토킹·사이버스토킹 법리·판례·정신병리 연구 (`kr-stalking-law-psychopathology`)

대한민국 **「스토킹범죄의 처벌 등에 관한 법률」(2021~2027 개정 연혁)** 의 법리적 검토, **검증된 판결문 33건**의 구조화 분석, **방송인·스트리머·연예인 vs 일반인** 피해 구조 및 **사이버스토킹 9대 수법**, 그리고 가해자·피해자의 **정신병리학적·신경행동학적 기전**을 통합 정리한 오픈소스 학술 연구 저장소입니다.

> **면책 및 이용 고지**  
> 본 저장소는 **학술·법리·임상 연구 및 공익 정보 제공** 목적이며 개별 사건에 대한 법률 자문이나 의학적 진단·치료를 대체하지 않습니다. 모든 일반인 당사자는 비실명 처리했으며, 판결문상 사건번호가 비공개된 언론 확인 사건은 임의 부여 없이 `media_verified_docket_undisclosed`로 투명하게 구분했습니다.  
> 긴급 위험 상황: 경찰 **112** · 여성긴급전화 **1366** · 범죄피해자지원 **1577-1295** · 정신건강·자살예방 상담전화 **109**

---

## 핵심 연구 요약 (2026-12-30 검증 기준)

- **총 수록 판례**: **33건** (공식 사건번호 확인 **26건 / 78.8%**, 언론보도 확인·사건번호 비공개 **7건 / 21.2%**)
  - 대법원·헌법재판소 주요 선례: **17건** (`51.5%`)
  - 방송인·스트리머·유튜버·연예인 사건: **8건** (`24.2%`, 대법원 `KR-SC-14` 포함 시 피해자 집단 기준 **9건 / 27.3%**)
  - 일반인 오프라인·사이버스토킹 형사 하급심: **5건** (`15.2%`)
  - 민사 손해배상·위자료 판결: **3건** (`9.1%`)
- **채널 분포**: 오프라인 **11건** (`33.3%`) · 사이버·비대면 **10건** (`30.3%`) · 온·오프라인 복합 **12건** (`36.4%`)
- **Mullen (1999) 가해자 유형 분포**: 거절형 **11건** (`33.3%`) · 원한·분노형 **8건** (`24.2%`) · 친밀감 추구형 **6건** (`18.2%`) · 절차·헌법 쟁점 **4건** (`12.1%`) · 무능한 구애자형 **2건** (`6.1%`) · 포식형 **2건** (`6.1%`)
- **핵심 법리 흐름**:
  - **도달 개념의 디지털 확장**: 부재중 전화·벨소리(`2022도12037`) → 2023.7.11 개정(`다목 확대·바목·사목 신설`) → SNS 멘션 `@`(`2025도986`) → 은행 계좌 1원 송금메모(`2025도12709`).
  - **위험범·객관적 평가 원칙**: 피해자의 현실적 공포 불요(`2023도6411`), 고의 반복 소음(`2023도10313`), 미인지 은밀 미행 포섭(`2025도36`).
  - **죄형법정주의 균형**: 시행 전 행위 소급 처벌 금지(`2023도3549`), 2.5개월 간격 단발성 2회 반복성 부정(`2026도2108`), 문 앞 방치 과도 '휴대' 부정(`2024도12341`), 항소심 보호관찰 추가 금지(`2025도3487`).
  - **최신 입법(2026~2027)**: `법률 제21998호`(`2026-10-02` 시행, 사법경찰관 검사 전건 송치 의무 `제7조의2`), `법률 제21556호`(`2027-04-22` 시행 예정, 피해자보호명령 `제17조의6`), 대법원 양형위원회 양형기준(`2026-07-01` 시행).
- **핵심 정신병리 발견**:
  - 한국 성인의 **68%가 라이브 스트리밍을 정기 시청**(AJPOR 2024)하는 환경에서 일방향 **준사회적 관계(PSR)** 가 취약한 자기애(`PMC13024097`)·거래적 특권 의식("별풍선"·유료 팬앱)·색정망상(`PMID:32286086`, `PMC5359441`)과 결합해 오프라인 침입으로 에스컬레이션됩니다.
  - **Suler (2004) 온라인 탈억제** 및 **변동비율 간헐적 강화**가 차단 우회(`bypass_escalation`, 33건 중 **13건** 출현)를 고착화하며, 피해자 약 **80%가 PTSD·우울·불안 진단역치**를 보이고 물리적 미행 시 PTSD 위험이 **`OR=2.869`** 까지 상승합니다(`PMC10990443`).

---

## 연구 아키텍처

```mermaid
flowchart LR
    D1["data/statute_crosswalk.json (법령·수법·양형기준)"] --> V["scripts/validate_and_analyze.py"]
    D2["data/cases.json (검증 판례 33건)"] --> V
    D3["data/psychopathology_matrix.json (유형론·기전·SAM/SRP)"] --> V
    V --> R["reports/summary_stats.md (자동 집계)"]
    V --> W["web/data-bundle.js"]
    W --> UI["web/index.html (오프라인 탐색기)"]
    D2 --> DOC["docs/01~06 심층 연구 문서"]
    D1 --> DOC
    D3 --> DOC
```

---

## 저장소 구조

| 경로 | 내용 |
|---|---|
| [`docs/01-legal-framework.md`](docs/01-legal-framework.md) | 2021~2027 입법연혁, 5대 구성요건, 죄수론, 잠정조치, 2026 양형기준, 민사 손배·위약벌 |
| [`docs/02-case-law-analysis.md`](docs/02-case-law-analysis.md) | 검증 완료 **33건** 판결문 심층 분석 (대법원·헌재 17 / 방송인·연예인 8 / 일반인 형사 5 / 민사 3) |
| [`docs/03-broadcaster-vs-citizen-victimization.md`](docs/03-broadcaster-vs-citizen-victimization.md) | 공식 범죄통계, 방송인 vs 일반인 피해 구조 비교, 사이버스토킹 9대 수법 및 입법 사각지대 |
| [`docs/04-psychopathological-mechanisms.md`](docs/04-psychopathological-mechanisms.md) | Mullen/Zona/Meloy 유형론, PSR→병리 전환, 색정망상, 탈억제, 피해자 PTSD/C-PTSD, SAM & SRP |
| [`docs/05-victim-response-and-evidence-protocol.md`](docs/05-victim-response-and-evidence-protocol.md) | 방송인·일반인별 증거보전 체크리스트, 형사·민사 대응 및 임상·디지털 안전 프로토콜 |
| [`docs/06-references.md`](docs/06-references.md) | 검증된 대한민국 법령·판례·정부통계·국내외 학술논문(`PMID`/`PMC`) 참고문헌 |
| [`data/`](data/) | `cases.json`, `statute_crosswalk.json`, `psychopathology_matrix.json` 구조화 데이터셋 |
| [`reports/summary_stats.md`](reports/summary_stats.md) | `scripts/validate_and_analyze.py`가 결정론적으로 생성하는 통계 리포트 |
| [`scripts/validate_and_analyze.py`](scripts/validate_and_analyze.py) | 무의존성 Python 3 검증기·통계생성기·웹 데이터 번들러 (`--check` 지원) |
| [`tests/test_repository.py`](tests/test_repository.py) | 스키마·참조무결성·링크·동기화·오프라인 탐색기 검증 `unittest` |
| [`web/index.html`](web/index.html) | 외부 CDN 없는 오프라인 인터랙티브 연구 탐색기 (다중 필터, 실시간 검색, 시각화) |

---

## 빠른 실행 및 검증

외부 패키지 설치 없이 Python 3.10+ 표준 라이브러리만으로 모든 검증과 리포트 재생성이 가능합니다.

```bash
# 1. 데이터셋 검증 및 summary_stats.md / web/data-bundle.js 재생성
python3 scripts/validate_and_analyze.py

# 2. 산출물 드리프트 검사 (CI 동일)
python3 scripts/validate_and_analyze.py --check

# 3. 전체 무결성 테스트 실행
python3 -m unittest discover -s tests -v

# 4. 인터랙티브 웹 탐색기 열기 (오프라인 지원)
# 브라우저에서 web/index.html 파일을 직접 열면 됩니다.
```

---

## English Executive Summary

**`kr-stalking-law-psychopathology`** is an open-source, reproducible Korean legal-clinical research repository examining stalking and cyberstalking against both **live broadcasters/streamers/celebrities** and **ordinary citizens** in South Korea (verified as of **2026-12-30**).

- **Verified Precedent Corpus (`data/cases.json`)**: **33** Korean decisions — **17** Supreme Court / Constitutional Court rulings, **8** broadcaster/streamer/celebrity lower-court cases (**1** officially docketed, **7** transparently tagged `media_verified_docket_undisclosed`), **5** ordinary-citizen criminal cyber/offline cases, and **3** civil damages awards (KRW 2M–25M+ consolation damages).
- **Statutory & Sentencing Crosswalk (`data/statute_crosswalk.json`)**: Full mapping of Act on Punishment of Crime of Stalking (`2021` enactment → `2023` online stalking & non-consent-dismissal repeal → `2026-07-01` Sentencing Guidelines → `2026-10-02` mandatory police referral to prosecution → `2027-04-22` scheduled victim protection order), **7** statutory act types, and **9** cyberstalking tactics.
- **Psychopathological Framework (`data/psychopathology_matrix.json`)**: Integrates Mullen et al. (1999) typologies, Horton & Wohl / McCutcheon parasocial escalation, de Clérambault erotomania, Suler (2004) online disinhibition, variable-ratio reinforcement, victim PTSD/C-PTSD neurobiology, and SAM/SRP structured professional judgment tools.
- **Zero-Dependency Tooling**: Stdlib Python validation/bundling pipeline, `unittest` suite, GitHub Actions CI, and an offline interactive web explorer (`web/index.html`).

---

## 라이선스 및 기여

- **코드·스크립트** (`scripts/`, `tests/`, `web/`): [MIT License](LICENSE)
- **연구 문서·구조화 데이터셋** (`docs/`, `data/`, `reports/`): **CC BY 4.0** (출처 표기 시 자유 이용·재배포 가능)
- 신규 판례·학술 문헌 기여는 [CONTRIBUTING.md](CONTRIBUTING.md)의 검증 규칙(1차 출처 확인, 비실명화, CI 통과)을 따라 주세요.
