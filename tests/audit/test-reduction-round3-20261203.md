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

## Collection-footprint experiment

A controlled local macOS/Python3.12 cProfile comparison kept the same four
`test_native_wire_request_and_response_match_host` cases and no coverage.
Selecting them after full Unit collection increased `_host_file_witness`
calls from16,303 to26,800 and `_capture_host_module_facts` cumulative time
from4.2715 to8.0175 seconds, with eight capture calls in both runs. The full
collection run reported4 passed,4 existing collection skips and18,783
deselected in25.68 seconds. Its four executed JUnit cases total13.402 seconds.
Nested cumulative times must not be added; the whole-run time also contains
collection. This supports collection-footprint sensitivity locally, not a
Windows attribution or a full-suite saving estimate.

Windows sample diagnostics now retain three alternating none/ctrace rounds
on seven isolated nodes and add a second profile selecting exactly those
seven nodes after complete Unit collection. Local collection verified the
selector and applicable hooks/actionlint passed. Diagnostic source commit:
`b20003d22f82796209b6b58ceddc24691eac3121`. Formal matrices and workers remain
unchanged. Native reference run47005335295 remains frozen atabd22e57e.

## Baseline Windows phase attribution

Raw baseline artifact segment logs retain pytest setup/call/teardown durations.
Across56,110 phase records, rounded totals are setup689.14, call6038.23 and
teardown241.18 seconds. These two-decimal log totals undercount small phases;
use the baseline summary7210.434 seconds for actual matrix execution and
JUnit7036.948 seconds for testcase totals. Never subtract rounded phase sums
from the matrix to infer unaccounted waiting.

The shared-change three-case fixture consumes29.49/29.84/29.39 seconds before
calls63.26/41.01/58.55 seconds (True/embedded/private-worker). MCP namespace
cases each spend only0.04–0.05 seconds in call, versus1.99–3.12 seconds setup
and2.45–3.55 seconds teardown. This supports the MCP setup consolidation but
not removing dependency ownership cases. Other SDK tests create the host
inside their test body, so pytest call time includes substantial preparation;
phase labels alone cannot distinguish business assertions from setup.

Evidence: `tmp/test-round3-20261203/windows-baseline-phases.json` and
`windows-baseline-sample-phases.json`, derived from run46846358363 at44991f5be.

## Completed reference attempt 1

Reference run47005335295 atabd22e57e finished all acquired jobs successfully;
its overall result failed because two macOS jobs never acquired a runner.
These are diagnostics with budget enforcement disabled, not formal passes.

| Matrix | Actual seconds | Test result | <=1800 |
|---|---:|---|---|
| Unit Ubuntu3.11 |2846.465|pass|no|
| Unit Ubuntu3.13 |4070.220|pass|no|
| Unit macOS3.11 |3147.724|pass|no|
| Unit Windows3.11 |4659.750|pass|no|
| Integration Ubuntu3.11 |1592.077|pass|yes|
| Integration Ubuntu3.13 |1426.710|pass|yes|
| Integration Windows3.11 |1978.397|pass|no|
| Contract Ubuntu3.11 |10.404|pass|yes|
| Contract Ubuntu3.13 |12.529|pass|yes|
| Contract Windows3.11 |17.362|pass|yes|

Windows Integration has1702 JUnit entries,0 errors/failures and7 existing
skips. All six fork cases pass, the spawn case takes2.183 seconds, and the
coverage copy/flush integrity stage succeeds. Its117 app identity records
and coverage include all five Windows capability obligations. This confirms
the happy-path cleanup in native CI; Windows injected-failure replay remains
unverified, and32m58.397s does not meet the budget.

Mac Unit's complete reference contains all201 previously reviewed native
core lines, including lock contention line424. Every raw source hash matches
the local source. This core map is not an exhaustive native inventory.
Windows-specific core files retain their reference lines in the older44991
selected Unit artifact, but its provenance is not the final candidate. The
older selected Windows Integration artifact failed teardown and cannot be
used as a valid candidate, even where its database contains expected lines.
Native validation therefore remains false.

Windows Unit's77m39.750s is not an attributed improvement over the prior
120m10.434s: the reference SHA precedes the MCP consolidation, CPU changes
from AMD Family25 Model17 to Family26 Model2, and10 dependency versions
change. The same ImageVersion and CPU count do not imply the same machine.
A single runner sample was dispatched separately as run47017013495 at
1d7133bb1d3eb216b8cf879a46faba6ded43d894 after reference Windows work ended.
Only the two unacquired Mac jobs were requested for one bounded retry.

## Correction: collection footprint is not yet a proven slowdown

A follow-up without cProfile, using temporary wall timers around the actual
worker-thread helpers, ran the same four native provider cases successfully.
Isolated selection:8.064 testcase seconds,8 capture calls totaling3.890s,
16,483 witness calls; full collection:7.210 testcase seconds,8 capture calls
totaling3.593s,26,808 witness calls. Loaded modules grow from4032–4552 to
6842–7119, but this single ordered pair does **not** show slower testcase
execution. The earlier cProfile result remains an observed profiled result,
not proof of an uninstrumented performance regression or a Windows cause.
Collection footprint and tracer interaction remain hypotheses; warm-up,
measurement overhead and runner variation require controlled comparison.

The temporary diagnostic branch now adds these boundary measurements for
both isolated and full-collection Windows samples after the cleanup fault
probe. It preserves production return values/errors and original workers.
The main branch contains no observation wrappers. Nested capture and witness
wall durations are not additive. This follows the distinction between
profiling and benchmarking in the [Python profiler documentation](https://docs.python.org/3.12/library/profile.html).

Reference attempt2: Mac Contract passed11.262s. Mac Integration again failed to acquire a hosted arm64 runner and was cancelled before steps. The one permitted retry is exhausted; no actual test duration exists for that matrix. Native validation remains unproven; this is not a test-time failure or an accepted exception.

## Matched Windows none/ctrace result

Run47017013495 at1d7133bb1d3eb216b8cf879a46faba6ded43d894 passed all six
sample runs on the same runner/dependency snapshot, alternating core order.
None actual seconds:85.720,80.970,79.607 (median80.970,max85.720).
Ctrace actual seconds:105.030,106.527,100.935 (median105.030,max106.527).
The median difference24.060 seconds is29.7% of the none median. This is the
seven-node sample's measured overhead, not a whole-suite extrapolation.

| Retained sample | none median s | ctrace median s |
|---|---:|---:|
| Shared-change stale plan / pending owner |37.776|51.652|
| Real isolated offline dependency installation |21.647|24.011|
| Provider prepare=True / stream=True |3.240|4.538|
| Provider prepare=True / stream=False |2.850|3.744|
| Provider prepare=False / stream=True |2.652|3.544|
| Provider prepare=False / stream=False |2.766|3.597|
| All nine MCP namespace cases in one isolated-owner table |3.267|4.551|

Per-phase medians show shared-change fixture setup12.39/16.25 seconds and
MCP setup2.34/3.25, teardown0.68/0.90 seconds (none/ctrace). The profiler's
main thread spends much time in Windows completion-port and thread-lock
waits; `_capture_host_module_facts` is absent from both Windows pstats files.
Waiting is not a diagnosis of idle or useless work. Supplementary timers on
the actual worker helpers are being collected by the temporary native probe.

Cleanup/worker probe run47019974025 uses temporary branch
`test/round3-windows-cleanup-probe-20261203` atd28e27accf16b562408c54805e19200c876e3210.
Its src/tests content is identical to the main implementation source; only
workflow and diagnostic scripts differ. It started after the paired Windows
sample ended, so no concurrent Windows test load was added.
