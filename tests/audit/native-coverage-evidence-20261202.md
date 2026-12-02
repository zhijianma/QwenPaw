# Native coverage evidence audit — 2026-12-02

## Scope and status

Read-only product/policy audit. Reference run `46806739945`, SHA
`939b0fc696dc6d2bf6a958735a1b13ec515a6ba7`; selected original-worker run
`46824014249`, SHA `b32214911844c63ac01045ed3f18f6075c8fb60d`.
`git diff 939b0fc69 b32214911 -- src` is empty. This report does not validate
the native policy or authorize changing `native_reference_validated`.

Checklist:

- [x] Compare available full Integration native reference with selected coverage.
- [x] Filter recorded lines through executable statement analysis.
- [x] Identify a concrete Windows native coverage omission and its test.
- [ ] Obtain completed selected Unit native artifacts.
- [ ] Obtain complete Windows Unit reference evidence (current run was cancelled).
- [ ] Review same-line native semantics and Python 3.11 paths exhaustively.
- [ ] Record and validate complete per-profile `required_native_lines` maps.

## Method and reproducible evidence

CoverageData keys are normalized by replacing backslashes and retaining the
`src/qwenpaw/` suffix. Execution sets are intersected with
`Coverage(data_file=None).analysis2(absolute_source_path)` statements, minus
excluded lines. This avoids both multiline raw trace noise and the known error
of asking analysis2 to match relative data keys against absolute filenames.
The interpreter is the workspace qwenpaw-qoder Python environment. Interpreter
source maps from native jobs remain preferable for final validation; local
statement filtering is audit evidence, not a replacement for those maps.

Machine-readable comparisons are in
`tmp/test-plan-execution/native/integration-{macos,windows}-comparison.json`.
Each contains reference-minus-candidate, candidate-minus-reference,
native-reference-minus-Ubuntu3.11-reference, and the portion of that native-only
set absent from the candidate. General coverage is intentionally removed from
native collection, so the large overall difference alone is not a failure.

| Integration profile | Reference minus selected | Native minus Ubuntu3.11 | Native-only absent from selected |
| --- | ---: | ---: | ---: |
| macOS / 3.11 | 13,382 lines / 335 files | 40 / 10 | 18 / 6 |
| Windows / 3.11 | 14,142 lines / 350 files | 468 / 45 | 85 / 18 |

These are separate per-tier diagnostic comparisons. Final native line retention
is evaluated over the same OS across tiers, with the actual owning source
recorded in the required map. Linux cannot substitute for macOS/Windows.
Public-boundary behavior tests still run in their original tier; coverage
ownership does not require every tier to independently retain the same line.
Additional `integration-{macos,windows}-also-missing-general313.json` files
show which native-only missing lines also have no execution in the selected
Ubuntu3.13 Integration artifact. The macOS contention lines are covered by
Ubuntu3.13 but remain a macOS obligation. Many generic exception/reasoning lines
are absent even from that representative Integration source; a generic label
alone therefore does not establish aggregate coverage preservation.

## Confirmed semantic omissions

### Windows capability endpoint

Selected Windows Integration lacks `src/qwenpaw/app/routers/config.py`
lines **1501, 1503, 1504, 1505**, and
`src/qwenpaw/sandbox/windows_unelevated_sandbox.py` line **2808**.
The router explicitly branches on `sys.platform == "win32"`, creates
`DenyPathsProtection`, reads its status, and responds with the supported native
capability. This is concrete native Integration source loss, not a generic
race; final OS-wide loss still depends on the completed Windows Unit candidate.

Existing ownership:
`tests/integration/test_contract_batch_config.py::test_deny_paths_protection_reports_platform_capability`
(line 832). It makes an actual HTTP request and checks `platform_supported`
against the real test platform. The file is outside the current selected 37
Integration files. Include this existing file in Windows native collection,
rerun, and require the five lines above unless the completed Windows Unit
candidate proves another retained native owner. No new test implementation is needed.
The test proves platform capability reporting, not successful ACL enforcement;
do not inflate its claimed contract.

### macOS lock contention

