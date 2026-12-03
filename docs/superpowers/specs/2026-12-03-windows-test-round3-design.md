# 第三轮测试精简与验收修复方案（已确认）

## 目标和边界

用户于2026-12-03要求：worker不变，核心测试保留，每个完整矩阵实际执行不超过1800秒。覆盖收集、fixture、服务准备、重试、清理及覆盖合并检查均计时；排队、环境安装、构建、上传不计时。测试内部的pip安装属于被测行为或fixture，不能作为CI安装依赖而排除。

当前基线44991f5be2df4c266c528ee75ca42c9abecc5910，诊断46846358363，正式46845222178。禁止新增skip/xfail、删核心行为、增worker、换矩阵拆账或降低覆盖阈值。插件自身独立测试不在范围内，宿主SDK、资源、安全、进程与恢复契约仍保留。单人实施，不使用subagent。

用户已确认按本方案推进。实施记录见同日期执行计划及其ledger，本文保留设计时的基线和预测。

## 已验证事实

Windows Unit为7210.434秒：收集65.018秒；带覆盖分段4689.667秒；不带覆盖分段2455.000秒；完整性检查0.748秒。两段7275+11524个JUnit节点，交集为0，现有306个skip，无failure/error。不存在把同一批节点跑两遍导致两小时的证据。

JUnit节点累计7036.948秒，占矩阵97.6%；并非只有构建、排队或覆盖report拖慢。前十大文件2995.622秒，即49:56；即使不合理地全部删除，仍不足以达标。需要节省5410.434秒（75.04%），当前没有已验证的测试删减方案能保证此幅度。

不带覆盖分段本身40:55，因此关闭更多覆盖不能单独解决问题。带覆盖78:10中也包含真实业务调用、子进程及文件操作，不能把78分钟全部算成coverage开销；需要同节点、同环境的none/ctrace配对实验。

本地macOS/Python3.12四个native wire测试：4 passed，pytest 7.42秒（启用cProfile）。8次_capture_host_module_facts累计4.2715秒，16303次_host_file_witness累计1.1959秒，父子累计时间不可相加。它证明本地依赖观测成本显著，但不是Windows根因确认或提速实测；扫描承担依赖所有权和文件变化安全责任，不能mock掉或共享可变缓存。

## 路线选择

1. 仅删除重复参数：风险低，但目前确认可删项在Windows仅0.072秒，解决不了90分钟缺口。
2. 推荐：精确承接重复项、减少与断言无关的环境准备、限定测试任务生命周期、证据驱动收紧原生覆盖采集。保持真实公共入口和隔离。逐阶段有收益才继续扩大。
3. 生产依赖观测算法优化：可能影响大量SDK测试，但涉及依赖安全和并发恢复，超出本轮test精简默认边界。若定点Windows剖析证明必要，只提交单独设计，不在本轮偷偷改生产代码。

采用路线2作为本方案建议。保留30分钟硬目标，但不把它包装成已证实可达到的预测。

## 慢测重点深审和处置评分

沿用必要性30、影响30、独有贡献20、断言15、回归证据5。以下是具体功能组的本轮评审分，不能覆盖同文件未审节点的原评分；无已核对历史缺陷的回归项按0分。

