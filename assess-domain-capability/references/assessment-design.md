# Assessment Design Reference

Load this reference when designing the research plan, competency model, questionnaire, scoring rubric, or final job-readiness report.

## Research Sources

Use current, citable sources. Prefer primary and role-relevant material:

- Official standards, competency frameworks, certification blueprints, API/product docs, and vendor training paths.
- Job descriptions from reputable companies for the target role and seniority.
- Industry reports, benchmark reports, academic papers, and established course syllabi.
- Community material only as supporting evidence, never as the only source for a competency.

Record source title, publisher, URL, access date, and which competency or item it supports. If live research is unavailable, say so and ask for user-provided sources instead of inventing context.

## Scope Gate

If the user's field is broad, propose two or three narrower scopes and stop for confirmation. Example: "AI Agent" can become "AI Agent application development", "Agent evaluation and observability", or "Agent platform architecture".

Confirm:

- Assessment purpose: personal self-test and learning diagnosis.
- Report angle: job readiness.
- Target role, level, region/industry, language, and expected completion time.
- Whether the user wants a lightweight self-check or a stricter role-readiness diagnostic.

## Competency Model

Use 4-8 dimensions. A strong default structure is:

- Knowledge understanding: terms, concepts, standards, constraints.
- Practical application: using tools, workflows, APIs, and domain methods in real tasks.
- Problem diagnosis: debugging, evaluating tradeoffs, interpreting symptoms, choosing next checks.
- System design and decision quality: architecture, risk management, prioritization, and communication.

For each dimension, define 3-6 subcompetencies and behavior anchors for levels:

- Entry: recognizes terms, needs guidance.
- Basic: completes common tasks with examples.
- Independent: handles routine work end to end.
- Advanced: handles ambiguous, cross-functional, or production-grade problems.
- Expert candidate: creates standards, reviews others, and handles novel constraints.

## Question Design

For MVP, generate 35-45 items. Use mixed evidence:

- Self-rating, confidence, or frequency: at most 25 percent of scoring weight. Use 1-10 only here.
- Scenario judgment: about 30 percent. Ask what the respondent would do next, choose, or prioritize.
- Knowledge choice questions: about 25 percent. Test concepts and constraints, not trivia.
- Subjective case questions: about 20 percent. Score with a rubric and confidence note.

Every item must include:

- `id`, `type`, `dimension_id`, `subcompetency_id`, `difficulty`, `weight`.
- Prompt and answer options, if applicable.
- Correct answer or scoring map for objective questions.
- Rubric for subjective questions.
- `source_refs` pointing to the research notes that justify the item.

Avoid leading questions, double-barreled items, and questions whose answer is obvious from social desirability. Use scenario wording for real work choices.

## Scoring Principles

Separate perceived ability from demonstrated evidence:

- Self-ratings explain confidence and calibration; they should not dominate the total score.
- Objective and scenario items carry the main job-readiness score.
- Subjective answers can be AI-scored only with an explicit rubric. If a subjective answer is not scored yet, mark it pending.
- Report confidence should decrease when many items are missing, sources are weak, or subjective scoring is pending.

Use conservative labels:

- 0-39: Entry
- 40-59: Basic
- 60-74: Independent practice
- 75-89: Complex-scenario ready
- 90-100: Expert candidate

Do not present the label as a final judgment on the person. Phrase it as evidence from this assessment.

## Report Requirements

The final report must include:

- Executive summary with total score, label, confidence, and scope.
- Strengths, grounded in item evidence and competency dimensions.
- Weaknesses, ordered by role-readiness impact.
- Calibration notes comparing self-rating and objective evidence.
- Concrete improvement plan: 2-week, 1-month, and 3-month actions.
- Suggested practice tasks, projects, reading, and evaluation checkpoints.
- Source appendix with the research inputs used to build the assessment.
