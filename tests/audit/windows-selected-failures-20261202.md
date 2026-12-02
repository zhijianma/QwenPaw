# Windows selected 三项失败：定点诊断与测试侧修复

状态：两个 runner 失败的 nodeid 丢失机制已通过 controlled 等价实验确认；取消信号的重复写机制已确认并精简，Windows PermissionError 的自然原因仍待原平台复验。未触发新的 CI；测试 rootdir 修复提交6c33a9e24，取消信号精简提交a887096cf。采用 paw-issue-analysis 证据分类。

## 范围与原始证据

- Run：46824014249；SHA：b32214911844c63ac01045ed3f18f6075c8fb60d。
- Windows/Python 3.11.9，Image win25-vs2026 / 20261123.321.1；pytest 9.2.0、xdist 3.8.0、coverage 7.18.0。
- 原 artifact：`tmp/test-selected-original-workers/test-performance-unit-windows-latest-py3.11/`。
- UTC 06:28:58–08:09:51（上海 14:28:58–16:09:51）。总测试阶段 6053.4476414 秒，预算 1800 秒，测试结果和预算结果均为 failure。
- collection=0、segment-0=0、segment-1=1、verify-partitions=0。segment-1 JUnit：11504 tests / 3 failures / 109 skipped / 0 errors。后续完整性步骤成功没有掩盖之前失败，最终 summary 正确为失败。
- 当前仅诊断以下三个测试失败；不将修复它们等同于解决整个矩阵超时或 native 覆盖验收。
- 严重度 P2：测试夹具/生成测试身份问题阻塞该测试运行，未发现相应生产数据损坏证据。

## 1. 临时文件 nodeid 丢失与并行 owner 缺失

### 原始事实

`segment-1/junit.xml` 记录：

1. `test_partitioned_real_execution_matches_full_collection`：
   `expected = ['::test_pass', '::test_pass']`，分段结果也是两个 `['::test_pass']`；`validate_nodes` 正确拒绝重复身份。
2. `test_parallel_segments_isolate_default_runtime_state`：内层 pytest 返回成功，但只有 `runtime-state/gw0/working/owner.txt`，期望两个 owner 失败。

两个测试从 D:/a/QwenPaw/QwenPaw 的 runner 启动 pytest，生成测试位于 C:/Users/runneradmin/AppData/Local/Temp。内层测试文件的函数同名，正确身份必须包含不同文件名。

### 机制与 controlled 反证

本地检查 pytest FSCollector：当文件不在 rootpath 下，若它自身就是显式 initial path，则相对身份是空字符串；函数 nodeid 变为 `::test_name`。xdist loadscope 以 `nodeid.rsplit('::', 1)[0]` 分 scope，空文件身份使两个函数进入同一空 scope；重复 nodeid 还会丢失独立执行身份。

真实 pytest/xdist 探针只改变 rootdir，不改 worker=2、loadscope、生成代码或 owner 文件断言：

| 条件 | 两 worker 收集身份 | 返回值 | 实际 owner |
| --- | --- | --- | --- |
| rootdir 在生成文件目录外 | `::test_owned_state` 重复两次 | 0 | gw0 |
| rootdir 为生成 suite 目录 | test_state_0.py / test_state_1.py 身份完整 | 0 | gw0、gw1 |

证据：`tmp/test-plan-execution/windows-nodeid-probe/result.json` 及同目录日志、node manifests。该实验使用本地 pytest 9.1.1；它确认真实 collection/scheduler 机制，不冒充 Windows pytest 9.2.0 自然重跑。Windows 跨盘且丢失文件名的原始事实与该机制一致；原始内层 rootdir 日志未单独上传。

### 最小修复

只在两个测试生成的内层 pytest argv 增加 `--rootdir <tmp_path>`。第一个测试 original 与每个 pytest partition 都使用同一 rootdir；第二个测试保留两个 worker、loadscope、两个 owner 及再次执行验证。没有改 runner 的 node 校验、生产矩阵 worker 或收集策略，也没有把期望 owner 数降为一。

