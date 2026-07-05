#!/usr/bin/env python3
"""Score a domain capability assessment from local JSON artifacts."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SELF_TYPES = {"self_rating", "confidence", "frequency"}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def round_score(value: float | None) -> float | None:
    if value is None:
        return None
    return round(value, 2)


def answer_is_missing(answer: Any) -> bool:
    return answer is None or answer == "" or answer == []


def normalize_scoring_key(answer: Any) -> str:
    if isinstance(answer, list):
        return "|".join(str(part) for part in sorted(answer))
    return str(answer)


def score_item(item: dict[str, Any], answer: Any) -> dict[str, Any]:
    item_type = item.get("type", "single_choice")
    max_score = float(item.get("max_score", 1) or 1)

    result = {
        "item_id": item.get("id"),
        "dimension_id": item.get("dimension_id"),
        "type": item_type,
        "weight": float(item.get("weight", 1) or 1),
        "status": "scored",
        "score": None,
        "raw_score": None,
    }

    if answer_is_missing(answer):
        result["status"] = "missing"
        return result

    if item_type in SELF_TYPES or item_type == "scale":
        raw = float(answer)
        result["raw_score"] = raw
        result["score"] = clamp01(raw / max_score)
        return result

    if item_type in {"single_choice", "multiple_choice"}:
        if "scoring" in item:
            raw = float(item["scoring"].get(normalize_scoring_key(answer), 0))
            result["raw_score"] = raw
            result["score"] = clamp01(raw / max_score if max_score != 1 else raw)
            return result
        correct = item.get("correct_answer")
        if isinstance(correct, list):
            score = 1.0 if sorted(answer) == sorted(correct) else 0.0
        else:
            score = 1.0 if answer == correct else 0.0
        result["raw_score"] = score
        result["score"] = score
        return result

    if item_type == "scenario_choice":
        scoring = item.get("scoring", {})
        raw = float(scoring.get(normalize_scoring_key(answer), 0))
        result["raw_score"] = raw
        result["score"] = clamp01(raw / max_score if max_score != 1 else raw)
        return result

    if item_type == "subjective":
        if isinstance(answer, dict):
            if "score" not in answer:
                result["status"] = "pending"
                return result
            raw = float(answer["score"])
        else:
            raw = float(answer)
        result["raw_score"] = raw
        result["score"] = clamp01(raw / max_score)
        return result

    if "scoring" in item:
        raw = float(item["scoring"].get(normalize_scoring_key(answer), 0))
        result["raw_score"] = raw
        result["score"] = clamp01(raw / max_score if max_score != 1 else raw)
        return result

    raise ValueError(f"Unsupported item type without scoring rules: {item_type}")


def weighted_average(points: list[tuple[float, float]]) -> float | None:
    total_weight = sum(weight for _, weight in points)
    if total_weight <= 0:
        return None
    return sum(score * weight for score, weight in points) / total_weight


def build_result(assessment: dict[str, Any], responses: dict[str, Any]) -> dict[str, Any]:
    answers = responses.get("answers", {})
    dimensions = {
        dimension["id"]: {
            "id": dimension["id"],
            "name": dimension.get("name", dimension["id"]),
            "weight": float(dimension.get("weight", 1) or 1),
            "points": [],
            "evidence_points": [],
        }
        for dimension in assessment.get("dimensions", [])
    }

    item_results = []
    evidence_points: list[tuple[float, float]] = []
    self_points: list[tuple[float, float]] = []
    answered_count = 0
    scored_count = 0
    pending_count = 0
    missing_count = 0

    for item in assessment.get("items", []):
        item_id = item["id"]
        answer = answers.get(item_id)
        item_result = score_item(item, answer)
        item_results.append(item_result)

        if item_result["status"] != "missing":
            answered_count += 1
        if item_result["status"] == "pending":
            pending_count += 1
            continue
        if item_result["status"] == "missing":
            missing_count += 1
            continue

        scored_count += 1
        score = float(item_result["score"])
        weight = float(item_result["weight"])
        dimension_id = item_result.get("dimension_id")
        if dimension_id in dimensions:
            dimensions[dimension_id]["points"].append((score, weight))
            if item_result["type"] not in SELF_TYPES:
                dimensions[dimension_id]["evidence_points"].append((score, weight))

        if item_result["type"] in SELF_TYPES:
            self_points.append((score, weight))
        else:
            evidence_points.append((score, weight))

    dimension_output: dict[str, Any] = {}
    for dimension_id, dimension in dimensions.items():
        score = weighted_average(dimension["points"])
        evidence_score = weighted_average(dimension["evidence_points"])
        dimension_output[dimension_id] = {
            "name": dimension["name"],
            "weight": dimension["weight"],
            "score": round_score(None if score is None else score * 100),
            "evidence_score": round_score(
                None if evidence_score is None else evidence_score * 100
            ),
            "scored_items": len(dimension["points"]),
        }

    evidence_average = weighted_average(evidence_points)
    all_average = weighted_average(
        [
            (float(item["score"]), float(item["weight"]))
            for item in item_results
            if item["status"] == "scored"
        ]
    )
    total_basis = evidence_average if evidence_average is not None else all_average
    self_average = weighted_average(self_points)

    flags = []
    if self_average is not None and evidence_average is not None:
        gap = (self_average - evidence_average) * 100
        if gap >= 15:
            flags.append(
                f"High self-rating exceeds objective evidence by {round(gap, 2)} points."
            )
        elif gap <= -15:
            flags.append(
                f"Self-rating is lower than objective evidence by {round(abs(gap), 2)} points."
            )

    ranked = sorted(
        (
            (dimension_id, data)
            for dimension_id, data in dimension_output.items()
            if data["evidence_score"] is not None
        ),
        key=lambda entry: entry[1]["evidence_score"],
        reverse=True,
    )

    return {
        "assessment_id": assessment.get("assessment_id"),
        "title": assessment.get("title"),
        "respondent_id": responses.get("respondent_id"),
        "scored_at": datetime.now(timezone.utc).isoformat(),
        "total_score": round_score(None if total_basis is None else total_basis * 100),
        "score_basis": "objective_evidence" if evidence_average is not None else "all_scored_items",
        "self_rating_score": round_score(None if self_average is None else self_average * 100),
        "dimensions": dimension_output,
        "coverage": {
            "total_items": len(assessment.get("items", [])),
            "answered_items": answered_count,
            "scored_items": scored_count,
            "pending_items": pending_count,
            "missing_items": missing_count,
        },
        "strengths": [
            {"dimension_id": dimension_id, "score": data["evidence_score"]}
            for dimension_id, data in ranked[:3]
        ],
        "weaknesses": [
            {"dimension_id": dimension_id, "score": data["evidence_score"]}
            for dimension_id, data in reversed(ranked[-3:])
        ],
        "flags": flags,
        "items": item_results,
    }


def write_markdown(result: dict[str, Any], path: Path) -> None:
    lines = [
        f"# {result.get('title') or 'Capability Assessment Report'}",
        "",
        f"- Total score: {result.get('total_score')}",
        f"- Score basis: {result.get('score_basis')}",
        f"- Answered: {result['coverage']['answered_items']}/{result['coverage']['total_items']}",
        "",
        "## Dimension Scores",
        "",
        "| Dimension | Score | Evidence Score | Scored Items |",
        "| --- | ---: | ---: | ---: |",
    ]
    for data in result["dimensions"].values():
        lines.append(
            f"| {data['name']} | {data['score']} | {data['evidence_score']} | {data['scored_items']} |"
        )

    if result["flags"]:
        lines.extend(["", "## Flags", ""])
        lines.extend(f"- {flag}" for flag in result["flags"])

    lines.extend(
        [
            "",
            "## Report Writing Notes",
            "",
            "Use these scores as evidence, then write the final narrative with rubric-level observations, source-backed role expectations, and concrete improvement actions.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assessment", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--markdown", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    assessment = load_json(args.assessment)
    responses = load_json(args.responses)
    result = build_result(assessment, responses)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        write_markdown(result, args.markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
