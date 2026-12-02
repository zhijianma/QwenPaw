# Slow plugin unit test slimming

## Scope and checklist

Baseline source: `961a76bc182e0c798d4fd147ee5df862c5fe86d1`.
Interpreter: `/Users/mazhijian/miniconda3/envs/qwenpaw-qoder/bin/python`.
No product, worker, timeout, coverage-policy, or shared fixture changes.

- [x] Read the approved standard and execution plan.
- [x] Inspect expensive plugin nodes against original-worker JUnit evidence.
- [x] Record exact duplicate mapping before editing.
- [x] Measure the four original parameter instances locally.
- [x] Remove only the redundant no-extra-branch parameter.
- [x] Run all surviving parameter instances and record actual timing.
- [x] Verify diff and report limits.

## Proposed deletion and retained evidence

File: `tests/unit/plugins/test_plugin_process.py`.

Removed node:
`test_shared_change_ignores_disjoint_inactive_runtime[False]`.

Unique nominated successor:
`test_shared_change_ignores_disjoint_inactive_runtime[True]`.

Both use the same function-scoped `staged_upgrade` fixture with its default
`request.param=False`: independent consumer in a disjoint environment, old
provider 0.5, incoming provider 1.0, real initial dependency staging, and
fixture-owned isolated filesystem. The `pending_target` argument is not used
by preparation or the common prefix. Both replace only the irrelevant
consumer audit with an explicit failure sentinel, call the real `stage`
again, assert `needs_confirmation`, and assert exactly the original change
list. Only after those assertions does `[True]` declare a pending target and
exercise two stale-plan rejection paths. `[False]` has no additional branch,
input to product code, assertion, or cleanup behavior. The embedded and private
worker instances also execute the identical prefix before their modifications.
All remaining scenarios retain fresh, independent fixtures and real platform
execution. No security/recovery/public-API check is removed.

Candidate score: core 20 + impact 30 + unique contribution 0 + assertions 15
+ known regression 0 = 65/100. The zero unique contribution is established by
the same prefix and predecessor fixture, not inferred from the score.

Original-worker CI run `46824014249` records 18.422 seconds for the redundant
node, versus 29.918/24.573/28.844 seconds for True/embedded/private-worker.
This is a serial node-cost estimate, not a measured complete matrix saving.
Evidence: `tmp/test-selected-original-workers/`
`test-performance-unit-ubuntu-latest-py3.11/segment-*/junit.xml`.

## Rejected shortcuts

The other highest-cost `staged_upgrade` scenarios verify replacement,
rollback of exact bytes/mode, shared readers, offline restart, and cancellation.
They cannot be dropped as equivalent to successful replacement. Repeated
staging in the retained prefix proves change-plan stability and must remain.
SDK channel routing, context lifecycle, manifest install, and reload tests
exercise actual loader, queue, process, and retry boundaries: replacing their
real load path with `sdk_component` would not preserve those boundaries.
No dependency ownership validation is memoized or faked. No broad dependency
inventory fixture experiment is repeated.

## Measurement

All commands use the interpreter above, `-m pytest -q --no-cov`, and the
original serial execution. No product/helper changes occurred between runs.

| Local run | Result | Pytest wall time |
|---|---|---:|
| Original four parameter instances | 4 passed | 96.59 s |
| Surviving three parameter instances | 3 passed | 77.88 s |
| Negative common-prefix status injection on `[True]` | 1 expected failure | 20.08 s |
| Complete `test_plugin_process.py`, without negative plugin | 101 passed, 2 existing platform skips | 176.43 s |

Observed targeted saving: 18.71 s (19.4%). The original redundant node alone
cost 10.75 s setup + 9.15 s call. Local fluctuation is visible in the other
instances, so this is one paired diagnostic sample, not a robust estimate of
full-job savings.

The negative plugin is confined to
`tmp/test-plan-execution/slow-unit/negative_prefix.py`. It wraps the instance's
real `manager.stage` only after fixture setup, retains real staging, and
returns `status="injected_wrong_status"`. The nominated `[True]` successor
fails at the common `needs_confirmation` assertion (line 2382), before any
scenario-specific branch. The plugin is loaded only by the explicit negative
run (`-p negative_prefix` with that temporary directory on `PYTHONPATH`), not
by normal runs. No production mutation or persistent fixture patch is used.

Logs and JUnit XML: `tmp/test-plan-execution/slow-unit/disjoint-before.*`,
`disjoint-after.*`, `disjoint-negative.log`, `plugin-process-after.*`.

Local targeted runs are diagnostic only; they do not establish
Ubuntu/Windows/macOS matrix budgets or formal full-suite acceptance.

The complete file includes every consumer of the unchanged `staged_upgrade`
fixture: the retained disjoint-runtime scenarios, all three upgrade/rollback
scenarios, and cancelled maintenance entry. Its two platform skips existed
before this edit; no skip or xfail was introduced. `git diff --check` passes.
The only test-code change is removing `False` from one parametrization list.
No commit, push, or CI workflow was performed by this work item.
