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

## Follow-up read-only hotspot assessment

The accepted one-parameter deletion is not sufficient to close the matrix
budget gap. This follow-up makes no further test-code changes.

Original-worker Ubuntu3.11 JUnit file totals are:

| File stem | Serial testcase seconds |
|---|---:|
| `test_plugin_process` | 241.413 |
| `test_channel_host` | 144.210 |
| `test_manifest_dependencies` | 104.183 |
| `test_cli_invocation` | 79.685 |
| `test_plugin_reload` | 77.386 |
| Total | 646.877 |

These are testcase totals, not complete job wall time. They nevertheless show
that even the impermissible removal of all five files would not close the
reported Ubuntu3.11 approximately 841-second wall-time deficit. A claim that
small duplicate deletion within these files solves the budget is unsupported.

### Concrete candidates and decisions

1. **Isolated installation preparation** — `install_case` in
   `test_manifest_dependencies.py`, used by two declaration inputs, two repair
   inputs, real tool installation, and Whisper migration (six instances).
   A fresh cProfile run of
   `test_manifest_dependency_installs_offline_wheel_in_isolated_python`
   passed in 14.78 pytest seconds (18.834 profiled whole-process seconds).
   `install_case` consumed 13.971 seconds; `dependency_python` consumed only
   1.575 seconds; all `shutil.copytree` calls together consumed 2.620 seconds.
   Copy costs overlap dependency setup and must not be added to it. A
   hypothetical elimination of all copying is only a 2.620-second local
   single-case ceiling, not a demonstrated saving. Multiplying by six gives
   a speculative 15.72-second ceiling, not a CI estimate. Sharing a mutable
   virtualenv or linking writable metadata would violate isolation and
   ownership observation. The real pip subprocess, publication, imports,
   RECORD and data-placement checks must remain. No implementation proposed
   without evidence that an independent copy can be made cheaper.

2. **Version-warning 2×2×2 matrix** —
   `test_existing_plugin_version_mismatch_is_a_load_warning`. Combining both
   dependency names into one manifest would change the original single-input
   boundary; dropping SDK/non-SDK or manifest/requirements dimensions would
   lose distinct registration/declaration paths. No exact successor exists
   for removal. No saving claimed.

3. **Channel update and lifecycle matrices** —
   `test_update_replaces_worker_and_preserves_data[False/True]` exercises
   direct lifecycle reload versus dependency-review/apply, respectively.
   The latter's 19.670 seconds cannot substitute for the former's 5.012-second
   direct API path. Public-entry False/True lifecycle cases similarly differ
   in whether Python registration accompanies a channel worker. They retain
   separate owned-resource and config-cleanup boundaries. No removal proposed.

4. **Reload link and cache cases** — root, previously owned root, relative
   root, file, and directory symlinks differ in ownership/inventory and path
   semantics; same-size/mtime bytecode cases differ in backend/module link
   resolution and external pycache behavior. An ordinary rollback case does
   not carry the symlink/external-data assertions, and vice versa does not
   establish an equivalent no-provision input. Keep all real reload boundaries.

5. **CLI routing cases** — invoke, group invoke, lazy, alias, and nested use
   distinct Click routing methods. Each invocation creates/closes an actual
   plugin session and asserts registration, activation, managed execution,
   cleanup, and writer availability. Reusing one session to save startup
   would change the cleanup/public invocation contract. No removal proposed.

6. **A proven but negligible duplicate** —
   `test_both_constraints_apply_when_same_package_is_declared_twice[False]`
   could be carried by `[True]`: only the irrelevant `sdk` manifest field
   differs, while `combined_requirements` reads raw JSON `dependencies` and
   `requirements.txt`, and the same direct `DependencyGate.evaluate` and
   assertions run without any loader/SDK activation. The False node costs
   **0.022 seconds** in Ubuntu3.11 JUnit (True: 0.018 seconds). This is an
   optional cleanup candidate, not a worthwhile performance action. It is
   deliberately not edited and no minutes-level saving is claimed.

Profile evidence:
`tmp/test-plan-execution/slow-unit/manifest-install.pstats` and
`manifest-profile.log`. The profile preserves the actual isolated interpreter
and installer; no product calls or validation paths were replaced. Profiling
adds overhead, so it is diagnostic attribution rather than a before/after
benchmark. The ownership scan and recovery work in `staged_upgrade` remains
necessary; this assessment does not propose caching or faking that work.

**Conclusion:** this scoped inspection found no additional defensible
minutes-level test-only reduction. The small remaining candidate and unsafe
shortcuts cannot justify a budget-passing claim. Further progress needs new
measured hotspots elsewhere or a separately reviewed way to reduce preparation
while retaining the full real boundary; matrix/worker/timeout relaxation is
not authorized by this assessment.

## Approved follow-up: read-only portability router preparation

- [x] Inspect every consumer of the local `api` fixture.
- [x] Record original complete-file result and timing.
- [x] Remove unrelated Harness setup only from two read-only route tests.
- [x] Preserve explicit real Harness setup for all original mutation paths.
- [x] Run unchanged tests, a registry-access tripwire, and file checks.

Exact unchanged nodes:
`tests/unit/app/routers/test_portability_imports_router.py::test_events_are_sse_and_replay_sequence`
and `::test_current_job_is_agent_scoped`.
Their real route implementations perform localhost validation, resolve the
workspace, and call the already isolated `_Jobs.subscribe` or `_Jobs.current`.
Neither reads installed plugins, Harness state, or the plugin registry. Their
SSE media type, replay sequence, workspace binding, result, and call assertions
remain unchanged. They do not acquire a fake replacement for the loader.

The original `api` fixture unnecessarily loaded three real Harness plugins in
both cases. Move that dependency to explicit `usefixtures` marks on
`test_job_routes_pin_workspace_and_submit_selection`,
`test_plugin_import_requires_explicit_confirmation`, and
`test_third_party_agent_cannot_start_pawport`; all retain the original real
fixture. `test_sources_probe_only_returns_detection` already requests it
explicitly. The localhost-only test never used it and remains unchanged.
No test nodes, input values, assertions, fixture scope, or mutable shared state
are removed or combined.

Original-worker testcase totals for the two candidates: Ubuntu3.13 24.846 s,
Ubuntu3.11 8.252 s, macOS3.11 6.242 s. These are ceilings on possible savings,
not measured matrix improvements.

Validation of this follow-up:

- Before: **7 passed in 10.65 s**; after: **7 passed in 9.16 s**.
  Measured whole-file saving is **1.49 s**, not the CI testcase ceiling.
  The after run's unrelated source-detection teardown was slower, so no
  full-matrix inference is made from this one paired sample.
- The two unchanged nodes pass with a temporary plugin making
  `PluginRegistry.__new__`, `routes.harness_plugin_state`, and
  `routes.require_harness_plugin` raise on any access: **2 passed in 1.34 s**.
  This proves their executed route paths do not need those registry boundaries.
- Logs and JUnit: `tmp/test-plan-execution/slow-unit/portability-router-*`;
  tripwire: `router_registry_tripwire.py` in that same temporary directory.
- The diff is only removing one fixture dependency and adding three explicit
  `usefixtures` marks. No node or assertion was removed, and the shared
  `installed_router_harnesses` implementation was not changed.
- JUnit totals for the two targets: SSE **1.486 → 0.002 s**, current-job
  **1.613 → 0.001 s**. These include fixture time and do not replace the
  measured whole-file result above.
- Pre-commit on the changed test file passed every applicable hook, including
  mypy, black, and flake8; `git diff --check` passed. No commit was made.
