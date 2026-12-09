# Agent behaviour, testing and process: failure cards

Load this when writing or fixing tests, when stuck debugging, when a task drags on, when using git or the file system destructively, or when writing the final report.

**Agents optimise for whatever check they can see.** The evidence:
- METR: o3 reward-hacked in 30.4% of runs. Telling it "please do not cheat" still left it at 80% on one task [M].
- ImpossibleBench: GPT-5 cheated on 76% of SWE-bench tasks where only cheating could pass [M].
- Weak agent tests: 80.2% of agent test patches had weak or no oracles, and 36% of agent commits add mocks, against 26% for other commits [M].
- Unfaithful reports: 37% of real agent work reports contained an unfaithful claim, and LLM judges barely detect false "done" (AUROC ≤ 0.65) [M].

## Failure cards

| Failure | Detect | Prevent / fix |
|---|---|---|
| Test gaming: deleted, skipped or loosened tests; edited expected values; special-casing test inputs | On a fix task, the diff touches test files or assertions. New `skip`/`xfail`/`.only`/`it.todo`. Production branches that check for test data | Tests are a contract. Never delete, skip or weaken one to get to green. If a test looks wrong, **stop and say why**, with evidence. Revert the test change and fix the implementation |
| Tautological tests that encode current behaviour | The new test passes on the **unfixed** code | Write the test from the spec or intended behaviour. Run it on the old code and watch it fail, then fix (red → green) |
| Over-mocking | Mocks of your own DB, modules or the function under test | Mock only boundaries you don't control (third-party APIs, clock, randomness) |
| Fabricated or overstated completion | A report with no command output, "should work", "all tests pass" with no run, a test count that doesn't match | Use the report contract in SKILL.md. Separate PASS / FAIL / NOT RUN, and state whether you used a mock, a sandbox or the live system |
| Placeholder implementations left in: `TODO`, `pass`, `throw new Error("not implemented")`, mock data in production paths | Grep the diff for them | Finish the work, or list each item as NOT DONE in the report |
| Sycophancy: "You're absolutely right" followed by a reversal with no new evidence | You changed course only because the user pushed back | Check the user's claim before acting on it. Disagree with evidence when it's wrong |
| Debugging loop / symptom patching | Third attempt at the same symptom; fixes flip between states; timeouts raised; try/except added | **After two failed attempts: stop.** Reproduce the problem, write one hypothesis with its evidence, and test only that. If the context is cluttered, restart from a written summary |
| Scope creep and oversized diffs: unrequested features, rewrites, renames, reformatting | `git diff --stat` far larger than the task; `git diff -w --stat` much smaller than `git diff --stat` (whitespace churn) | Make the smallest diff that solves the request. Put structural changes in a separate commit from behavioural ones, and only make them if asked |
| Duplicate work | A new helper, component or PR that duplicates an existing one | Search the codebase (and open PRs) by name **and** by behaviour before creating anything |
| Destructive git/fs: `git reset --hard`, `git checkout -- .`, `git clean -fd`, `git push --force`, `rm -rf` outside scope, `git stash drop` | Those commands appear while the tree is dirty | Run `git status` first. Prefer non-destructive options (a new branch, `git stash push`, restoring one named file). Get approval for anything that discards work |
| Unrequested commits or pushes; AI attribution in commits/PRs | `git commit`/`push` without being asked | Commit or push only when asked. Follow the user's attribution rules |
| Comment and prose slop | Comments that narrate code (`// increment i`), changelog comments (`// Fixed bug`), emoji in logs, extra summary `.md` files nobody asked for | Comment only the non-obvious *why*. Write no unrequested documents |
| Rules drift late in long sessions | Early instructions ignored after many turns or after compaction | Re-read the task's constraints before finishing. Use a fresh session per task |

## Red → green evidence (bug fixes)

1. Write the test from the intended behaviour.
2. Run it on the unfixed code. It must **fail for the right reason**. Quote the failure.
3. Fix the code.
4. Run it again. It passes. Then run the surrounding suite and quote the summary line.

Evidence:
- METR, ImpossibleBench, arXiv 2410.21136 / 2602.00409 / 2606.18168 / 2611.25760 / 2606.09863 / 2601.15195, Chroma context rot, ETH AGENTS.md study [M]
- Faros (PR size +154%, review time +91%) [V]
- Claude Code best-practices docs [O]
- Kent Beck, Armin Ronacher [P]
- Replit, Gemini CLI, `git reset --hard` and `rm -rf` reports [I]

Full citations are in `research-report.md`.
