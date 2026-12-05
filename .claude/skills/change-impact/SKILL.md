---
name: change-impact
description: UC-04 procedure for listing the components, features and tests affected by a git change in the SUT, with facts and inferences kept apart. Uses the component map in this folder. Used by the ph01-change-impact subagent.
---

# Change impact (UC-04)

## Procedure

1. Run the analysis (read only, runs git diff in the SUT):
   `py -m scripts.impact_analysis --ticket <TICKET> --repo <SUT path> --base <base ref> --head <head ref> --component-map .claude/skills/change-impact/component-map.md --output <subagent folder>/impact-analysis.json`
2. Read the output. Facts are the changed files and their components. Those come from git and the map, not from you.
3. Add inferences only where the map gives a feature link. Label each as an inference and cite the map row.
4. Do not add tests that the map does not name unless you write them as suggestions with a reason and a source. Suggestions are not reruns.
5. Report every unmapped file. Do not guess a component for it.

## Rules

- Keep facts and inferences in separate fields. Never state an inference as a fact.
- The component map was written by the QA team and needs review. Say so when you cite it.
- Never comment on, approve, or change a merge request. This procedure is read only.
- The SUT is read only. Do not write to it.