Selected macOS Integration lacks
`src/qwenpaw/plugins/dependency_maintenance.py` lines
**395, 396, 401, 423, 424, 425, 430** from the complete native reference.
These are the native lock-error classification and contention admission/wait
path. `_try_lock` uses `fcntl.flock` on POSIX and `msvcrt.locking` on Windows.
They must be reviewed as platform-relevant even though the exception/wait lines
are shared source text. The Windows selected artifact retains those lines;
that does not prove macOS behavior. Follow-up same-OS audit finds complete
macOS Unit reference coverage for **395, 396, 401, 423, 425, 430**, but not
**424**; selected macOS Contract covers none of these seven. Completed selected
macOS Unit coverage is still pending. If it retains those lines, record Unit
as their source rather than requiring duplicate Integration collection.
No direct Integration test source reference
to `file_lock` or `dependency_maintenance` was found, so ownership is currently
indirect and unproven. Retain the obligation pending an owner/replay; do not
discard these seven lines as generic timing noise.

The remaining macOS absent lines are task tracking, title generation, config
watching, token use, and retry-stream exception/cancellation paths. Windows
also has generic model/reasoning/runtime exception-path differences. Source
inspection supports a generic semantic classification for many of them, but
does **not** establish nondeterminism as their cause. Repeated same-scope runs
or test-context attribution would be needed to make that claim.

## Required-map recommendation

Use a reviewed semantic map, not `native minus Linux` alone and not the entire
native trace blindly. Three categories are necessary:

1. Native branches and platform-only modules, including the confirmed Windows
   endpoint lines above and platform-specific sandbox/process/terminal paths.
2. Shared lines that exercise native filesystem, permission, credential,
   process, lock, path, and subprocess flush contracts. Their execution on Linux
   cannot discharge native obligations. Include the macOS contention lines above.
3. Verified interpreter-specific 3.11 behavior. The existing
   `unit-ubuntu311-vs-unit-ubuntu313-analyzed.json` is a review queue, not proof
   every differing line is interpreter-specific.

Record per required entry the source hash, native reference run/SHA/artifact,
owning test and external boundary, and selected coverage evidence. Require the
map against each native source before combining coverage. Add observed native
same-line obligations even if they do not appear in the set difference.

The existing macOS Unit comparison has 116 native-only executable lines in 19
files, including 54 in `hub/process_isolation.py` plus terminal, process and
sandbox boundary code. It is not sound to replace this queue with only explicit
`sys.platform` branches; native syscall semantics are part of the contract.

## Exact remaining reference evidence

The cancelled two-hour Windows Unit reference has no complete coverage data.
Partial node traces and logs cannot establish a reference. Unit coverage on
Ubuntu3.13 in baseline `1395cb4f` also cannot serve as Windows reference.

Minimum defensible alternative to another unbounded all-Unit traced run:
first finish a source/test semantic inventory of all Windows obligations,
including imported platform-sensitive code and native shared-line behavior;
then run **the complete identified native obligation test set** on real Windows
at the fixed reference source, original worker=1, with ctrace, collected node
manifest, successful test results, flushed coverage, normalized paths and
native executable-line/source-hash maps. Compare the candidate against that
explicit reference scope. Merely running the current selected 238 files and
calling that a complete reference would be circular unless omitted tests have
already been proved generic. If that proof cannot be completed, retain the
original native collection scope and report the performance gap, as the
approved standard requires. A complete all-Unit reference split into audited
nonoverlapping chunks is another option, but requires explicit provenance and
must not be presented as a normal matrix-budget result.

Contract candidate artifacts were not located as complete separate reference
coverage in the inspected reference directory. Complete same-platform reference
and candidate source data, or a documented equivalent already-collected
reference, are still needed for both native Contract profiles.

Finally, finish selected Unit evidence, resolve confirmed Integration omissions,
validate required maps and each subprocess source, then run the standard's
two nightly plus one release Full Tests on one final SHA. Selected diagnostic
runs, including this comparison, are not final acceptance evidence.

## Focused gate audit supplement

Read-only current working-tree audit at HEAD
`491d73f2c13d450127c6610e712bff2b7afbbaa5`; inspected runner/workflow/fixture
files were clean. This is scoped self-review input, not a complete PR verdict.

Confirmed limitation 1: `validate_coverage_sources` reads only `.coverage`.
The workflow uploads summary/integrity metadata but does not validate SHA,
OS, Python, tier or source ownership against it. Probe
`tmp/test-plan-execution/native/source-identity-proof/result.json` copies one
real macOS Contract database into both native OS source directories, supplies
wrong-SHA/Ubuntu3.13/unit/failure summaries, omits integrity metadata, and is
accepted. Same-run artifact downloading reduces accidental cross-run mixing;
this does not establish wrong provenance in the current run. It establishes
that the promised source-identity check is absent even after enabling policy.

