# Test reduction audit (2026-12-02)

Baseline: `decec5e6f3191879c003c9022777b444ed207e1f`.

The integration CSV records all 334 candidates in the approved plan:
3 duplicates removed, 110 strengthened, and 221 retained because equivalent
HTTP inputs, state or gate tiers have not been established. Original scores
are heuristic triage scores, not authorization to delete tests.

The TSV records 38 duplicate Python declarations and 10 frontend cases that
only exercised copied implementations. Its timings are the original local
measurements, not CI predictions. Two additional existing tests now exercise
naive datetimes and complete stream consumption, respectively.

Retaining a candidate does not certify that its existing assertions are
adequate. In particular, local TestClient coverage cannot replace a complete
HTTP server, and unit coverage cannot replace routing and authentication.
Plugin-owned suites, production code and workflow gates are unchanged.

Local verification:

- Changed integration batches: 316 passed in 51.97s.
- Changed unit files and their retained counterparts: 935 passed in 3.33s.
- Real search panel tests: 16 passed; Vitest elapsed 13.46s.
- Backend collection: 20,536 tests; no collection errors.

Acceptance uses each OS/Python job's actual test steps, excluding queue,
dependency installation and builds. Local results do not establish the
20-minute CI target. The Full Tests workflow is the cross-platform gate.
