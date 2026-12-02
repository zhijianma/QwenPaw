# 第二批测试精简执行记录

Baseline: `4bdfe6513e30f9821957f922facc0eed4fd8093e`.
用户确认全量静态初评后要求开始精简。以下56项均有具体行为承接；分数未被用作自动删除规则。worker、生产代码、超时、skip和覆盖门禁未改变。全部输入/断言映射见同目录JSON。


# Batch 2 catalog test simplification

Baseline: 4bdfe6513e30f9821957f922facc0eed4fd8093e.

- [x] Inspect input, fixture and production response decoding.
- [x] Identify exact behavior successor before deletion.
- [x] Run original catalog test files.
- [x] Delete redundant plaintext response smoke only.
- [x] Run both affected catalog files and verify retained oracle negatively.

Candidate: tests/unit/plugins/test_download_catalog_helpers.py::test_fetch_json_passes_plain_json_through_untouched.
Successor: same file::test_fetch_json_declares_json_accept_and_gzip_encoding.
Both pass a plain JSON object containing a string key and boolean true through
_FakeResponse with empty response headers, then call the real _fetch_json and
assert the exact decoded object. Header test additionally verifies outbound
URL, Accept, Accept-Encoding and timeout. There is no response-decode dependence
on URL or key spelling; gzip branch and JSON parsing are the same, with no
per-function fixtures beyond identical global isolation. The response-only
case adds no boundary, failure mode or state assertion. Keep gzip header/sniff,
malformed JSON and transport failure cases. Do not remove semantic-version,
locale fallback or malformed catalog cases merely for low static scores.
Reviewed score for redundant standalone case: 20+10+0+15+0 = 45/100.
This is small maintenance simplification; no material matrix saving assumed.

Results: before93passed0.34s; after92passed0.40s. No measured speedup.
Temporary catalog_negative pytest plugin returned {"ok":false} from the
response; nominated retained node failed exact decoded-object assertion.
No product mutation or permanent plugin load. Normal after XML has zero
failures/errors/skips. The whole response/header/gzip/error boundary remains.


# Batch 2 portability slimming

## Checklist

- [x] Read all three requested files and the actual schedule parser paths.
- [x] Baseline three files: 345 passed in 2.34 seconds.
- [x] Record exact duplicate candidates and stronger existing successors.
- [x] Remove only proven duplicate parameter instances, retain other inputs.
- [x] Preserve surviving parameter nodeids explicitly where indices shift.
- [x] Negative mutation of helper outputs proves retained public tests fail.
- [x] Run complete three files, formatting checks, and collection mapping.

## Approved-plan candidate evidence (before edits)

`test_qoder_schedules_mapping.py` invokes real temporary-store discovery and
also repeats scalar helper inputs. The public mapper calls the identical
helper with the identical unmodified input. Its exact cron/ISO result or
specific invalid reason requires the same helper result and additionally
checks schedule type, source count, retained record count, cron/run_at,
review reasons and fidelity. No mock replaces this boundary.

- `test_wall_clock_parsing`: remove exact inputs `09:05`, `00:00`, `23:59`
  carried by `test_exact_frequencies_map_to_cron[daily-0905/daily-midnight/
  daily-late]`. Remove `9:05`, `09:60`, `09:05:00`, empty string, 17 x's,
  and None carried by corresponding `test_invalid_daily_time_is_rejected`
  instances. In the real mapper only `_wall_clock(...) is None` yields that
  precise invalid reason. Keep padded text, 24:00, integer5 and list09:05:
  their exact inputs are not in the public table.
- `test_weekday_normalization`: remove [3,1,1] carried by weekly-dedup-sorted;
  remove [7],[-1],[],"mon",None,[1,"a"],[1.5] carried by exact matching
  `test_invalid_weekly_parts_are_rejected` inputs. The real mapper only the
  helper's None result yields invalid_weekdays; valid normalized indices
  are rendered as exact named weekday cron fields. Keep both endpoints,
  multi-day list, integral-float coercion, eight zeroes, and bool input.
- `test_aware_datetime_parsing`: remove exact UTC Z timestamp carried by
  `test_frequency_none_maps_to_a_single_run_at` (exact isoformat asserted);
  remove naive timestamp,"nope",empty,None,300 x's carried by exact
  `test_bad_start_at_is_rejected` inputs. Keep +08 offset, padded UTC, integer5.