Follow-up fix (working tree, not yet committed): formal coverage reporting now
calls `validate_coverage_metadata` before reading databases. It requires the
expected SHA/tier/OS/Python minor, schema and successful enforced outcomes;
backend sources additionally require nonempty partition integrity, and E2E
requires its exact selection. E2E stages its timer summary alongside the raw
database before upload. Identical line data from distinct native OS sources
remains legal; identity is checked against metadata, not inferred from hashes.
The new regression cases failed before implementation and pass afterward.

Confirmed limitation 2: Integration `app_server` is module-scoped, and its
shutdown helper returns normally after graceful timeout followed by terminate
and kill. It checks neither that subprocess's coverage output nor successful
flush. An isolated AST probe executing the actual helper with timed-out process
responses confirms this (`forced-shutdown-proof.json`). Other modules can
still supply a nonempty database, so combined nonempty coverage and required
line checks do not establish that every subprocess flushed. This is an
existing fixture-path limitation, not evidence that this run lost a process.

Excluded hypotheses: `run_segments` retains every nonzero segment return code;
the summary requires all expected job results, including coverage-report, to
equal success and correctly accounts for nightly/release E2E selection.
No test-failure masking through those aggregators was found.

## Completed macOS candidate follow-up

The selected macOS Unit artifact for `b32214911` is now available. It retains
lock lines **395, 396, 401, 423, 425, 430**, confirming Unit as a possible
same-OS required-map owner. Line **424** remains absent from all three selected
macOS tiers. It rechecks admission while a reader waits for the native lock;
the caller supplies `reader_site=root` while acquiring `_admission_gate(root)`.

For the OS-wide comparison, union full macOS Unit+Integration references,
subtract the corresponding Ubuntu3.11 reference union, then subtract selected
macOS Unit+Integration+Contract coverage. The result is **14 lines in 8 files**,
saved as `tmp/test-plan-execution/native/macos-cross-tier-native-missing.json`:

| Source suffix under src/qwenpaw | Remaining lines |
| --- | --- |
| plugins/dependency_maintenance.py | 424 |
| app/agent_config_watcher.py | 189 |
| app/workspace/workspace.py | 655, 656, 657 |
| app/chats/title_generator.py | 205 |
| app/driver_config_watcher.py | 87, 95, 96, 97 |
| plugins/execution/process.py | 1002 |
| app/chats/transcript.py | 233, 2371 |
| app/channels/isolated_proxy.py | 1631 |

This queue still requires behavioral attribution; set uniqueness is not proof
of platform specificity. The earlier per-tier counts remain diagnostic history
and must not be mistaken for the final same-OS gap.

## Semantic disposition of the remaining macOS queue

None of the 14 lines is itself a Darwin-only conditional. The required
distinction is its behavior, not which OS happened to record it in one run.
The Ubuntu3.13 full Unit+Integration reference union records the following
generic lines: workspace 655–657 (settlement exception precedence), title
generator 205 (generic exception handler), transcript 233 (idempotency
conflict) and 2371 (already-settled/missing turn). They belong to representative
general coverage. Mac selected JUnit retains successful tests in the response
completion, transcript recorder/catalog, and title-generator modules, including
`test_write_failure_is_visible_without_false_terminal_state[False/True]` and
`test_failed_turn_write_releases_handle`. Their native coverage duplication is
not required merely because the earlier Mac reference recorded them.

The remaining generic queue is agent_config_watcher 189 (parse exception),
driver_config_watcher 87/95–97 (poll dispatch, snapshot comparison/no-change
return), execution/process 1002 (already populated asyncio returncode), and
isolated_proxy 1631 (`asyncio.shield` around an existing task). These are generic
exception/scheduling/state branches rather than unique macOS syscall branches.
They are also **absent from the inspected Ubuntu3.13 Unit+Integration reference
union**, so their general line-preservation attribution remains unresolved
pending representative candidate/E2E evidence. This is not proof of random
execution and not a reason to manufacture a macOS-specific line obligation.
Native process lifetime and filesystem contracts still require their separate
real-OS tests; excluding a pure state branch from the native map does not remove
those tests or contracts.