| 功能/节点组 | Windows秒/节点 | 五项分数=总分 | 处置与必须保留的证据 |
|---|---:|---|---|
| test_shared_change_ignores_disjoint_inactive_runtime |251.540/3|30+30+20+15+0=95|保留pending、embedded、private-worker三种所有者状态；仅剖析staged_upgrade准备，不能mock依赖观测|
| test_shared_upgrade_replaces_provider_or_restores_exact_old_tree |199.040/3|30+30+20+15+0=95|保留成功、失败回滚、shared_reader；保留字节/权限/RECORD、无关文件、重启续作断言|
| test_failed_reload_preserves_user_symlinks_and_external_data |104.440/5|30+30+20+15+0=95|保留root/已拥有root/相对root/file/directory差异；不是重复参数|
| test_update_replaces_worker_and_preserves_data |79.640/2|30+30+20+15+0=95|保留直接reload和review/apply入口，保留真实worker与数据|
| test_reload_ignores_same_size_same_mtime_bytecode |71.720/5|30+30+20+15+0=95|保留各后端、链接和外部pycache情形|
| test_existing_plugin_version_mismatch_is_a_load_warning |63.300/8|25+25+20+15+0=85|SDK/非SDK、manifest/requirements与不同依赖名不可直接折叠|
| test_plugin_command_routing_owns_execution |60.320/5|30+25+20+15+0=90|保留invoke/group/lazy/alias/nested及每次调用的session关闭，不共享活跃session|
| test_native_wire_request_and_response_match_host |34.870/4|30+30+20+15+0=95|保留stream×prepare四格及host对照；失败/取消矩阵各有不同清理契约，不能机械pairwise|
| test_desktop_spec_reaches_analysis_without_vendor_sdks |81.610/1|25+30+20+15+0=90|保留真实collector、传递依赖和排除包检查；不能用静态spec断言替代；不运行npm build|
| test_tool_namespace_starts_with_letter |44.280/9|25+25+20+15+0=85|候选减少重复MCP宿主准备；9组输入和期望全部保留，逐driver隔离、删除后无残留；证明前不合并|
| test_both_constraints_apply_when_same_package_is_declared_twice[False] |0.072/1|20+20+0+15+0=55|可由[True]承接：同一combined_requirements与DependencyGate路径不消费sdk字段。只删除这一参数，不删约束交集断言|

以上秒数为同次Windows JUnit节点累计，并非保证可节省时间。核心功能高分不等于fixture不能精简；低分也不是自动删除授权。文件级全量耗时排行另见tmp/test-round3-20261203/slow-file-comparison.csv。

## 执行清单和验收关口

### A. 固定可比较的测量

- [ ] 保留当前SHA、node manifest、JUnit、runtime、pip-freeze、ImageVersion和worker证据。
- [ ] 对最慢10个文件，采集setup/call/teardown、进程启动/等待、依赖观测、文件扫描、pip/目录复制分项；异步等待和子进程不能仅凭父进程cProfile归因。
- [ ] 在同一Windows runner、同Python和依赖快照上对选定节点执行none/ctrace，交错顺序至少3轮；记录中位数和最大值，不以跨OS数据计算coverage收益。不扩矩阵、不增worker。
- [ ] 临时剖析文件放tmp，诊断job不冒充正式矩阵，不将人为分片作为30分钟达标结果。

### B. 优先修复Windows Integration清理

文件：tests/integration/test_fork_project_paths.py；复用tests/integration/helpers.py已有force_tool_call_user_marker，与test_spawn_subagent_args.py对齐。

- [ ] 原场景记录父/子session、spawn数、终态和退出过程，复现未结束的工作；不要求复制50个失控子任务才算复现。
- [ ] 唯一父prompt带marker，子task内容不带marker；fixture最终清空force开关和marker。
- [ ] 删除“等待60秒后running也成功”的宽松条件；要求现有fork场景完成，保留并补足fork worktree真实结果断言，避免只凭HTTP200证明fork。
- [ ] 无论成功失败均收尾自己创建的任务。已有POST /api/console/chat/stop按chat_id/session解析，不能直接把task_id当chat_id；GET task终态与子任务/工具owner退出都要确认，不能以stopped响应代替drain。
- [ ] 保留_shutdown_app原15/5/5秒策略和forced guard；保留真实解释器PID与attempt coverage检查。最后一个API调用不是产生失控spawn的责任点。
- [ ] 原生Windows回放整个六节点模块（原worker/core），正常结束与中途失败两条路径均无残留；每attempt数据库在combine前保留证据。再跑完整Windows Integration。

### C. 证明覆盖率门禁可开启