- `test_timezone_loading_rejects_unknown_zones[   ]` is exactly subsumed by
  `test_timezone_loading_rejects_whitespace_before_lookup`, which uses the
  same three spaces and None assertion, plus fails any filesystem lookup.
  Keep all other unknown/path-shaped inputs.

`test_qoder_schedules_entries.py`: the `pending` instance of
`test_pending_status_derives_an_importable_lifecycle` uses exactly the same
_task("s", lifecycle="", status="pending", enabled=True) as
`test_pending_status_honours_the_enabled_flag[True]` (enabled defaults True).
The latter asserts the same single task/no-warning, active lifecycle and
True enabled state, plus no paused review reason. Keep the uppercase case.

`test_external_state_memory.py`: no exact duplicate identified. Real SQLite
errors, symlink refusal, stale/missing state, and path-depth branches retained.
The shallow nonempty-only assertion has different input depth from the exact
2-level assertion; do not delete by assuming these inputs are equivalent.

25 candidate parameter instances, no unique input removed. All successors
already exist. Exact node mappings will be recorded in adjacent batch2 JSON.
These are millisecond scalar duplicates; no minutes-level performance claim.

## Results

- Changed only `tests/unit/portability/test_qoder_schedules_mapping.py`
  (24 duplicate parameter instances) and `test_qoder_schedules_entries.py`
  (1 duplicate). `test_external_state_memory.py` remains unchanged.
- Baseline complete three files: **345 passed in 2.34 s**.
- First candidate run: **320 passed in 1.14 s**.
- Final post-format complete run: **320 passed in 0.75 s**.
  These tiny local samples include cache/runtime fluctuation, so their
  observed differences (1.20 s and 1.59 s) are not stable performance or
  full-matrix improvement claims. This batch removes redundant assertions
  across nodes while preserving all substantive inputs and boundaries.
- Exact JUnit set comparison: before345, after320, **exactly25 mapped removals,
  zero additions or renames**, every nominated successor remains collected.
- Negative validation: temporary plugin injects a wrong helper result only
  for each removed case's exact input into its existing nominated successor.
  **All25 successor nodes fail** (25 failed in 0.52 s). Thus the retained
  tests detect those concrete broken outcomes. Patch lifetime ends at each
  node; no production changes were made or persisted.
- Pre-commit: all applicable hooks pass, including mypy/black/flake8.
  `git diff --check` passes. No commit, push or CI trigger.

Exact mappings: `tmp/test-plan-execution/batch2-portability-mapping.json`.
Logs/XML: `tmp/test-plan-execution/slow-unit/batch2-before.*`,
`batch2-after.*`, `batch2-final.*`, `batch2-negative.log`,
`batch2-precommit.log`. Negative plugin: `scalar_successor_mutations.py`
in that same temporary directory. It is never loaded by ordinary pytest.

The tested interpreter was
`/Users/mazhijian/miniconda3/envs/qwenpaw-qoder/bin/python`.
Command scope: `-m pytest -q --no-cov` plus the three listed files.
No test scopes, worker counts, skip/xfail, timeouts, or coverage settings changed.


# Batch 2: skill-system test consolidation

Scope approved by root: tests/unit/agents/skill_system only; no production, worker, timeout, coverage, skip, score-table or commit changes. Python: qwenpaw-qoder. Low static scores are not deletion evidence.

## Checklist

- [x] Read candidate functions, fixtures and actual registry/store entry points.
- [x] Record exact same-input, same-boundary owners before editing.
- [x] Run all four reviewed target files plus the retained issue-3688 owner file before changes.
- [x] Remove only mapped duplicates; move original post-state assertions to owner where needed.
- [x] Prove retained assertions reject injected incorrect behavior without editing production files.
- [x] Run all five files after changes; compare node sets and verify deleted-to-retained mapping.
- [x] Record timings as local file-group evidence, not CI matrix savings.

## Candidates and equivalent behavior

All paths below are relative to `tests/unit/agents/skill_system/`. All tests are unit-level on identical supported platforms, without platform-specific skip differences.