## 2. cancel-seen.json PermissionError

### 原始事实与归属

原始堆栈位于 `test_context_model_cancel_waits_for_actual_sync_provider_worker` 第 144 行：等待取消观察时调用 `provider.storage.read_json('cancel-seen.json', False)`，在 pathlib `open('rb')` 抛出 `PermissionError: [Errno 13] Permission denied`。

唯一测试写入者是该文件的 `SYNC_PROVIDER`：每次 10ms 循环发现 `call.cancelled` 为 True 就再次 `write_json` 同一 True 值，直到 release.json 为 True。唯一观察者是该测试的 until predicate。真实 PluginStorage.write_bytes 先写并 fsync 临时文件，再 `os.replace` 目标；read_json 只将 FileNotFoundError 视为未发布，不吞权限错误。

**已确认：** 取消是持续状态，测试 fixture 会重复发布相同取消信号，造成无必要的目标文件 replace 与读取重叠。

**尚未确认：** 本次 Windows PermissionError 是否确由 replace/sharing 窗口导致，或含安全扫描/其他 Windows 文件句柄因素。原日志没有 WinError 子码或句柄轨迹。本地 macOS 原测试自然重跑通过，记录到一次取消写入，未重现该 PermissionError。因此不将 Windows 临时 sharing-denial 写作已确认自然根因。

### controlled RED → GREEN

探针从实际测试源码 AST 取出 SYNC_PROVIDER 字符串并执行，注册真实 ProviderSpec，使用真实 PluginStorage；仅控制取消持续 True、release 在第五次读取才发布：

| 信号 | 修改前 | 修改后 |
| --- | ---: | ---: |
| cancel-seen.json 写入次数 | 4（一次发布断言 RED） | 1（GREEN） |
| release.json 读取次数 | 5 | 5 |
| provider-closed.json | True | True |
| 最终模型内容 | released | released |

探针：`tmp/test-plan-execution/windows-cancel-write-probe.py`；结果：`windows-cancel-write-before/result.json`、`windows-cancel-write-after/result.json`。

### 最小精简与不变量

SYNC_PROVIDER 增加一个局部 `cancel_reported` 布尔值，首次观察取消后发布一次、成功写完才置 True。它继续等待 release；不吞 PermissionError，不捕获新增异常，不提高超时，不提前返回，不改变循环等待间隔。

保留所有必要断言：取消后 caller task 仍活着、caller/provider active_calls 均大于零、两者 reload 都抛 PluginBusyError；release 后任务必须以 CancelledError 结束，provider-closed 为 True，两者 active_calls 回到零且 reload 成功。此项是消除冗余 fixture 写入及竞争来源，**不是已经证实修复 Windows 存储权限问题**。如果原平台仍失败，必须继续调查真实读写错误，不能加广泛 PermissionError 重试掩盖它。

## 验证与交付

- 仅修改 `tests/unit/scripts/test_ci_test_matrix.py` 和 `tests/unit/plugins/test_sdk_context_lifecycle.py`。
- 完整两个相关测试文件：**76 passed in 21.61s**。
- 指定两文件 pre-commit 全部通过，diff check 通过。
- 未新增/删除测试节点，未改变评分清单身份；没有修改生产代码、worker、skip、超时、覆盖阈值或 runner 门禁。
- 未再次运行 Windows CI。原运行仍为失败，6053 秒相对 1800 秒的性能缺口仍未解决。

后续验证条件：在最终 SHA 的 Windows 测试中看到两个完整且唯一的文件 nodeid、两个 worker owner，以及取消生命周期测试完成全部原断言。若失败再次出现，保留错误与文件句柄证据，不以本地 GREEN 宣称整个平台通过。

主执行者提交后独立复跑上述两个文件：76 passed in 15.32s；仍不是Windows原平台复验。
