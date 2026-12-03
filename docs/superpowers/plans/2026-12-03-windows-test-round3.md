# Windows test round 3 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking. User requires single-agent execution.

**Goal:** Repair test-owned fork cleanup, establish valid native coverage evidence, and reduce actual matrix time toward a strict 1800-second ceiling without changing workers or removing core contracts.
**Architecture:** Keep production behavior fixed. Improve existing test setup and explicit CI evidence; preserve functional execution on every OS/Python. Unproven native coverage remains fail-closed.
**Tech Stack:** pytest, coverage.py, GitHub Actions, Python, existing integration mock server.
**Spec:** docs/superpowers/specs/2026-12-03-windows-test-round3-design.md (approved 2026-12-03).

## Global Constraints
- Original workers and matrices unchanged; no new skip/xfail, no weakened coverage thresholds, no timeout above 1800 seconds for actual execution.
- Real lifecycle, ownership, recovery and external-boundary evidence retained. No production algorithm changes or mutable fixture sharing.
- Use qwenpaw-qoder environment, stay in this workspace; no npm run build locally.
- Existing approval covers execution; no second approval for restating the approved design. No subagents.

## Review Focus
- Parent marker must not propagate into child prompts and recreate recursive spawn (Task 1).
- Failure before task identity acquisition must not hide the original error or stop unrelated work (Task 1).
- Cancellation response is not proof of drained task/child owners (Task 1).
- Native source identity and native-only shared-line semantics must survive coverage trimming (Task 3).
- Combined naming scenarios must not overwrite driver state or lose an input assertion (Task 4).

### Task 1: Bound fork test work and verify cleanup
**Files:** tests/integration/test_fork_project_paths.py; existing tests/unit/test_integration_timeout_config.py only if fixture regression needs extension.
**Interfaces:** Existing MockLLMHandler.force_tool_call_user_marker; POST /api/console/chat/task, GET /api/console/chat/task/{task_id}, POST /api/console/chat/stop?chat_id=...; existing coverage _shutdown_app remains unchanged.
- [ ] Strengthen existing spawn test to require finished with actual fork success evidence; run original ungated setup and record failure before fixing.
- [ ] Use a parent-only marker, reset mock fields reliably, and explicitly stop/drain this scenario's work on failure. Inspect actual task/fork response schema before asserting outcome. Do not accept running as success.
- [ ] Run the six-node module with subprocess coverage and original cleanup limits; run existing cleanup integrity unit tests. Expected: all pass, no forced app shutdown or missing parent data.
- [ ] Inject failure after submission in a temporary probe and verify the same module-owned process exits gracefully; remove probe after evidence capture.
- [ ] Review diff and commit verified test-only fix. Windows verification remains required in Task 5.

### Task 2: Apply the approved universal execution budget
**Files:** scripts/ci_test_matrix.py; .github/ci/test-execution-policy.json; .github/workflows/full-tests-nightly.yml; .github/workflows/_e2e-job.yml; tests/unit/scripts/test_ci_test_matrix.py.
**Interfaces:** budget_seconds=1800, unchanged timer interval and worker profiles.
- [ ] Update existing policy acceptance test to require the approved 1800 default; observe failure with current 1200-only validator.
- [ ] Change default/profile/workflow execution budgets consistently to 1800, preserving budget failure behavior and coverage guards. Do not change app fixture waits or command-specific waits.
- [ ] Run tests/unit/scripts/test_ci_test_matrix.py and inspect all relevant budget call sites. Expected: 1800 accepted, 1801 actual seconds fails, diagnostic failure remains failure, workers unchanged.
- [ ] Commit after applicable checks.

### Task 3: Obtain evidence and resolve the native gate
**Files:** .github/ci/test-execution-policy.json; evidence under tests/audit and tmp/test-round3-20261203; scripts/ci_test_matrix.py only for demonstrated evidence-validation defects with existing regression tests first.
**Interfaces:** per-profile required_native_lines maps validated against exact coverage source, source hash, reference and candidate provenance.
- [ ] Inventory existing local/raw artifacts and map missing Windows reference, macOS candidate, contract reference and executable-source evidence.
- [ ] Obtain missing native evidence on the exact source with original workers, preserving complete node manifests; no candidate-only circular reference. Use existing reference workflow when sufficient; any targeted diagnostic configuration must retain clear reference scope and SHA.
- [ ] Verify capability and lock contention obligations plus shared-line native semantics. Assign every obligation to its actual tier/source.
- [ ] Populate required maps and only trim demonstrably generic collection. All functional nodes remain. Enable validated only after reference/candidate evidence passes; otherwise record exact unresolved gap and continue independent work.
- [ ] Extend existing negative coverage checks only for genuine uncovered validation behavior. Expected: missing/wrong/empty/forced evidence rejected, valid identity and lines accepted.

### Task 4: Measured test preparation reduction
**Files:** tests/unit/plugins/test_manifest_dependencies.py; tests/unit/drivers/handlers/test_mcp_tool_name_sanitize.py; tests/audit score and removal ledgers; temporary diagnostics under tmp/test-round3-20261203.
**Interfaces:** existing node IDs mapped to retained input/assertion owners; no production dependency scan mocks.
- [ ] Delete only the confirmed sdk=False duplicate of test_both_constraints_apply_when_same_package_is_declared_twice, preserving True's complete input/assertions; record Windows 0.072-second baseline, not promised savings.
- [ ] Profile top Windows files on matched runner/dependency/core/node settings, alternating none/ctrace at least three rounds for targeted samples. Capture setup/call/teardown and subprocess costs separately.
- [ ] Test whether the nine MCP namespace cases can retain all assertions and independent driver cleanup while reducing unrelated host preparation. Reject consolidation if boundary isolation changes. Use existing tests, not duplicate implementation tests.
- [ ] Apply only demonstrated unrelated preparation reductions; run full affected files and negative tripwires. Expected: retained contracts pass and measured reduction is positive; no speculative production changes.
- [ ] Update reviewed scores, precise owners, measured vs estimated timing and commit.

### Task 5: Review, native verification and final acceptance
**Files:** docs/superpowers/reviews; tests/audit status and timing evidence; no additional production changes.
- [ ] Perform paw-code-review on exact local delivery SHA; self-review explicitly because user forbids subagents. Resolve material findings and applicable pre-commit checks.
- [ ] Push authorized branch and run native validation for changed fixtures/evidence first; preserve original workers. Expected: Windows fork module exits normally and coverage flush is complete.
- [ ] When evidence is valid, run same-SHA formal Full Tests twice nightly and once release. Every matrix must pass tests, integrity and actual <=1800 seconds independently; do not average away failures.
- [ ] If required native runner/evidence is unavailable or performance remains over budget, report exact blocker/remaining gap. Never mark acceptance complete or flip validation without proof.
- [ ] Archive formal analysis/review reports via DingTalk, retain local copies, report exact commits/run links and checklist status.

## Self-review
Spec A→Tasks3/4; B→Task1; C→Task3; D→Task4; E→Tasks2/5. Coverage gate must be resolved before formal acceptance, but does not block cleanup/budget/test reductions. Reference gathering can be slow; no shortening it by silently omitting obligations. Production optimization stays a separate design if measured necessary.
