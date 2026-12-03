# Round 3 test reduction evidence

Approved design: `docs/superpowers/specs/2026-12-03-windows-test-round3-design.md`.
Baseline: `44991f5be2df4c266c528ee75ca42c9abecc5910`.

## Changes and preservation

- Nine MCP namespace parameter nodes become one table-driven test with all nine original display/fallback/expected tuples. The real SDK MCP plugin, DriverManager, discovery and exposure projection remain. Each row has a new directory/manager, closes its manager before the next row and asserts all fake transport connections are closed. No production behavior or safety scan is mocked out.
- Remove only the sdk=False instance of the direct combined-requirements test. Its sdk=True owner executes identical requirements intersection and DependencyGate checks; the sdk field is not consumed on this path. Windows historical cost: 0.072 seconds. No minutes-level benefit is claimed.
- Universal 1800-second budget tests replace the old 1200-second boundaries and exception-evidence contract. This is a user-authorized contract update, not equivalent-test removal. One additional budget regression node is retained.
- Scores retain old node keys and historical timings. Exact old→new mapping: `test-reduction-round3-20261203.json`. Active inventory: 20,497→20,489, net reduction 8 (test preparation consolidation/removal -9; budget regression +1). Functional input cases are preserved.

## Verification

Local qwenpaw-qoder environment (macOS/Python3.12), no coverage during Unit comparison:

| Check | Result |
|---|---|
| Entire MCP file before | 13 passed, 13.11 seconds |
| Entire MCP file after | 5 passed, 7.12 seconds |
| One wrong namespace injected for each original row | 9 expected assertion failures, 0 teardown errors |
| Entire manifest dependency file | 82 passed, 79.50 seconds |
| CI timer/policy regression file | 75 passed, 7.12 seconds |
| Fork module plus existing cleanup unit file, subprocess coverage enabled | 32 passed, 35.98 seconds |
| Collection after changes | 20,489 Unit/Integration nodes, exact active-score equality |
| Applicable pre-commit hooks | Passed |

The local file improvement is one paired observation, not a Windows or full-matrix estimate. Windows paired none/ctrace samples and complete native reference are separate pending evidence.

## Fork cleanup evidence

The original ungated setup with a terminal-state assertion failed after 60 seconds with task status running; the app logged cancellation of 174 running requests. Marker-only handling was insufficient under a mid-child failure injection. A local one-shot mock handler prevents repeated spawn even with copied parent history; final cleanup checks both parent task completion and owned chat states. The happy path additionally requires exactly one new finalized worktree and a FORK_BRANCH result.

The final controlled mid-child failure retained the intended injected assertion, cancelled the parent and child, and exited without graceful-shutdown timeout or forced coverage failure. The shutdown guard and its original timeouts were unchanged. Raw logs: `tmp/test-round3-20261203/`. Windows confirmation remains pending; local success is not final acceptance.

## CI status

Reference run47005335295 at abd22e57e gathers complete Contract and native executable-line/source-hash maps in addition to existing Unit/Integration references. Native validation remains false until evidence is sufficient. No worker or formal OS/Python matrix changes. Diagnostic collection/source-map work is not claimed as formal budget acceptance.
