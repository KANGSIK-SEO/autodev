# 24/7 Coding Agent

GitHub Issues -> Upstage Solar -> self-verification (pytest) -> commit/push/draft PR only on pass.

## Flow

```
Issue opened
   ↓
GitHub Actions trigger (or 30-minute cron)
   ↓
Run background_agent.py
   ↓
Understand repo structure → make a plan (Solar)
   ↓
Syntax check (free) → generate code + tests (Solar) → pytest self-verification
   ↓ (only if the issue specifies a memory/CPU limit)
Actually run it and observe RSS/CPU → treat exceeding the limit as a "code defect"
   ↓ (every time it's about to pass and exit — pre-exit hook)
A sub agent (an independent reviewer with a separate prompt) reviews it once more
   ↓ (at the end of every attempt — progress-logging hook)
A sub agent writes a one-line progress note → keeps updating a single issue comment
   ↓
On failure, pass the error (or the exceeded resource numbers, reviewer's comments) along and retry up to 2 times
   ↓
Pass ─────────────┬───────────── Fails all the way through
   ↓                              ↓
Commit + push branch/files      No commit/PR
   ↓                            Issue comment + bot-failed label
Open draft PR + issue comment   (for a human to check)
+ bot-done label
```

What happens automatically without human intervention is only up through **writing code → generating tests → verification → (on pass) commit/push/open PR**.
The PR is always opened as a **draft**, and **merging is done by a human** (auto-merge without review is risky).
If verification ultimately fails, broken code is never pushed — only a failure log is left on the issue.

### Harness (catching the AI flailing early)

It's a "simple harness" consisting of just a few ordinary Python functions, with no MCP. There's
nothing special beyond passing the message along as the `error` for the next retry whenever a
check fails — as the number of needed checks grows, you just add one more function next to
`check_*`/`sub_agent_review`.

- **Syntax check**: Verified immediately with `compile()` right after code generation — if it's
  wrong, it skips straight to the next retry without even reaching the pytest/resource check
  (nearly free).
- **sub agent — pre-exit hook**: Every single time it's about to pass pytest (+ resource check)
  and exit, it's given one more review, with a completely fresh prompt assigning it only the role
  of an "independent reviewer, not the author." It's a known failure pattern that asking the same
  model that wrote the code, in the same context, "is this really your code?" doesn't catch its
  own mistakes well (per the case of LangChain's Terminal Bench harness improvement — the main
  failure cause was the agent writing the code, reading it back, saying "looks fine," and just
  exiting; the fix was a hook that intercepts right before exit and forces one more verification
  pass), so it doesn't exit immediately just because pytest passed.
- **sub agent — progress-logging hook**: At the end of every attempt, a sub agent leaves a
  one-line Korean note and keeps updating a single issue comment. After it runs all night
  unattended, you can see exactly what was tried overnight just by checking that one comment in
  the morning (the same idea as the `PROGRESS.md` handoff pattern in multi-session agents).

### Resource-threshold-based verification

If the issue body specifies a memory/CPU limit, like "must not exceed 128MB" or "keep CPU under
50%," the planning stage (Solar) extracts that number as `resource_limits`. Even in this case,
pytest still does ordinary function-level correctness verification as usual (the generated code is
instructed to keep a function + `if __name__ == "__main__":` block structure — imports stay light,
and the actual work happens only inside the main block). After pytest passes, it **additionally**
actually runs `python issue_N.py` and observes RSS/CPU via `/proc` at 0.2-second intervals. The
moment the limit is exceeded, it immediately kills the process, judges it a "code defect (e.g. a
leak)," and passes that number into the retry loop — meaning a commit only happens if it passes
both correctness verification and resource verification. For ordinary issues with no limit
specified, the resource-verification step doesn't run at all. Since it's `/proc`-based, it's
Linux-only (ubuntu-latest).

Separately from this measurement, regardless of whatever limit the issue sets, an `RLIMIT_AS`
2048MB safety net is always applied to the child process. This is an absolute ceiling purely to
prevent generated code from swallowing the entire CI runner before the polling (at 0.2-second
intervals) can catch up, so it isn't set to exactly match the per-issue limit (e.g. 50MB) — doing
that would cause even normal code to die instantly from just the python3 interpreter's default
virtual memory usage.

## Setup (one-time)

1. Add under **Settings → Secrets and variables → Actions**:
   - `UPSTAGE_API_KEY`: Upstage Solar API key (`GITHUB_TOKEN` is automatically provided by Actions)
2. **Settings → Actions → General → Workflow permissions**
   - Select "Read and write permissions"
   - Check "Allow GitHub Actions to create and approve pull requests"
3. Create labels (one-time, they are not auto-created if missing):
   - `bot-processing`, `bot-done`, `bot-failed`

## Run conditions

| Trigger | Condition |
|--------|------|
| Issue opened/reopened | Immediately |
| Schedule | Every 30 minutes |
| Manual | Actions tab → Run workflow |

If an issue already has the `bot-processing` or `bot-done` label, it's skipped (to prevent duplicate processing).

## File structure

```
autodev/
├── .github/workflows/coding_agent.yml   # Trigger & execution
├── agent/background_agent.py            # The core agent (the file the workflow actually runs)
├── agent/coding_agent.py                # Older, simple prototype (not used by the workflow, for reference only)
├── solutions/                           # Generated code (auto-generated)
├── tests/                               # Generated tests (auto-generated)
└── logs/                                # Run logs (uploaded as Actions artifacts)
```

## Limitations & areas for improvement

- Doesn't read repo context deeply (only up to 20 file paths + the beginning of the top 5 files) — can be inaccurate on large repos
- If multiple workers pick up the same issue at the same time, a race can occur (currently `AGENT_WORKERS=3` in parallel)
- Rate limits: both Upstage and the GitHub API have them — `GITHUB_TOKEN` has a limit of 1,000
  requests per hour per repo. Processing a single issue takes more than 10 GitHub API calls, so
  this can be hit if issues pile up (there's currently no retry/backoff for failed requests)
- An issue that ended as `bot-failed` must be reopened or have the label removed by a human for it to be retried
