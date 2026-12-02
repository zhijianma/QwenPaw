# Integration app coverage integrity

## Checklist and scope

- [x] Reproduce original forced-shutdown and missing-own-data gaps.
- [x] Preserve shutdown budgets (15 + 5 + 5 seconds) and worker counts.
- [x] Give every app launch attempt its own coverage basename.
- [x] Require the attempt's parent PID data and nonempty executed lines.
- [x] Reject forced shutdown even when a data file already exists.
- [x] Keep combine in the measured test session; CI skips duplicate HTML only.
- [x] Extend existing unit tests, verify RED/GREEN and real isolated app smoke.
- [x] Run formatting, typing, lint, and diff checks.

Only `tests/integration/conftest.py` and the existing
`tests/unit/test_integration_timeout_config.py` change. No product logic,
helper API, timeout, worker, or compatibility format is added. No commit,
push, or workflow trigger is performed by this work item.

## Failure and minimal fix

The original nested `_shutdown_app` returned normally after SIGINT or
CTRL_BREAK timed out and terminate/kill was necessary. It did not check
coverage. Another module's data could let the aggregate combine pass.
The independent original-function proof is
`tmp/test-plan-execution/native/forced-shutdown-proof.json`.

The same shutdown function is now module-private for direct behavior testing.
Coverage mode rejects a forced shutdown after performing the existing cleanup.
Every launch, including startup retries, receives
`integration_subproc.<uuid>` as `COVERAGE_FILE`. Successful shutdown requires
that basename's parallel file for the exact launched parent PID, read by
`CoverageData`, with nonempty executed lines. Other attempt files, child PID
files, and empty data cannot substitute for this evidence. Corrupt databases
raise from CoverageData instead of passing. Raw files remain available until
the existing session combine; failed attempts fail the test before later
attempt data can mask them. Noncoverage termination behavior is preserved.

CI `QWENPAW_TEST_ARTIFACT_DIR` signals that the matrix owns the final report.
Sessionfinish still runs coverage combine, but skips per-segment HTML in that
case. Direct local coverage retains HTML generation. Combine failure now
sets the session result to failed, preserving an existing nonzero exit status.

## Filename-format evidence

This uses the installed coverage parallel-file convention, not a new format
compatibility layer. Local coverage 7.15.4 and CI coverage 7.18.0 both use
`<basename>.<hostname>.pid<PID>.X<random>x`. Verified from the actual local
package and the downloaded 7.18.0 wheel's `coverage/sqldata.py` function
`filename_suffix`. The wheel is retained under
`tmp/test-plan-execution/coverage-integrity/`.

CI version evidence includes `pip-freeze.txt` in:

- `tmp/test-selected-original-workers/test-performance-integration-ubuntu-latest-py3.11/`
- `tmp/test-selected-original-workers/test-performance-contract-windows-latest-py3.11/`
- `tmp/test-policy-selected/contract-macos311/`
- `tmp/test-performance-reference/integration-ubuntu313/`

The real-data unit test uses CoverageData's own `suffix=True` generation, so
an incompatible upstream filename change fails visibly instead of silently
accepting another process's data.

## Verification

All evidence is under `tmp/test-plan-execution/coverage-integrity/`.
Interpreter: `/Users/mazhijian/miniconda3/envs/qwenpaw-qoder/bin/python`.

- `red-behavior.log`: after extracting the original shutdown function without
  behavior changes, **8 failed, 5 passed**. Both forced-shutdown variants and
  other-attempt/child/empty data failed because no exception was raised; CI
  still generated HTML; combine errors still returned a success status.
- `green.log`: final existing unit file **18 passed in 0.21 s**. Coverage
  includes exact timeout sequences, real parent CoverageData acceptance,
  distinct identities across actual fixture retry iterations, simulated
  POSIX/Windows signal selection, noncoverage fallback, local/CI report
  ownership, and combine failure.
- `real-app.log`: `tests/integration/test_healthz_router.py::test_healthz`,
  **1 passed in 15.58 s** with coverage and the CI report-owner environment
  enabled. This launched its own temporary workspace and free local port;
  the developer backend was not used. Parent coverage validation and real
  coverage combine succeeded; no segment HTML was generated.
- `real-app-summary.json`: combined data has **1099 measured files and 59235
  executed lines**. This is a smoke result, not whole-suite coverage evidence.
- `precommit.log`: `pre-commit run --files tests/integration/conftest.py
  tests/unit/test_integration_timeout_config.py` passed all applicable hooks,
  including mypy, black, and flake8. `git diff --check` also passes.

An initial smoke command used the nonexistent `test_health.py` path and
collected no tests; it was corrected to `test_healthz_router.py`. It is not
counted as a passing validation. An intermediate mocked stdout lacked a
stream API; the test double was corrected to `io.StringIO`, and final unit
validation has no thread warnings.

## Limits

Native Windows signal delivery has not been rerun here; the branch selection
is tested, and CI must still validate actual CTRL_BREAK delivery and flushing.
The previous silent coverage loss may now expose real teardown failures on
slow platforms; those must be fixed rather than increasing timeouts or
accepting partial data. This change alone does not prove full matrix budgets,
native coverage completeness, or the final same-SHA acceptance runs.

## Independent batch-review corrections

Review of `5003a7806` found two false-rejection cases. Both retain the original
attempt/process ownership requirement:

1. Existing allowed coverage versions can emit a bare PID filename component;
   newer versions emit `pid<PID>`. The existing success regression now checks
   both plus the installed library's real suffix. RED: one failed/two passed;
   after correction the then-current module had 20 passing tests.
2. A Windows venv launcher PID can differ from the application interpreter PID.
   Coverage-enabled launches now exclusively create an attempt-private marker
   from the actual interpreter before executing the original CLI via runpy.
   Shutdown requires the exact attempt identity, positive integer interpreter
   PID and nonempty data for that PID. Missing/mismatched identity and only
   descendant data fail. Noncoverage keeps python -m; signals and waits remain
   unchanged. Marker files are outside coverage's raw-file namespace.

Second correction RED: five failures from missing/wrong identity and
launcher/interpreter mismatch; GREEN: 26 tests passed. A real isolated macOS
healthz smoke passed both tests in 16.382 seconds with marker identity, graceful
flush and 820 nonempty source files after combine. Windows venv end-to-end is
still unverified; simulated PID separation is not claimed as native execution.
Evidence: `tmp/test-plan-execution/native/windows-launcher-fix.md` and
`tmp/test-plan-execution/native/venv-launcher-smoke/`.
