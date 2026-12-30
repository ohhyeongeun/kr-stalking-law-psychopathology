# 기여 가이드라인 (CONTRIBUTING)

본 저장소에 신규 판례·법령 개정·정신병리 학술 문헌을 추가하거나 오류를 수정하는 기여를 환영합니다. 정확성과 윤리 기준 유지를 위해 다음 원칙을 반드시 준수해 주세요.

## 1. 사실 검증 및 비실명화 원칙
1. **사건번호 창작 금지**: 대법원·국가법령정보센터·사법정보공개포털 등에서 공식 사건번호를 확인한 경우에만 `verification_level: "official_docket_verified"`를 사용합니다.
2. 언론 보도로 사실관계와 형량은 확인되나 판결문 사건번호가 비공개된 경우 `verification_level: "media_verified_docket_undisclosed"` 및 `case_number: "비공개(언론보도 확인)"`으로 기재합니다.
3. **비실명화**: 일반인 피해자·피고인의 실명, 주소, 연락처, 직장 세부정보는 절대 기재하지 않습니다.
4. **학술 근거**: 모든 정신병리 주장은 `PMID`, `PMC`, `DOI` 또는 공식 KCI/정부기관 발간물 링크를 병기합니다. 특정 정신질환을 범죄의 단일 원인으로 낙인찍는 서술을 금지합니다.

## 2. 데이터 수정 절차
1. `data/cases.json`, `data/statute_crosswalk.json`, `data/psychopathology_matrix.json`을 수정할 때는 기존 `clause_id`, `mullen_typology`, `psychopathology_tags` 통제 어휘를 재사용하거나 먼저 마스터 사전 파일에 정의합니다.
2. 판례를 추가·수정한 경우 `docs/02-case-law-analysis.md`에도 동일한 `id`와 핵심 요약을 반영합니다.
3. 수동으로 `reports/summary_stats.md`나 `web/data-bundle.js`를 수정하지 말고 반드시 아래 명령으로 재생성합니다.

```bash
python3 scripts/validate_and_analyze.py
python3 scripts/validate_and_analyze.py --check
python3 -m unittest discover -s tests -v
node --check web/data-bundle.js
```

## 3. PR 제출
- 변경 범위(추가 판례 ID, 법령 조항, 출처 URL)를 PR 본문에 요약합니다.
- GitHub Actions CI 검증이 모두 통과해야 병합됩니다.
