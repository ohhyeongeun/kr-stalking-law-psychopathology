#!/usr/bin/env python3
"""Validate Korean stalking research datasets and generate summary outputs.

Uses Python standard library only.

Usage:
    python3 scripts/validate_and_analyze.py          # validate & regenerate outputs
    python3 scripts/validate_and_analyze.py --check  # validate & verify outputs match
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
WEB_DIR = ROOT / "web"

CASES_PATH = DATA_DIR / "cases.json"
STATUTES_PATH = DATA_DIR / "statute_crosswalk.json"
PSYCHO_PATH = DATA_DIR / "psychopathology_matrix.json"
SUMMARY_PATH = REPORTS_DIR / "summary_stats.md"
BUNDLE_PATH = WEB_DIR / "data-bundle.js"

DATE_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?$")

REQUIRED_CASE_FIELDS = {
    "id",
    "case_number",
    "verification_level",
    "court",
    "decision_date",
    "category",
    "victim_group",
    "channel_type",
    "statutory_clauses",
    "psychopathology_tags",
    "mullen_typology",
    "disposition",
    "facts_summary",
    "key_holding",
    "legal_significance",
    "source_urls",
}

ALLOWED_VERIFICATION = {
    "official_docket_verified",
    "media_verified_docket_undisclosed",
}
ALLOWED_CATEGORIES = {
    "supreme_constitutional",
    "broadcaster_celebrity",
    "ordinary_citizen_criminal",
    "civil_damages",
}
ALLOWED_VICTIM_GROUPS = {
    "broadcaster_celebrity",
    "ordinary_citizen",
    "general_precedent",
}
ALLOWED_CHANNELS = {
    "offline",
    "cyber",
    "hybrid",
}

CATEGORY_LABELS = {
    "supreme_constitutional": "대법원·헌법재판소 주요 판례",
    "broadcaster_celebrity": "방송인·스트리머·유튜버·연예인",
    "ordinary_citizen_criminal": "일반인 형사 하급심",
    "civil_damages": "민사 손해배상·위자료",
}
VICTIM_LABELS = {
    "broadcaster_celebrity": "방송인·연예인·크리에이터",
    "ordinary_citizen": "일반인",
    "general_precedent": "공통 법리(피해군 비특정)",
}
CHANNEL_LABELS = {
    "offline": "오프라인 물리적",
    "cyber": "사이버·비대면 디지털",
    "hybrid": "온·오프라인 복합",
}
VERIFICATION_LABELS = {
    "official_docket_verified": "공식 사건번호 확인",
    "media_verified_docket_undisclosed": "언론보도 확인(사건번호 비공개)",
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: top-level JSON value must be an object")
    return data


def validate_datasets(
    cases_doc: dict[str, Any],
    statutes_doc: dict[str, Any],
    psycho_doc: dict[str, Any],
) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []

    for label, doc in (
        ("cases.json", cases_doc),
        ("statute_crosswalk.json", statutes_doc),
        ("psychopathology_matrix.json", psycho_doc),
    ):
        if not doc.get("schema_version"):
            errors.append(f"{label}: missing schema_version")
        lv = doc.get("last_verified_date", "")
        if not isinstance(lv, str) or not DATE_RE.match(lv):
            errors.append(f"{label}: invalid last_verified_date '{lv}'")

    act_types = statutes_doc.get("act_types", [])
    adjacent = statutes_doc.get("adjacent_clauses", [])
    tactics = statutes_doc.get("cyberstalking_tactics", [])
    if not isinstance(act_types, list) or not act_types:
        errors.append("statute_crosswalk.json: act_types must be a non-empty list")
    if not isinstance(tactics, list) or not tactics:
        errors.append("statute_crosswalk.json: cyberstalking_tactics must be a non-empty list")

    valid_clauses: set[str] = set()
    act_clause_ids: set[str] = set()
    for act in act_types:
        cid = act.get("clause_id")
        if not cid:
            errors.append("statute_crosswalk.json: act_type missing clause_id")
        elif cid in act_clause_ids:
            errors.append(f"statute_crosswalk.json: duplicate act_type clause_id '{cid}'")
        else:
            act_clause_ids.add(cid)
            valid_clauses.add(cid)
        for adj in act.get("adjacent_clauses", []):
            if adj not in adjacent:
                errors.append(f"statute_crosswalk.json: act_type '{cid}' references unknown adjacent clause '{adj}'")
    valid_clauses.update(adjacent)

    mullen_list = psycho_doc.get("mullen_typologies", [])
    mullen_keys = {m.get("key") for m in mullen_list if m.get("key")}
    special_mullen = set(
        psycho_doc.get("mullen_typology_policy", {}).get("allowed_special_values", [])
    )
    valid_mullen = mullen_keys | special_mullen
    valid_tags = set(psycho_doc.get("psychopathology_tags", {}).keys())

    if len(mullen_keys) != len(mullen_list):
        errors.append("psychopathology_matrix.json: duplicate or missing mullen typology key")

    cases = cases_doc.get("cases", [])
    if not isinstance(cases, list) or not cases:
        errors.append("cases.json: cases must be a non-empty list")

    case_ids: set[str] = set()
    for idx, case in enumerate(cases):
        cid = case.get("id", f"<index {idx}>")
        missing = sorted(REQUIRED_CASE_FIELDS - set(case.keys()))
        if missing:
            errors.append(f"{cid}: missing required fields {missing}")
            continue
        if cid in case_ids:
            errors.append(f"{cid}: duplicate case id")
        case_ids.add(cid)

        vlevel = case["verification_level"]
        if vlevel not in ALLOWED_VERIFICATION:
            errors.append(f"{cid}: invalid verification_level '{vlevel}'")
        cnum = case["case_number"]
        if vlevel == "media_verified_docket_undisclosed" and cnum != "비공개(언론보도 확인)":
            errors.append(
                f"{cid}: media_verified_docket_undisclosed case must set case_number='비공개(언론보도 확인)'"
            )
        if vlevel == "official_docket_verified" and "비공개" in cnum:
            errors.append(f"{cid}: official_docket_verified case_number cannot be undisclosed")

        if not isinstance(case["decision_date"], str) or not DATE_RE.match(case["decision_date"]):
            errors.append(f"{cid}: invalid decision_date '{case['decision_date']}'")
        if case["category"] not in ALLOWED_CATEGORIES:
            errors.append(f"{cid}: invalid category '{case['category']}'")
        if case["victim_group"] not in ALLOWED_VICTIM_GROUPS:
            errors.append(f"{cid}: invalid victim_group '{case['victim_group']}'")
        if case["channel_type"] not in ALLOWED_CHANNELS:
            errors.append(f"{cid}: invalid channel_type '{case['channel_type']}'")

        clauses = case["statutory_clauses"]
        if not isinstance(clauses, list) or not clauses:
            errors.append(f"{cid}: statutory_clauses must be a non-empty list")
        else:
            for cl in clauses:
                if cl not in valid_clauses:
                    errors.append(f"{cid}: unknown statutory_clause '{cl}'")

        tags = case["psychopathology_tags"]
        if not isinstance(tags, list) or not tags:
            errors.append(f"{cid}: psychopathology_tags must be a non-empty list")
        else:
            for tg in tags:
                if tg not in valid_tags:
                    errors.append(f"{cid}: unknown psychopathology_tag '{tg}'")

        mkey = case["mullen_typology"]
        if mkey not in valid_mullen:
            errors.append(f"{cid}: unknown mullen_typology '{mkey}'")

        urls = case["source_urls"]
        if not isinstance(urls, list) or not urls:
            errors.append(f"{cid}: source_urls must be a non-empty list")
        else:
            for url in urls:
                if not isinstance(url, str) or not url.startswith(("https://", "http://")):
                    errors.append(f"{cid}: invalid source_url '{url}'")

    tactic_ids: set[str] = set()
    for tactic in tactics:
        tid = tactic.get("tactic_id", "<missing>")
        if tid in tactic_ids:
            errors.append(f"statute_crosswalk.json: duplicate tactic_id '{tid}'")
        tactic_ids.add(tid)
        for cl in tactic.get("statutory_mapping", []):
            if cl not in valid_clauses:
                errors.append(f"{tid}: unknown statutory_mapping clause '{cl}'")
        for rc in tactic.get("representative_cases", []):
            if rc not in case_ids:
                errors.append(f"{tid}: unknown representative_case '{rc}'")

    stats = compute_stats(cases_doc, statutes_doc, psycho_doc)
    return errors, stats


def compute_stats(
    cases_doc: dict[str, Any],
    statutes_doc: dict[str, Any],
    psycho_doc: dict[str, Any],
) -> dict[str, Any]:
    cases = cases_doc["cases"]
    category_counts = Counter(c["category"] for c in cases)
    victim_counts = Counter(c["victim_group"] for c in cases)
    channel_counts = Counter(c["channel_type"] for c in cases)
    verification_counts = Counter(c["verification_level"] for c in cases)
    mullen_counts = Counter(c["mullen_typology"] for c in cases)
    year_counts = Counter(c["decision_date"][:4] for c in cases)
    clause_counts = Counter(cl for c in cases for cl in c["statutory_clauses"])
    tag_counts = Counter(tg for c in cases for tg in c["psychopathology_tags"])

    mullen_labels = {m["key"]: m["name_ko"] for m in psycho_doc["mullen_typologies"]}
    mullen_labels["procedural_na"] = "절차·헌법 쟁점 (비해당)"
    tag_labels = {k: v["label_ko"] for k, v in psycho_doc["psychopathology_tags"].items()}

    return {
        "total_cases": len(cases),
        "total_act_types": len(statutes_doc["act_types"]),
        "total_tactics": len(statutes_doc["cyberstalking_tactics"]),
        "total_mullen": len(psycho_doc["mullen_typologies"]),
        "last_verified_date": cases_doc["last_verified_date"],
        "category_counts": dict(category_counts),
        "victim_counts": dict(victim_counts),
        "channel_counts": dict(channel_counts),
        "verification_counts": dict(verification_counts),
        "mullen_counts": dict(mullen_counts),
        "mullen_labels": mullen_labels,
        "year_counts": dict(sorted(year_counts.items())),
        "clause_counts": dict(clause_counts.most_common()),
        "tag_counts": dict(tag_counts.most_common()),
        "tag_labels": tag_labels,
    }


def _pct(count: int, total: int) -> str:
    return f"{(count / total * 100.0):.1f}%" if total else "0.0%"


def render_summary_markdown(stats: dict[str, Any]) -> str:
    total = stats["total_cases"]
    lines = [
        "# 자동 생성 통계 리포트 (Summary Statistics)",
        "",
        "> 본 파일은 `scripts/validate_and_analyze.py`가 `data/*.json`에서 결정론적으로 생성합니다. 수동 편집하지 마세요.",
        "",
        f"- **최종 검증일**: `{stats['last_verified_date']}`",
        f"- **총 판례 수**: **{total}건**",
        f"- **법정 스토킹 행위 유형**: **{stats['total_act_types']}개** (`제2조 제1호 가~사목`)",
        f"- **사이버스토킹 핵심 수법**: **{stats['total_tactics']}종** (`CYBER-01`~`CYBER-09`)",
        f"- **Mullen 가해자 유형론**: **{stats['total_mullen']}종**",
        "",
        "## 1. 판례 카테고리별 분포",
        "",
        "| 카테고리 | 건수 | 비율 |",
        "|---|---:|---:|",
    ]
    for key in (
        "supreme_constitutional",
        "broadcaster_celebrity",
        "ordinary_citizen_criminal",
        "civil_damages",
    ):
        cnt = stats["category_counts"].get(key, 0)
        lines.append(f"| {CATEGORY_LABELS[key]} (`{key}`) | {cnt} | {_pct(cnt, total)} |")

    lines += [
        "",
        "## 2. 검증 수준별 분포",
        "",
        "| 검증 수준 | 건수 | 비율 |",
        "|---|---:|---:|",
    ]
    for key in ("official_docket_verified", "media_verified_docket_undisclosed"):
        cnt = stats["verification_counts"].get(key, 0)
        lines.append(f"| {VERIFICATION_LABELS[key]} (`{key}`) | {cnt} | {_pct(cnt, total)} |")

    lines += [
        "",
        "## 3. 피해자 집단별 분포",
        "",
        "| 피해자 집단 | 건수 | 비율 |",
        "|---|---:|---:|",
    ]
    for key in ("broadcaster_celebrity", "ordinary_citizen", "general_precedent"):
        cnt = stats["victim_counts"].get(key, 0)
        lines.append(f"| {VICTIM_LABELS[key]} (`{key}`) | {cnt} | {_pct(cnt, total)} |")

    lines += [
        "",
        "## 4. 범행 채널별 분포",
        "",
        "| 채널 유형 | 건수 | 비율 |",
        "|---|---:|---:|",
    ]
    for key in ("offline", "cyber", "hybrid"):
        cnt = stats["channel_counts"].get(key, 0)
        lines.append(f"| {CHANNEL_LABELS[key]} (`{key}`) | {cnt} | {_pct(cnt, total)} |")

    lines += [
        "",
        "## 5. Mullen (1999) 가해자 유형별 분포",
        "",
        "| 유형 | 건수 | 비율 |",
        "|---|---:|---:|",
    ]
    for key in (
        "rejected",
        "intimacy_seeking",
        "incompetent_suitor",
        "resentful",
        "predatory",
        "procedural_na",
    ):
        cnt = stats["mullen_counts"].get(key, 0)
        lines.append(f"| {stats['mullen_labels'][key]} (`{key}`) | {cnt} | {_pct(cnt, total)} |")

    lines += [
        "",
        "## 6. 선고 연도별 분포",
        "",
        "| 연도 | 건수 |",
        "|---|---:|",
    ]
    for year, cnt in stats["year_counts"].items():
        lines.append(f"| {year} | {cnt} |")

    lines += [
        "",
        "## 7. 적용·쟁점 조항 빈도 (상위 15개)",
        "",
        "| 조항 | 인용 건수 |",
        "|---|---:|",
    ]
    for clause, cnt in list(stats["clause_counts"].items())[:15]:
        lines.append(f"| `{clause}` | {cnt} |")

    lines += [
        "",
        "## 8. 정신병리·피해 태그 빈도 (상위 12개)",
        "",
        "| 태그 | 설명 | 인용 건수 |",
        "|---|---|---:|",
    ]
    for tag, cnt in list(stats["tag_counts"].items())[:12]:
        lines.append(f"| `{tag}` | {stats['tag_labels'][tag]} | {cnt} |")

    lines.append("")
    return "\n".join(lines)


def render_web_bundle(
    cases_doc: dict[str, Any],
    statutes_doc: dict[str, Any],
    psycho_doc: dict[str, Any],
    stats: dict[str, Any],
) -> str:
    payload = {
        "generated_by": "scripts/validate_and_analyze.py",
        "stats": stats,
        "cases": cases_doc,
        "statutes": statutes_doc,
        "psychopathology": psycho_doc,
    }
    serialized = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=False)
    return (
        "// Auto-generated by scripts/validate_and_analyze.py. Do not edit manually.\n"
        f"window.STALKING_RESEARCH_DATA = {serialized};\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate research datasets and build outputs.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that generated outputs are up to date without overwriting files.",
    )
    args = parser.parse_args(argv)

    cases_doc = load_json(CASES_PATH)
    statutes_doc = load_json(STATUTES_PATH)
    psycho_doc = load_json(PSYCHO_PATH)

    errors, stats = validate_datasets(cases_doc, statutes_doc, psycho_doc)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    summary_md = render_summary_markdown(stats)
    bundle_js = render_web_bundle(cases_doc, statutes_doc, psycho_doc, stats)

    if args.check:
        mismatches: list[str] = []
        if not SUMMARY_PATH.exists() or SUMMARY_PATH.read_text(encoding="utf-8") != summary_md:
            mismatches.append(str(SUMMARY_PATH.relative_to(ROOT)))
        if not BUNDLE_PATH.exists() or BUNDLE_PATH.read_text(encoding="utf-8") != bundle_js:
            mismatches.append(str(BUNDLE_PATH.relative_to(ROOT)))
        if mismatches:
            print(
                f"OUT OF DATE: {', '.join(mismatches)}. Run python3 scripts/validate_and_analyze.py",
                file=sys.stderr,
            )
            return 1
        print(
            f"Validated {stats['total_cases']} cases, {stats['total_act_types']} statutory act types, "
            f"{stats['total_tactics']} cyberstalking tactics, {stats['total_mullen']} Mullen typologies; "
            "reports/summary_stats.md and web/data-bundle.js are up to date."
        )
        return 0

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(summary_md, encoding="utf-8")
    BUNDLE_PATH.write_text(bundle_js, encoding="utf-8")
    print(
        f"Validated {stats['total_cases']} cases, {stats['total_act_types']} statutory act types, "
        f"{stats['total_tactics']} cyberstalking tactics, {stats['total_mullen']} Mullen typologies; "
        "generated reports/summary_stats.md and web/data-bundle.js."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
