---
name: goal-creator
description: Create, draft, validate, and manage strong Codex goals that define durable final states rather than one-shot prompts. Use when the user explicitly asks to create, write, improve, start, define, track, complete, or block a goal; asks whether a task should be a goal; provides an objective and asks Codex to pursue it as a goal; or mentions a goal token budget, progress status, lifecycle, prompt-vs-goal distinction, or goal length limit. Do not use for ordinary one-off tasks unless the user explicitly requests goal management.
---

# Goal Creator

## Overview

Use this skill to turn an explicit user objective into a thread-scoped completion contract. A good goal says what must be true, how that truth will be checked, what must not regress, and when Codex should stop because no defensible path remains.

Goals are best for long-running work where the finish line is clear but the path is uncertain: debugging, flaky test investigation, performance tuning, migrations, benchmark-driven work, multi-step refactors, and research or audit tasks that need evidence-backed artifacts.

For beginner, learning, or tutorial-oriented goals, still define the finished state. Include the project context, technology, expected result, and intended level or audience, but do not stop at "explain this" unless the final learning artifact or demonstrable outcome is clear.

## Goal, Not Prompt

Treat this as the central distinction. A prompt asks Codex to do the next thing once. A goal defines a final state that should remain active until evidence shows the state is true, the user pauses or clears it, the budget stops it, or a real blocker prevents progress.

Do not write goals as instructions like:

- `Run the tests and fix what you find`
- `Investigate the flaky checkout test`
- `Improve the docs`
- `Look into the benchmark`

Those are prompts because they describe an action to take now. They do not say what final state must exist after one or many iterations.

Write goals as durable completion contracts:

- `Make the checkout test pass reliably on the current branch, verified by the relevant test command, while preserving public API behavior.`
- `Reduce p95 checkout latency below 120 ms on the benchmark while keeping the correctness suite green.`
- `Produce a docs page that explains the goal lifecycle and builds locally with all referenced commands matching current CLI behavior.`
- `Produce an evidence-backed audit that separates confirmed claims, approximate support, blocked claims, and remaining uncertainty.`

Before accepting a goal, ask: "If Codex completes one turn and stops here, how would it know whether to continue?" If the answer is unclear, the text is still a prompt. Rewrite it around the end state and the evidence needed to prove it.

## Quick Start

1. Confirm the user explicitly requested goal management.
2. Decide whether a goal is the right tool; use a normal prompt for simple one-off work.
3. Convert prompt-like wording into a durable final state.
4. Draft the goal with an auditable outcome, evidence surface, constraints, boundaries, iteration policy, and blocked stop condition.
5. Validate that the goal text is under 4000 characters with `scripts/validate_goal_length.py`.
6. Check the current goal state before creating a new goal.
7. Create a goal only when no active goal already exists.
8. Track progress against evidence, not vibes.
9. Mark the goal `complete` only when the objective is achieved.
10. Mark the goal `blocked` only after the same blocking condition has recurred for at least three consecutive goal turns and meaningful progress is impossible without user input or an external state change.

## Goal Quality Standard

Write goals as compact contracts. The strongest goals define six things:

- Outcome: what should be true when the work is done.
- Verification surface: the test, benchmark, report, artifact, command output, source material, or other evidence that proves it.
- Constraints: what must not regress while Codex works.
- Boundaries: which files, tools, data, repositories, or resources Codex may use.
- Iteration policy: how Codex should choose the next best action after each attempt.
- Blocked stop condition: when Codex should stop and what it should report if success is not reachable.

When the user is describing practical development work, also capture the human-facing context: technology or framework, repository or project scope, desired deliverable, and skill level or audience when relevant.

Use this pattern when drafting a `/goal` for the user:

```text
/goal <desired end state> verified by <specific evidence> while preserving <constraints>. Use <allowed inputs, tools, or boundaries>. Between iterations, <how Codex should choose the next best action>. If blocked or no valid paths remain, <what Codex should report and what would unlock progress>.
```

Keep the goal narrow enough to audit and broad enough for discovery. Avoid prescribing every step unless the path itself matters. Let Codex choose next actions, but fix the completion standard before work begins.

## Prompt-to-Goal Rewrite

When the user gives prompt-like text, preserve their intent but change the grammar from action to state.

1. Replace verbs of immediate action with the desired end condition.
2. Replace "try", "look into", "work on", "improve", or "continue" with measurable success criteria.
3. Name the evidence Codex must inspect before declaring completion.
4. Add constraints that must remain true during the work.
5. Add a continuation rule so Codex knows how to choose the next step after each failed attempt.
6. Add an honest stop rule for missing data, broken tooling, blocked access, or exhausted defensible paths.

Rewrite examples:

- Prompt-like: `Investigate why CI is failing.`
- Goal-like: `Make the failing CI check pass on the current branch, verified by the relevant local or GitHub Actions output, while preserving existing behavior. Between iterations, use the latest failure evidence to choose the smallest defensible fix. If the check cannot be reproduced or no valid path remains, report attempted paths, evidence gathered, blocker, and next input needed.`

- Prompt-like: `Improve performance.`
- Goal-like: `Reduce p95 latency below the agreed threshold on the named benchmark while keeping correctness tests green. Between iterations, compare benchmark output, inspect the hottest remaining path, make a targeted change, and rerun the benchmark. If the benchmark cannot run or no valid optimization remains, report evidence, attempted changes, and the blocker.`

