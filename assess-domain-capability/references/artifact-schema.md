# Artifact Schema Reference

Load this reference when creating the assessment JSON, local web app, response storage, scoring output, or charts.

## Recommended Local Layout

Use repo-local artifacts unless the user asks for another location:

```text
data/
  assessments/<assessment-slug>/assessment.json
  responses/<assessment-slug>/<timestamp>-response.json
  reports/<assessment-slug>/<timestamp>-scores.json
  reports/<assessment-slug>/<timestamp>-report.md
```

Browser-only pages cannot reliably write arbitrary local files. For real local persistence, create a small local backend, use the existing app backend, or explicitly tell the user that a static-only page can export/download JSON instead of saving directly.

## Assessment JSON

```json
{
  "assessment_id": "ai-agent-appdev-2026-07-04",
  "title": "AI Agent Application Development Readiness",
  "scope": {
    "field": "AI Agent",
    "confirmed_scope": "AI Agent application development",
    "target_role": "AI Agent application engineer",
    "target_level": "independent practitioner"
  },
  "sources": [
    {
      "id": "src-001",
      "title": "Example source",
      "publisher": "Example publisher",
      "url": "https://example.com",
      "accessed_at": "2026-07-04"
    }
  ],
  "dimensions": [
    {
      "id": "knowledge",
      "name": "Knowledge Understanding",
      "weight": 1,
      "subcompetencies": [
        {
          "id": "agent-loop",
          "name": "Agent loop and tool calling"
        }
      ]
    }
  ],
  "items": [
    {
      "id": "K01",
      "type": "single_choice",
      "dimension_id": "knowledge",
      "subcompetency_id": "agent-loop",
      "difficulty": 2,
      "weight": 2,
      "prompt": "Which behavior best indicates a robust tool-calling loop?",
      "options": [
        {"id": "A", "text": "Option A"},
        {"id": "B", "text": "Option B"}
      ],
      "correct_answer": "B",
      "source_refs": ["src-001"]
    }
  ]
}
```

Supported item types for `scripts/score_assessment.py`:

- `self_rating`, `confidence`, `frequency`, `scale`: numeric answer from 1 to `max_score`, usually 10.
- `single_choice`: answer is one option id; use `correct_answer` or `scoring`.
- `multiple_choice`: answer is a list; use exact `correct_answer` list or a `scoring` key like `"A|C"`.
- `scenario_choice`: answer is one option id; use `scoring` from option id to 0-1 score.
- `subjective`: answer is `{ "text": "...", "score": 0-10 }`; omit `score` until rubric scoring is complete.

## Response JSON

```json
{
  "respondent_id": "local-user",
  "submitted_at": "2026-07-04T12:00:00+08:00",
  "answers": {
    "S01": 7,
    "K01": "B",
    "M01": ["A", "C"],
    "C01": "C",
    "Q01": {
      "text": "My written answer",
      "score": 7,
      "scored_by": "rubric-ai",
      "scoring_notes": "Meets the core criteria but misses risk controls."
    }
  }
}
```

## Scoring Command

```bash
python3 skills/assess-domain-capability/scripts/score_assessment.py \
  --assessment data/assessments/<slug>/assessment.json \
  --responses data/responses/<slug>/<timestamp>-response.json \
  --output data/reports/<slug>/<timestamp>-scores.json \
  --markdown data/reports/<slug>/<timestamp>-report.md
```

The output JSON is suitable for charts:

- `total_score`: objective-evidence score when objective items exist.
- `dimensions.*.score`: weighted score including all scored items.
- `dimensions.*.evidence_score`: weighted score excluding self-rating, confidence, and frequency.
- `coverage`: missing, pending, answered, and scored item counts.
- `strengths`, `weaknesses`, and `flags`: inputs for report narrative.
