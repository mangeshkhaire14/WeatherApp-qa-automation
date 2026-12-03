# Capstone Project Review Checklist & Technical Quality Check Pointers

This document combines the complete content from **Capstone project review checklist.pdf** and **Technical Quality Check Pointers.pdf** without any omission.

---

## Part A: Best practices while working on capstone project

| Checklist item | What to build in Claude Code | How an assessor sees it |
| :--- | :--- | :--- |
| **1.4 No hardcoded secrets** | Tokens only in environment variables; `.env` in `.gitignore`; `.mcp.json` uses `${VAR}`; deny reads of `.env` in `settings.json` | `.env.example`, secret scan in CI, no keys in git history |
| **2.1 State offloading** | Subagents write full outputs (logs, DOM dumps, reports) to `workspace/artifacts/` and return a path plus a 5-line summary | Artifact folder; subagent prompts say "return path and summary, never the full file" |
| **2.2 MCP on demand with fallback mechanism** | Pull Jira, Confluence, GitLab or SonarQube data through MCP when needed; do not paste requirements into prompts | `.mcp.json` and a trace showing the tool call |
| **2.3 Truncation and summarisation** | `/compact` guidance in `CLAUDE.md`; a rolling `state/summary.md` rewritten at each phase end; split long runs into one session per phase | Summary file per phase; no phase restarts from raw history |
| **3.1 Short-term continuity** | A `state/run.json` with current phase, decisions and user corrections, re-read at the start of each phase | Run file updated after a correction |
| **3.2 Long-term persistence** | A `state/memory.json` or markdown notes (known flaky tests, environment quirks, reviewer preferences) loaded by a Skill on the next run | Second run uses a fact saved by the first |
| **3.3 Shared-state isolation** | Each subagent has its own tool list and write folder (`artifacts/<agent>/`); only the coordinator writes `state/`; hooks block writes outside the agent's folder | `tools:` lines in agent files; hook script |
| **4.1 Structured tool execution** | JSON Schema for every artifact; a validation script runs after each agent; MCP failures return a defined error object and the agent continues or stops cleanly | `schemas/`, validator output, a forced-failure test |
| **4.2 Self-healing** | A bounded retry loop: run, capture error to file, feed back, retry (for example `/loop` or a script wrapper) | Log showing failure, repair and a green rerun |
| **4.3 Circuit breakers** | Hard cap on retries (3 is a sensible default), `--max-turns` for headless runs, token budget per phase, stop and escalate when exceeded | Loop counter file; a test that trips the breaker |
| **5.1 Tier routing** | `model`: set per subagent: a small model for classification, formatting and schema checks; the strongest model only for the coordinator and hard reasoning | `model:` field in each agent file |
| **5.2 Caching** | Keep static rules and templates stable and at the top of context (`CLAUDE.md`, Skills) so cached prefixes are reused; do not edit them mid-run; if the SDK is used, set cache control on static blocks | Cache-read tokens visible in the cost report |
| **5.3 Cost monitoring** | A script totals input, output and cached tokens and cost per run from the logs and writes `logs/cost.json` | Cost report per transaction |
| **6.1 HITL gates** | Any permanent external write (Jira create, merge request, test deletion, status change) requires a logged approval file; a `PreToolUse` hook blocks the call without it | Approval log with who, what and when |
| **6.2 Observability** | Hook-written JSONL of every tool call, plus OpenTelemetry export or an observability tool; one trace per pipeline run | Screenshot or exported trace of one full run |

---

## Part B: Technical Quality Check Pointers

### SECTION 1: CONTEXT WINDOW HYGIENE & MANAGEMENT
- **2.1 State Offloading & Intermittent Storage:** Did the agent save heavy sub-task outputs/artifacts to an external shared path (e.g., project-level directory, local DB) instead of stuffing all historical files back into the LLM context window? (e.g., Saving raw validation logs externally).
- **2.2 Model Context Protocol (MCP) Integration:** Did the candidate correctly configure MCP servers or structured context tools to pull data dynamically on-demand, rather than static prompting?
- **2.3 Context Truncation & Summarization:** Does the workflow have an automated mechanism (sliding window, rolling summaries, or semantic vector pruning) to keep long conversations from breaking the context boundary?

### SECTION 2: MEMORY ARCHITECTURES
- **3.1 Short-term Conversation Continuity:** Did the agent demonstrate proper session-state tracking, keeping its immediate past actions and user corrections intact across a single run without losing its trail?
- **3.2 Long-term Episodic Persistence:** Did the agent persist critical learning across separate execution runs via an externalized state database (e.g., saving user preferences or recurring environment configurations)?
- **3.3 Multi-Agent Shared State Isolation:** Did the agent network enforce clear state isolation rules to prevent agents/sub-agents from corrupting each other's memories?

### SECTION 3: REASONING PATTERNS & TOOL EXECUTION
- **4.1 Structured Tool Execution:** Did the agent invoke all external tools strictly using predefined JSON schemas, successfully handling unexpected tool responses without throwing uncaught app crashes?
- **4.2 Self-Healing Loop Implementation:** Did the agent catch its own code, execution, or compilation errors and feed them back into its reasoning engine to retry autonomously at least once?
- **4.3 Infinite Loop Circuit Breakers:** Did the system explicitly implement an absolute ceiling (`max_iterations` or a validation counter) that kills the execution chain before it consumes infinite tokens in a circular run?

### SECTION 4: TOKENOMICS & COST OPTIMIZATION
- **5.1 Model Inheritance & Tier Routing:** Did the system route smaller/deterministic sub-tasks (like simple classification or formatting checks) to cheaper, smaller models, reserving the expensive LLMs exclusively for complex orchestration tasks?
- **5.2 Caching Strategies:** Did the implementation activate prompt caching features (e.g., Anthropic prompt caching headers) for long system instructions or static project rule documents?
- **5.3 Token & Cost Monitoring:** Did the application implement tracking parameters to aggregate and log total tokens used (input, output, cached) and calculated run costs per completed transaction?

### SECTION 5: HUMAN-IN-THE-LOOP (HITL) & MONITORING
- **6.1 Interactive HITL Gates:** Did the pipeline enforce a hard pause and wait for an explicitly logged human approval before executing any permanent, high-impact external mutation?
- **6.2 Observability Tracing Module:** Did the candidate integrate a production-grade LLM observability library to visually trace the exact path the agent executed?