- Prompt-like: `Reproduce this paper.`
- Goal-like: `Produce the strongest evidence-backed reproduction possible from available materials and local resources. Attempt feasible headline results, verify outputs where possible, and end with a report separating exact reproductions, approximate reconstructions, proxy support, blocked claims, and remaining uncertainty.`

## Creation Rules

Create goals only for explicit goal requests. Do not infer a goal from a normal implementation request, code review, research task, or reminder-style request.

Before calling `create_goal`, call `get_goal` if available. If a goal already exists, continue or report that state rather than attempting to create another goal.

Write the objective as a concrete outcome, not a vague process. Validate the final objective text before calling `create_goal`:

```bash
python3 scripts/validate_goal_length.py 'Reduce p95 checkout latency below 120 ms, verified by the checkout benchmark, while keeping the correctness suite green.'
```

Prefer:

- `Reduce p95 checkout latency below 120 ms, verified by the checkout benchmark, while keeping the correctness suite green. Use only the checkout service, benchmark fixtures, and related tests. Between iterations, record what changed, what the benchmark showed, and the next best experiment. If blocked, report attempted paths, evidence gathered, the blocker, and the next input needed.`
- `Make the checkout test suite pass on the current branch, verified by the relevant test command, while preserving public API behavior. Use the app code and tests only. Between iterations, inspect the latest failure and try the smallest defensible fix. If no valid path remains, report the evidence, suspected root cause, and missing input.`
- `Produce an evidence-backed reproduction report for the target paper using available materials and local resources. Attempt feasible headline results, verify outputs where possible, and end with a report separating confirmed findings, approximate reconstructions, blocked claims, and remaining uncertainty.`

Avoid:

- `Improve performance`
- `Refactor this code`
- `Reproduce the paper`
- `Work on the app`
- `Help the user`
- `Do the task`

Set `token_budget` only when the user explicitly provides a token budget or system/developer instructions require one. Do not invent budgets.

## CLI Lifecycle

When the user wants a command they can paste into Codex CLI, return the goal as `/goal <objective>`. Mention lifecycle controls only when useful:

```text
/goal          View the current goal
/goal pause    Pause an active goal
/goal resume   Resume a paused goal
/goal clear    Remove the current goal
```

When working through goal tools instead of CLI text, use `get_goal`, `create_goal`, and `update_goal` according to the rules in this skill. Pausing, resuming, clearing, interruption, and budget-limited transitions are user- or system-controlled; do not pretend the model can perform them if the tool surface does not expose them.

## When Not to Use Goals

Do not create a goal for:

- a one-line edit
- a simple explanation
- a short code review
- a question where the user wants one answer and then a stop
- a task with no clear finish line
- work where the evidence cannot be inspected or described

If the user asks for a goal but the finish line is vague, draft a stronger goal and ask only for genuinely necessary missing details.

## During Work

Use ordinary planning and progress updates to make the goal legible. Keep the goal objective stable unless the user changes it. If the user changes the objective materially, treat that as a new goal request only if the goal tools allow it; otherwise explain the current active goal and ask how to proceed.

Evaluate progress against concrete evidence: files changed, commands run, tests passed, benchmark output, generated artifacts, logs, source material, or research findings. A goal is not complete because it sounds plausible; it is complete only when the evidence satisfies the contract.

When the user asks for status, call `get_goal` if available and summarize:

- current objective
- status
- budget information when present
- what has been completed
- next meaningful step

When work is research-like, preserve levels of certainty. Separate confirmed findings, approximate or proxy evidence, blocked claims, and remaining uncertainty.

## Completion Rules

Call `update_goal` with `status: complete` only when the stated objective has actually been achieved and no required work remains. Do not mark a goal complete just because the response is ending, the work is partially done, the token budget is low, or the next step is merely inconvenient.

If completing a budgeted goal, report the final token usage returned by the tool.

## Blocking Rules

Call `update_goal` with `status: blocked` only when all of these are true:

- the same blocking condition has appeared for at least three consecutive goal turns
- the blocker prevents meaningful progress
- resolving it requires user input or an external state change
- no reasonable independent fallback remains

Do not mark a goal blocked because the work is hard, slow, uncertain, or would benefit from clarification. Continue making progress where possible.

If data, benchmarks, seeds, source material, external systems, or permissions may be unavailable, make the blocked condition explicit in the goal text. The final report should identify what was attempted, what evidence was gathered, what is blocked, and what would unlock progress.

## Length Validation Script

Use `scripts/validate_goal_length.py` whenever drafting or revising a goal. The default limit is strict: the goal must be fewer than 4000 characters. Exactly 4000 characters is invalid.

Examples:

```bash
python3 scripts/validate_goal_length.py 'Finish the migration, verified by tests.'
python3 scripts/validate_goal_length.py --file /path/to/goal.txt
printf '%s' "$GOAL_TEXT" | python3 scripts/validate_goal_length.py
```

## Example Triggers

- "Create a goal to finish this refactor."
- "Start a goal: migrate the app to the new API."
- "Turn this task into a strong `/goal`."
- "Improve this weak goal."
- "Check that this goal is under 4000 characters."
- "Track this as a goal with a 30k token budget."
- "What's the status of my current goal?"
- "Mark the goal complete."
- "This is blocked; update the goal."

When the user asks to complete or block a goal, independently verify that the completion or blocking rules are satisfied before updating the goal state.