| Removed node | Retained node | Evidence |
|---|---|---|
| test_registry_helpers.py::TestNormalizeBuiltinSkillLanguage::test_known_languages[zh-zh] | test_registry_builtin_import.py::TestNormalizeBuiltinSkillLanguage::test_known_language | Exact actual `_normalize_builtin_skill_language("zh") == "zh"`; pure helper, no fixtures or global state. |
| test_registry_helpers.py::TestNormalizeBuiltinSkillLanguage::test_known_languages[EN-en] | test_registry_builtin_import.py::TestNormalizeBuiltinSkillLanguage::test_known_language | Exact actual `_normalize_builtin_skill_language("EN") == "en"`; same pure boundary. Other en/whitespace cases remain. |
| test_registry_helpers.py::TestBuiltinLanguagePreference::test_reads_settings_explicit | test_builtin_language_preference.py::test_language_preference_from_settings[settings0-zh] | Same settings.json UTF-8 JSON `{"builtin_skill_language":"zh"}`, fresh empty builtin cache, WORKING_DIR=tmp_path, actual file read and exact zh assertion. Owner traces issue #3688. |
| test_registry_helpers.py::TestBuiltinLanguagePreference::test_reads_ui_language_zh | test_builtin_language_preference.py::test_language_preference_from_settings[settings3-zh] | Same `{"language":"zh-CN"}` file, fresh cache, exact zh result. |
| test_registry_helpers.py::TestBuiltinLanguagePreference::test_reads_ui_language_default_en | test_builtin_language_preference.py::test_language_preference_from_settings[settings4-en] | Same `{"language":"en-US"}` file, fresh cache, exact en result. |
| test_registry_helpers.py::TestBuiltinLanguagePreference::test_missing_settings_defaults_en | test_registry_helpers.py::TestBuiltinLanguagePreference::test_cached_value_reused | Exact clean_caches/fake_working_dir fixtures and initial missing-file `get...() == "en"`; retained test additionally changes file and checks cache behavior. |
| test_registry_helpers.py::TestSkillEnvKeyLifecycle::test_acquire_sets_env | test_registry_helpers.py::TestSkillEnvKeyLifecycle::test_conflicting_value_rejected | Identical clean_caches, KEY and first acquire(v1) True. Move original immediate `os.environ[KEY] == "v1"` assertion before conflicting acquire; retain post-conflict unchanged-value assertion. Actual environment mutation and lock accounting remain exercised. |
| test_registry_builtin_import.py::TestCanonicalNames::test_parse_identity | test_registry_helpers.py::TestParseBuiltinSkillIdentity::test_parses_en_variant | Exact browser-en input/None/name/language assertions; owner additionally checks source_name. Pure real parser; no mocks/fixtures. |
| test_registry_builtin_import.py::TestCanonicalNames::test_canonical_no_registry | test_registry_helpers.py::TestCanonicalBuiltinSkillName::test_variant_canonicalised | Exact `_canonical_builtin_skill_name("browser-en") == "browser"`, no registry input; identical pure function. |
| test_store_gap_paths.py::TestValidateRenderImport::test_import_copies_valid_skill | test_store_gap_paths.py::TestImportSkillDirPathSanitization::test_import_stage_dir_uses_a_fixed_prefix | Same real src/demo/SKILL.md content, empty target root and import demo call. Owner spy delegates to real shutil.copytree and observes staging destination. Move original final target SKILL.md existence assertion into owner, preserve actual copy, rename, filesystem and cleanup boundary. |

## Explicitly retained

Store name/path traversal, symlink, archive, malformed input, encoding, atomic write, orphan cleanup and import failure tests have distinct contracts, so retain them. Registry sync tests cover real manifests, discovery, missing versus updated/removed state, user bookkeeping, opt-in, stale version recheck, mid-update reclassification and rollback; none is removed solely for low score. Registry import conflict/default/language fallback tests have distinct input branches; preserve them. No proof of a safe pure-mock-only deletion was found in these four files.

Cache fixture equivalence: helper `clean_caches` monkeypatches an empty cache and restores it; issue-3688 file autouse clears before/after. Both start each test with an empty cache and isolate WORKING_DIR via monkeypatch. These candidate getters only mutate language_preference, not environment lifecycle state, so additional helper environment fixture setup has no behavior effect.

## Results