文件：.github/ci/test-execution-policy.json、scripts/ci_test_matrix.py、.github/workflows/full-tests-nightly.yml及已有tests/unit/scripts/test_ci_test_matrix.py。

- [ ] 对每个native profile建立必需行为→原生测试owner→源文件hash/有效行→参考artifact→候选artifact映射。目前6个native profile的required_native_lines均为空，native_reference_validated=false，所以门禁正确拒绝。
- [ ] 补Windows完整原生参考及缺失macOS Unit候选。可做有清单、互斥分片的参考取证，但不能用候选238文件自证完整，也不能把取证分片当正常矩阵提速。
- [ ] 同源码核对参考与候选；Python版本差异也要语义审查。Windows API capability的5行归属保留；macOS锁竞争7行确认真正的同OS owner，不由Linux覆盖代偿。
- [ ] 每个profile只要求其负责的行，工作流现在逐source校验，不是任意跨tier合并后验过即可。共享源码的OS文件/锁/进程语义仍须原生证据。
- [ ] 去掉采集清单中已证明无原生职责的整文件，仅关闭该文件coverage，所有功能节点仍执行；不同profile独立审核，不按文件名含native/plugins判断。
- [ ] 扩展已有门禁测试：缺参考、错SHA/OS/Python、空/缺数据库、native缺行、子进程强停均拒绝；有效证据通过。保留原总体阈值。
- [ ] 只有全部证据齐备、原生重放和完整性校验通过后，才提交required maps及validated=true。缺macOS runner时保持未验证，不豁免。

### D. 精简实施

- [ ] 删除已确认的0.072秒重复参数，记录精确承接节点；它不是性能主收益。
- [ ] MCP命名9场景优先验证能否在隔离driver状态下复用纯宿主准备，保留所有输入/输出；若共享宿主影响注册、恢复或清理语义，则放弃合并。44.280秒是整组删除的理论天花板，不是合并收益。
- [ ] 按A的测量，移除不参与断言/契约的fixture依赖；必要时用临时tripwire证明路径不访问被移除的准备。不要将进程级生命周期测试降成mock。
- [ ] 安装/升级环境只允许独立可写副本；不共享可变venv、metadata、registry、active session、ownership witness。不可通过修改production testing.py规避真实安全扫描。
- [ ] 保留原节点参数与行为或逐项登记承接；更新原评分表和清单，估算与实测分列。每批目标文件全量回归及必要负向断言通过才保留修改。
- [ ] 如果Windows profiling表明成本主要在必要生产安全算法，先报告残余缺口与独立算法方案，不能为30分钟目标越界改生产或删核心。

### E. 最终验收

- [ ] 按最新要求把所有矩阵预算统一1800秒，更新policy默认1200硬编码、前端/E2E调用处、已有测试和文档，确认无旧1200硬编码遗漏；worker及OS/Python矩阵不变。规划运行余量27分钟，但正式上限30分钟。
- [ ] 本地定点验证、既有pre-commit适用检查、代码评审；无全量npm build。
- [ ] 提交分支后同一最终SHA执行两次正式nightly和一次release，逐矩阵测试成功、完整性成功、实际耗时≤1800三条件同时成立。重试时间按原标准统计，取消/缺数据不算通过。
- [ ] 原生reference/selected诊断不能替代验收。交付所有节点变动、保留功能、逐矩阵秒数、基线差异和未解决项。

## 预估和停止条件

确认的删除收益上限只有0.072秒；MCP准备精简、Windows coverage范围和fixture优化均待同环境实测，不能相加出90分钟承诺。方案把首先修复功能和证据门禁与其次性能优化分开验收，但最终仍须同时通过。

每批实施后用实测更新剩余7210→1800秒缺口；连续两次实验无新信息就更换假设，不持续微调等待。核心证据保留后仍超30分钟时结论必须为未达标，并提出有证据的下一步边界，不增worker或放宽时限。
