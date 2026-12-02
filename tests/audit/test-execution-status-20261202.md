# Test simplification execution status — 2026-12-02

## Acceptance status: not passed

The approved constraints remain unchanged: original workers, all functional
OS/Python matrices retained, 20 minutes by default and only the documented
30-minute exceptions. Actual execution excludes installation and queue time.
Diagnostic runs do not qualify as final acceptance.

## Checklist

- [x] Full static initial scoring, with deeper semantic review of candidates.
- [x] Latest collection reconciled after batch 2: 20,497 active Unit/Integration nodes.
- [x] 20,559 historical score rows retain 58 removals and four superseded parameter forms.
- [x] 144,637 historical JUnit records linked without invented missing times.
- [x] Pure duplicate removal preserves nominated successor assertions.
- [x] Coverage producer identity and app-process flush regressions verified.
- [x] Initial scoring pushed at `5003a7806`; reviewed fixes continue in later commits.
- [ ] Complete original-platform coverage reference and required-line maps.
- [ ] All matrices meet their approved actual execution budgets.
- [ ] Two nightly and one release-form Full Tests pass at one final SHA.
- [ ] Final whole-branch independent review and acceptance report.

## Current measured diagnostic times

Source: Full Tests selected diagnostic run 46824014249, SHA
`b32214911844c63ac01045ed3f18f6075c8fb60d`; original workers.
These precede the latest small reductions and integrity fixes. Times come
from complete summary.json files, including collection and verification.

| Matrix | Actual execution | Budget | Result |
|---|---:|---:|---|
| Unit Ubuntu Python 3.11 | 44:01.443 | 30:00 | Over budget |
| Unit Ubuntu Python 3.13 | 70:00.870 | 30:00 | Over budget |
| Unit macOS Python 3.11 | 59:04.298 | 30:00 | Over budget |
| Unit Windows Python 3.11 | 100:53.448 | 30:00 | Functional failure and over budget |
| Integration Ubuntu Python 3.11 | 19:07.590 | 30:00 | Within diagnostic budget |
| Integration Ubuntu Python 3.13 | 26:11.539 | 30:00 | Within diagnostic budget |
| Integration macOS Python 3.11 | 18:02.865 | 20:00 | Within diagnostic budget |
| Integration Windows Python 3.11 | 34:48.312 | 30:00 | Over budget |

All four Contract matrices completed in 15.857–38.900 seconds. Frontend and
E2E were not executed by this selected diagnostic. Their final-SHA acceptance
is missing, not inferred from historical runs. The cancelled full Windows
reference has no complete coverage/JUnit/summary and is not a valid reference.

## Completed changes and limits

- MCP test preparation avoids resolving unrelated imported module paths;
  55 direct consumers passed. Same-profile 13-case wall time fell from
  28.77 to 24.39 seconds. This is not a complete matrix comparison.
- Hub duplicate minimal-body assertion removed; existing no-limit test
  carries the identical input and assertion. No material speedup claimed.
- Redundant inactive-runtime False parameter removed; retained True reaches
  the same real staging assertions before adding its own scenario. A negative
  injection proves that assertion can fail. Local four-to-three case wall
  time fell from 96.59 to 77.88 seconds; complete file passed 101 cases with
  two pre-existing platform skips.
- Coverage checks reject invalid producer identity/outcome and missing
  per-attempt app-parent output. Matrix integration HTML is rendered once.
- Existing isolated native reader subprocess now contributes its real lock
  path to coverage; it retains process isolation and behavior assertions.

Combined integrity and route checks: 150 passed, two existing skips, 31.85 seconds.
Applicable pre-commit hooks passed. These are local checks, not native
Windows/Linux verification or Full Tests acceptance.

## Outstanding evidence

The current safe reductions do not establish sufficient savings for the
remaining 14–40 minute Unit deficits. Reviewed plugin install/recovery,
channel, CLI and reload boundaries are necessary and cannot be deleted merely
to meet a numerical budget. No worker, timeout, skip, coverage threshold or
production-code relaxation is applied.

Native policy remains explicitly unvalidated. Windows Integration capability
coverage now includes the identified candidate file (native replay pending); Windows Unit still needs
complete evidence. The conditional complement-reference proposal in the native
audit cannot be used until the initial selected trace actually completes.
See the linked score/matrix/native/slow-test audit files in this directory for
precise evidence and limitations. This status is a checkpoint, not a claim
that the execution plan has completed.

Independent interim review found two coverage identity false-rejection cases.
They were corrected in 6e50dc588 and 23ef473d2 with RED-to-GREEN evidence and
a real isolated macOS service smoke. Windows venv end-to-end remains pending.
Review and disposition: https://alidocs.dingtalk.com/i/nodes/YQBnd5ExVEjea40qCaXQlalnJyeZqMmz

The final collection has 20,553 active nodes. 119 active nodes lack matched
historical JUnit timing; missing is not reported as zero. The additional
portability route fixture reduction retains all seven nodes and measured
10.65 to 9.16 seconds locally; it does not establish a matrix-level saving.

## Second slimming batch

After the 20,553-node initial inventory, 56 proven duplicate nodes were removed:
25 portability parameters, 10 skill registry/store cases, 20 weak HTTP probes,
and one redundant plain-JSON fetch test. Exact retained owners and migrated
assertions are recorded in test-reduction-batch2-20261202.json and its Markdown
audit. No skip, worker, timeout, product or coverage-threshold change.

Windows selected diagnostic completed: 6053.448 seconds actual execution, three
failures in segment-1 (SDK lifecycle signal file PermissionError and two matrix
runner regressions involving generated test collection/worker ownership).
Complete artifacts are now available; this is a failed diagnostic, never a
passed native reference or acceptance run. Failure analysis is tracked
separately from duplicate pruning so failures are not deleted as optimization.

After batch 2, the final active inventory is 20,497; 118 active nodes have no matched historical timing. All 56 new removals have reviewed scores and active successor identities.