- Baseline: all five files **256 passed in 1.08s** (`batch2-skill-system/before.log`, `before.xml`).
- After deletion: **246 passed in 0.94s** (`after.log`, `after.xml`).
- Pre-commit first run normalized one blank line after removing a class method; final run passed all applicable hooks, including mypy/black/flake8. No new skip markers were added.
- Final clean verification after formatter: **246 passed in 1.37s** (`final.log`, `final.xml`). The subsecond variation is noise; this batch demonstrates 10 redundant nodes removed, **not a proven wall-time improvement or CI budget success**.
- Negative validation: actual helper/store operations execute first, then a temporary pytest plugin corrupts result/state. All 9 retained owner nodes fail at their expected assertions (`negative.xml`, 0.48s). A separate EN-only corruption allows the first zh assertion to pass and proves the retained second EN assertion fails (`negative-en.xml`, 0.50s). Environment acquisition injection removes the newly exported value; real import injection unlinks the committed target SKILL.md. No production mutation was used or retained.
- Exact collection diff: 256→246, exactly the 10 documented nodes absent, no unexpected additions/deletions; every retained mapping is present. `mappings.json` contains full nodeids for root integration. Final collection equals the after collection.
- `git diff --check` passed. Three test files changed, 2 assertion insertions / 59 deleted lines. `test_registry_builtin_sync.py` and the existing issue-3688 owner file remain unchanged.
- Current host validation is macOS/Python3.12 from the configured qwenpaw-qoder environment. Cross-platform CI was not run; test inputs/platform scope were preserved.



# Batch 2 contract duplicate pruning

## Checklist

- [x] Read weak probes and their concrete HTTP keepers.
- [x] Require same GET path, no body/query/agent/auth headers, ready isolated app_server; retain p1 Integration gate and all OS matrices.
- [x] Run original affected files and keeper nodes with real isolated fixtures: 233 passed / 111.31s, before.xml and before.log.
- [x] Delete only the 20 mapped weak GET functions; preserve authentication, invalid-body, unknown-resource, streaming and platform tests.
- [x] Rerun affected files and keeper nodes: 213 passed / 100.50s. JUnit difference is exactly the 20 mapped removals; all 19 keepers pass, no additions/errors/skips.
- [x] Run formatting checks and report actual wall time without inferring CI savings. All pre-commit hooks and diff check pass.

User authorized simplification after full initial scoring. Every selected weak function accepts six statuses and swallows JSON errors; its keeper requires 200 plus structured payload. The original helper even treats timeouts as successful HTTP responses. Keepers use actual app_server requests with no fake server. Both use fixture-default disabled auth, default agent/config, no external credentials or seeded resource. Language/audio keepers first read baseline before their reversible update, preserving the original GET state. No p1-to-p2 transfer is allowed. No deletion of new stateful regression cases; config deny_paths capability test is untouched.

