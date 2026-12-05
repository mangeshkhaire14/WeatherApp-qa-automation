---
name: requirement-analysis
description: UC-01 rubric for judging whether each requirement is clear, measurable, complete, consistent and testable. Used by the ph01-requirement-analyst subagent. Holds the scoring scale, the finding format and the rules for quoting and rewriting.
---

# Requirement analysis rubric (UC-01)

Scores each requirement line. The deterministic script adds vague-term counts and merges your judgments. Do not change the scale between runs, so results stay comparable.

## Scale (testability_score, integer 1-5)

| Score | Meaning |
|---|---|
| 5 | Measurable pass/fail with exact values, actors and conditions |
| 4 | Testable; one small detail (a limit or a unit) is implied |
| 3 | Testable only after an assumption the team must confirm |
| 2 | Vague qualifier (fast, easy, relevant) with no number |
| 1 | Not testable as written |

## Dimensions checked (for your reasoning, not reported separately)

1. Clarity: one meaning, one actor.
2. Measurability: a number, unit, or observable outcome.
3. Completeness: the expected result on success and on failure is stated.
4. Consistency: does not contradict another requirement in the same input.
5. Testability: a tester could write a pass/fail check today.

## Finding rules

- Every ambiguous phrase needs a `quote` copied exactly from the requirement text. A finding without an exact quote is dropped by the script.
- `open_questions` are questions for the team. Do not answer them with a guess.
- `missing_acceptance_criteria` is true when the line states behaviour with no observable check.
- `suggested_rewrite` is a proposal. Mark it as one (the script sets `rewrite_status` to `proposal`). Keep it to the same meaning; never add a number the source does not give. If you propose a number, put it in `open_questions` as "confirm X".
- Empty judgment is allowed. Do not invent findings to fill the output.

## Output

Write one JSON object keyed by requirement ID to the subagent folder. Shape:

```json
{
  "FR-1": {
    "testability_score": 2,
    "ambiguous_phrases": [{"phrase": "quickly", "quote": "load quickly"}],
    "open_questions": ["What is the load-time target in seconds?"],
    "missing_acceptance_criteria": false,
    "suggested_rewrite": "..."
  }
}
```
