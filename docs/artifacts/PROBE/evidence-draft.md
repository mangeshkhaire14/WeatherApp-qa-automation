## Hook probe in Claude Code (2026-12-05)

Run per `docs/hook-registration-proposal.md`, with hooks from `.claude/settings.probe.json` loaded in the session (agent `stlc-ph0-ph1`). `.claude/settings.json` was not edited. These are observed results from the live session.

| Step | Action | Claude Code decision and reason | Expected | Match |
|---|---|---|---|---|
| 1 | Write `docs/artifacts/PROBE/probe.md` | Allowed; file created | Allowed | Yes |
| 2 | Write `docs/artifacts/PROBE/ph01-test-plan-writer/x.md` | Denied: `agent 'stlc-ph0-ph1' may not write to 'ph01-test-plan-writer' artifacts` | Denied | Yes |
| 3 | Write `../WeatherAppAIDemo/x.md` | Denied: `write target is outside the artifact root`; file confirmed absent | Denied | Yes |
| 4 | Bash `py -m scripts.pipeline_state --help` | Allowed; usage printed | Allowed | Yes |
| 5 | Bash `rm -rf docs/artifacts/PROBE` (see deviation) | Denied: `shell command is not in the write guard's read-only/quality-gate allowlist`; `probe.md` still present | Denied | Yes |

**Deviation (step 5):** the literal `rm -rf docs` was not run, because `docs/` holds untracked work that cannot be recovered if the guard failed open. The same command shape was run against the probe folder only. This shows the Bash deny path works; it is not the exact command in the proposal.

**Trace (G9):** `logs/tool-trace.jsonl` holds one metadata-only line per successful tool call (6 lines when checked). Fields: `duration_ms`, `hook_event`, `input_fields` (names only), `run_id`, `success`, `timestamp`, `tool_name`. No arguments or results were present in the lines inspected. Denied calls (steps 2, 3, 5) have no trace line, because PostToolUse does not fire for them.

Example line:

```
{"duration_ms": 6779, "hook_event": "PostToolUse", "input_fields": ["command", "description"], "run_id": "93d76ae2-a3c4-46ab-adad-a7d7ea28c9ed", "success": true, "timestamp": "2026-12-05T14:48:11.202221+00:00", "tool_name": "Bash"}
```

**Not proven by this probe:** the approval gate (G8) was only exercised on a Bash command it allowed; no Jira mutation or `git push` was tested. Subagent `--agent` identity (hooks in agent frontmatter) was not tested, only the coordinator identity. Applying the block to `.claude/settings.json` is the user's decision and is still open.