| Removed node | Unique keeper node | Identical request | Stronger assertion |
| --- | --- | --- | --- |
| tests/integration/test_contract_batch_misc.py::test_get_api_auth_status_40 | tests/integration/test_console_metadata.py::test_api_auth_status_disabled_contract | GET /api/auth/status | 200; enabled=false, has_users boolean |
| tests/integration/test_contract_batch_misc.py::test_get_api_token_usage_48 | tests/integration/test_console_metadata.py::test_api_token_usage_summary_and_details_contract | GET /api/token-usage | 200; numeric counters and JSON details schema |
| tests/integration/test_contract_batch_misc.py::test_get_api_token_usage_details_49 | tests/integration/test_console_metadata.py::test_api_token_usage_summary_and_details_contract | GET /api/token-usage/details | 200; numeric counters and JSON details schema |
| tests/integration/test_contract_batch_misc.py::test_get_api_tools_50 | tests/integration/test_tools_router.py::test_tools_list | GET /api/tools | 200 and list |
| tests/integration/test_contract_batch_misc.py::test_get_api_plugins_82 | tests/integration/test_console_metadata.py::test_api_plugins_list_contract | GET /api/plugins | 200; list with id/name/enabled types |
| tests/integration/test_contract_batch_misc.py::test_get_api_healthz_91 | tests/integration/test_healthz_router.py::test_healthz_structure | GET /api/healthz | 200; status=ok, agents_loaded, uptime_seconds |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_language_19 | tests/integration/test_workspace_router_files.py::test_language_roundtrip | GET /api/workspace/language | initial GET200 and typed field; PUT/GET persistence with baseline restoration |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_audio_mode_21 | tests/integration/test_workspace_router_files.py::test_audio_mode_roundtrip | GET /api/workspace/audio-mode | initial GET200 and typed field; PUT/GET persistence with baseline restoration |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_commands_available_36 | tests/integration/test_workspace_tree_skills_hub.py::test_workspace_commands_available | GET /api/workspace/commands/available | 200; dict, nonempty commands list and entry name |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_project_directory_37 | tests/integration/test_project_directory_router.py::test_project_directory_get | GET /api/workspace/project-directory | 200 and JSON dict |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_git_status_46 | tests/integration/test_git_router.py::test_git_status | GET /api/workspace/git/status | 200 and JSON dict |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_git_branches_47 | tests/integration/test_git_router.py::test_git_branches_list | GET /api/workspace/git/branches | 200 and JSON list |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_checkpoints_status_57 | tests/integration/test_checkpoints_router.py::test_checkpoints_status_returns_structure | GET /api/workspace/checkpoints/status | 200 and JSON dict |
| tests/integration/test_contract_batch_workspace.py::test_get_api_workspace_checkpoints_gc_settings_65 | tests/integration/test_checkpoints_router.py::test_checkpoints_gc_settings_get | GET /api/workspace/checkpoints/gc/settings | 200 and JSON dict |
| tests/integration/test_contract_batch_workspace.py::test_get_api_backups_69 | tests/integration/test_console_metadata.py::test_api_backups_list_contract | GET /api/backups | 200 and JSON list |
| tests/integration/test_contract_batch_skills.py::test_get_api_skills_1 | tests/integration/test_skills_router.py::test_skills_list | GET /api/skills | 200; list and skill id/name |
| tests/integration/test_contract_batch_skills.py::test_get_api_skills_workspaces_4 | tests/integration/test_workspace_tree_skills_hub.py::test_skills_workspaces_list | GET /api/skills/workspaces | 200 and JSON list |
| tests/integration/test_contract_batch_skills.py::test_get_api_skills_pool_8 | tests/integration/test_workspace_tree_skills_hub.py::test_skills_pool_list | GET /api/skills/pool | 200 and JSON list |
| tests/integration/test_contract_batch_skills.py::test_get_api_skills_pool_builtin_sources_10 | tests/integration/test_workspace_tree_skills_hub.py::test_skills_pool_builtin_sources | GET /api/skills/pool/builtin-sources | 200 and JSON list |
| tests/integration/test_contract_batch_skills.py::test_get_api_skills_pool_builtin_notice_11 | tests/integration/test_workspace_tree_skills_hub.py::test_skills_pool_builtin_notice_structure | GET /api/skills/pool/builtin-notice | 200 and JSON fingerprint/has_updates/total_changes |

## Structural verification

After removing only the named FunctionDef nodes from the pre-change AST, each entire module AST equals its edited counterpart. All remaining helpers, decorators, assertions and state-changing tests are unchanged. Diff is exactly 412 deleted lines in three files, with no additions. The 19 unique keeper nodes all retain integration+p1 markers; all 20 deleted requests were exact GET/no body/no query/no header calls.

Pre-commit and diff whitespace checks pass. No module fixture is removed, so do not count the original first skills-list node's 9.56-second fixture setup as saved time: that setup moves to the next retained node. The 20 eliminated HTTP requests are the actual avoided work; complete CI timing remains unmeasured.

## Result

Before: 233 passed in 111.31s. After: 213 passed in 100.50s. This single local replay difference (10.81s) includes fixture startup variation and is not claimed as measured CI savings. XML node comparison confirms exactly the 20 planned removals with no other missing/added nodes, failures, errors or skips; all 19 keeper nodes passed. Raw logs/XML and machine summary remain beside this report. No worker, timeout, coverage threshold, production code or platform-capability test was changed.


## 主执行者最终整合

- 提交：6dae72dcd（25项）、aec22c769（10项）、a36df1719（20项）、c565ad0c3（1项）。上述子任务记录中的“未提交/未push”描述子任务交付时状态，并非最终分支状态。
- 全量collect：20,553→20,497，精确减少56项、无新增；历史行保留。
- 独立评审：APPROVE，仅4bdfe6513..c565ad0c3的56项精简范围。https://alidocs.dingtalk.com/i/nodes/N7dx2rn0JbxOaqnACbD9BNorWMGjLRb3
- 分组回归：320+246+213+92=871通过；另两个Windows失败相关测试文件复跑76通过。共947项正常通过，负向注入的预期失败单独记录。
- 本批无CI矩阵提速结论。上轮Windows诊断6053.448秒且有3个失败；定点修复与限制见windows-selected-failures-20261202.md，原平台及完整Full Tests验收尚未完成。