Lock 424 is different: it checks admission while waiting on a real OS lock.
There is now exact native behavioral ownership:
`tests/unit/plugins/test_install_lock.py::test_reader_admission_waits_for_publication[success/repair/maintenance]`.
All three nodes passed in selected Mac Unit segment-0. The test holds the
admission gate in the parent, starts a real isolated Python child, waits for
an observed failed lock acquisition (`blocked`), then checks publication,
repair or maintenance outcomes and reader cleanup. It exercises the real
flock/admission path, not a simulated Linux platform.

However, the child is a `python -I -c` script loading the module directly and
does not explicitly start coverage. The Unit parent database therefore cannot
serve as the line-424 owner even though the behavioral test is present. Reuse
this existing subprocess test with explicit child coverage startup/flush and
combination for a native reference/candidate replay. Do not add a duplicate
behavior test or declare coverage equivalence from the parent database.
The three exact JUnit records are preserved in
`tmp/test-plan-execution/native/macos-reader-admission-behavior-evidence.json`.

### Reviewed native core map proposal

`tmp/test-plan-execution/native/macos-required-native-lines-reviewed-core.json`
contains **201 valid reference-executed lines**, as `source -> line array`,
covering the reviewed native core below. Of these, only lock line 424 is absent
from the same-OS selected union:

- `MacOSSeatbeltIsolator` and its platform selector: real Seatbelt launch/probe.
- `PosixPty`: native PTY creation, read/write, sizing and lifecycle.
- Dependency `_existing_path`, lock open/acquire and `file_lock`: Darwin
  descriptor path resolution, flock and admission/wait semantics.
- `_macos_boundary` and its runtime selector: native libsandbox check.
- `_probe_macos_seatbelt`: host sandbox-exec capability detection.

Each map entry intersects the inspected AST scope with valid executable lines
and full Mac reference execution. This is a reviewed **core lower bound**, not
an assertion that the entire native inventory is exhausted; additional path,
permission, credential and process contracts selected by the existing policy
still need their source ownership review. The map intentionally retains 424
as a blocking coverage gap rather than silently dropping it. Generic uncovered
queue items above are tracked separately from native requirements.

### Native reader subprocess collection fix and local proof

The existing three-parameter reader-admission test now starts coverage in its
isolated child only when `COVERAGE_FILE` is explicitly set. It uses a unique
data suffix and absolute source root, inherits `COVERAGE_CORE`, and registers
stop/save for normal interpreter exit (including handled or unhandled Python
exceptions). The `-I` launch, real lock contention, assertions, workers and
timeouts are unchanged. The noncoverage branch imports no coverage package.

Actual local macOS ctrace RED: the three tests passed in 1.03 seconds, but
CoverageData assertion for line 424 failed. GREEN: the same tests passed in
1.76 seconds, the parent combined database contains 424, measured paths are
absolute and the child parallel data files have been combined. The observed
0.73-second increase is one local sample across three cases, not a stable
performance benchmark. Machine evidence is in
`tmp/test-plan-execution/native/reader-coverage-regression.json`.
This closes the local collection defect; the final CI native-source evidence
must still be collected on the final SHA before enabling policy validation.

## Ubuntu3.13 candidate and incremental Windows reference plan

The newly available directory is
`tmp/test-selected-original-workers/test-performance-unit-ubuntu-latest-py3.13`.
Its coverage, unioned with selected Ubuntu3.13 Integration and Contract,
retains the generic workspace 655–657, driver-config watcher 87/95–97,
transcript 233/2371 and isolated-proxy 1631 lines. These now have actual
representative candidate ownership. Agent-config watcher 189, title-generator
205 and process 1002 remain absent from that candidate union. In particular,
title 205 was present in the old representative reference but is not present
in this candidate union; the report must not substitute the old reference for
current candidate evidence. E2E/general ownership remains to be checked.
Details: `tmp/test-plan-execution/native/macos-gap-vs-ubuntu313-candidate.json`.

### Windows Integration file inclusion evidence

