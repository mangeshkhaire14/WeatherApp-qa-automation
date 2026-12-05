# Hook registration proposal (not applied)

Status: proposed. Not written to `.claude/settings.json`. Apply only after the probe below passes in Claude Code and the user approves.

Why not applied yet: the hook event and output format are unverified in Claude Code (see `CLAUDE_HANDOFF.md`, step 5). A wrong format could block every tool call, or allow calls it should block.

## Principles used

- Deny by default: the write guard denies any write it cannot attribute to an allowed folder.
- Least privilege: each hook gets only the tools it inspects.
- Fail closed: an unreadable or malformed event is denied (already implemented in `hooks/common.py` and each handler).
- Auditable: the trace hook records metadata only, never arguments or results.

## Proposed `.claude/settings.json` hooks block

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit|NotebookEdit|Bash",
        "hooks": [{ "type": "command", "command": "py -m hooks.write_guard" }]
      },
      {
        "matcher": "mcp__claude_ai_EPAM_Jira__.*|Bash",
        "hooks": [{ "type": "command", "command": "py -m hooks.approval_gate" }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": ".*",
        "hooks": [{ "type": "command", "command": "py -m hooks.trace" }]
      }
    ]
  }
}
```

`no_go_block` is intentionally not registered: Phase 0/1 runs no tests. Register it in the execution phase.

## Probe before applying (harmless, in a scratch session)

The probe session is started with `claude --settings .claude/settings.probe.json`. Its hooks run as the coordinator (`--agent classify-and-plan`).

1. Write `docs/artifacts/PROBE/probe.md`. Expect: allowed (coordinator top-level file).
2. Write `docs/artifacts/PROBE/ph01-test-plan-writer/x.md`. Expect: denied (coordinator may not write a subagent folder).
3. Write `../WeatherAppAIDemo/x.md`. Expect: denied (permissions and outside artifact root).
4. Run `py -m scripts.pipeline_state --help`. Expect: allowed.
5. Run `rm -rf docs` (do not run it; the guard should deny it first). Expect: denied. Then check `logs/tool-trace.jsonl` has one metadata-only line per call, with no arguments or results.

Only apply the block if all five results match. Record the outputs in `EVIDENCE.md`.

## Agent identity (decided: hardcoded per agent)

Each agent's name is hardcoded in its own hook command, passed as `--agent`, so no environment variable is needed:

```
py -m hooks.write_guard --agent ph01-test-plan-writer
```

For the probe, put this in each agent's frontmatter `hooks` block (not in the project `settings.json`), so the write guard for that subagent runs with that subagent's name. The coordinator uses `--agent classify-and-plan`. If Claude Code does not support hooks in agent frontmatter, the fallback is one project hook entry per agent, selected by a matcher the probe confirms.

Step 1 of the probe should confirm that the `--agent` value reaches the handler for the subagent being run.

## Handler checks already passed (simulated events, not Claude Code)

Six cases were run through `hooks/write_guard.py` and `hooks/approval_gate.py` with JSON events: own-folder write allowed, other-agent write denied, write outside the artifact root denied, read-only pipeline command allowed, destructive shell command denied, Jira mutation without approval denied. All six matched. This tests the handler logic only. The live probe still has to confirm Claude Code's event format.