`test_contract_batch_config.py` is listed in selected Windows Integration
**segment-1**, the untraced segment. Its
`test_deny_paths_protection_reports_platform_capability` JUnit testcase passed
in 0.005 seconds. Therefore this is an existing, executed real-HTTP native
capability test whose source currently lacks collection, not a missing test.
Moving its whole file into the traced file set preserves test assertions and
the functional matrix while collecting config.py 1501/1503–1505 and sandbox
status 2808. Whole-file movement is required by the current fixture-preserving
partition mechanism. Windows Unit may additionally own some lines once its
artifact arrives; the complete same-OS union must be checked before declaring
an OS-wide loss or mandating duplicate ownership.

### Conditional incremental Windows Unit reference plan

**Current evidence status: Windows selected is still in progress. No complete
Windows Unit summary, JUnit or raw coverage artifact is available in the
inspected local directories, including no reusable segment-0 raw evidence.**
The 238 files below are configuration candidates, not a successfully collected
trace. The 564-file-only supplement is conditional on subsequently obtaining
successful, complete raw evidence for those 238 files. That condition is not
currently met.

There are **802 Unit test files** in the complete Windows reference collection.
The configured Windows native collection set contains **238**, all within that universe;
the complement has **564**. Concrete manifests are saved under this audit's
temporary directory as `windows-unit-reference-universe-files.txt` and
`windows-unit-reference-complement-files.txt`. They are planning inputs only:
the old reference has 18,749 nodes, whereas available candidate full collections
have 18,785 (45 added, 9 removed), so node completeness must be re-established
on Windows at the chosen reference SHA rather than borrowed from another OS.

If the missing native trace becomes available, the incremental plan is:

1. Wait for successful Windows selected execution at `b32214911`, including
   full collection, traced segment node list, summary, runtime and nonempty
   coverage. If it fails or remains incomplete, its success obligation is not
   satisfied and this reuse shortcut cannot declare a completed reference.
2. Fix the **reference** source/test SHA to `b32214911`; use its Windows full
   collection to reconstruct the exact 802-file universe and traced 238-file
   set. Verify the manifest complement against those artifacts before running.
3. On Windows/Python3.11 with worker=1 and ctrace, trace **only the complement**,
   using the existing diagnostic runner without `--policy`. Supply whole files
   explicitly; do not exclude files based on whether the current native policy
   predicts them to matter. Files may be split into sequential disjoint batches
   to save complete evidence without another all-or-nothing two-hour run.
   Each batch must retain its own collection, JUnit, runtime, summary, coverage
   and source hashes; no new workers, core or production timing exemption.
4. Union successful selected traced nodes plus successful complement nodes;
   require exact equality with the fixed reference Windows collection, no
   duplicates, and complete flushed coverage for each source. Merge **all 802
   files' coverage** into the reference union. No reuse of cancelled-run logs
   as coverage and no reconstruction from Linux data.
5. Compare the native candidate against that complete reference and assign
   generic lines to the representative only with semantic and coverage evidence.
   Final-SHA tests include the reader-child collection fix; record those test
   differences and require unchanged product source hashes for comparisons.
   The finished reference is diagnostic evidence, never a successful production
   matrix timing or one of the required final Full Tests runs.

For a single complement batch, PowerShell can use the existing runner directly:

```powershell
$referenceFiles = Get-Content tmp/test-plan-execution/native/windows-unit-reference-complement-files.txt
python -m scripts.ci_test_matrix --tier unit --os windows-latest --core ctrace --workers 1 --diagnostic --output artifacts/native-reference-complement @referenceFiles
```

Using only the configured 238-file set as a reference would be circular.
If that set later completes successfully with raw coverage, its union with an
exhaustively collected 564-file complement would not be circular: **every
collected Unit file would be traced irrespective of the proposed native
selection**. Only then could those 238 files be reused without retracing.
Until then, all 802 files remain within the reference evidence obligation;
no completed native trace can currently be credited. Smaller complements
require a separately reviewed proof of each omitted native obligation; that
proof does not yet exist. Batching reduces loss from cancellation but does not
guarantee a runtime bound.

## Candidate policy correction after evidence review

The Windows Integration profile now includes the existing
`tests/integration/test_contract_batch_config.py` in its traced file partition,
with the capability node and missing native lines recorded in coverage_evidence.
This moves collection ownership only; it does not add, remove, skip or repeat
functional tests. Candidate structural validation passes. Normal policy loading
still rejects `native_reference_validated=false`; no validated flag or native
line-completeness claim is introduced. Native replay remains necessary.
