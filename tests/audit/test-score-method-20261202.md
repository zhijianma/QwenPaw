# 全量静态初评分与实际耗时关联（2026-12-02）

> 最新状态（2026-12-03）：本轮active **20,489**；20497减1个等价参数、9个MCP参数节点合并为1个（全部输入保留），另预算契约更新净增1个节点。历史20569行：active20489、removed59、superseded21。下文2026-12-02数字为当时快照，不作为当前节点计数。映射见`test-reduction-round3-20261203.json`。旧node_key与历史计时不覆盖，新nodeid的Windows耗时待测。


本轮按用户确认的“全量静态初评，重点深审慢测和删减候选”执行。STATIC-v1 是规则辅助的临时排序分，不是逐项人工语义深审，也不是删除授权。原方案 Task 2 的全部逐项深审标准不能因初评分填满而宣称完成。

## 范围与检查清单

- [x] 原始清单为`tmp/test-plan-execution/collection/nodes.json`，收集点9cbca1ced；初评开始点961a76bc1。最新使用qwenpaw-qoder环境仅执行collect-only（9.81s），清单为`tmp/test-plan-execution/scores/current-collection/nodes.json`，基于HEAD4bdfe6513e及本轮未提交变更，实际20,497节点。
- [x] 20,559条历史记录，18,837 Unit、1,722 Integration；979个测试源文件的全部节点均解析到实际AST函数。
- [x] 20,291条STATIC-v1，268条REVIEWED；其中211条保留原五维分数、总分和复核依据，1条插件参数副本经新增深审更新为65分，另56条batch2重复用例经逐项深审评分（原分数与依据保存在永久映射JSON）；原211条中74条既有复跑记录保留；Hub原137条复核行已更新复跑状态，其中136条active在删减后通过（0.52s），1条删除行保留历史。最新证据以主审计文档为准。
- [x] 保留已删除节点的历史行；active集合20,497 = 原collection减两个已确认删除节点，加39条必要回归，将1条父进程覆盖测试扩展为6条PID格式×launcher_offset参数实例（净增5），另加3条父进程身份拒绝边界，再减batch2已证明重复56条。Unit active18,795，Integration active1,702。新增24条覆盖来源metadata校验、15条Integration覆盖完整性测试；随后父进程覆盖测试扩展为None/空前缀/pid前缀3种格式×launcher_offset=0/100，共6项；0承接原同PID行为，100验证Windows venv launcher与解释器PID分离；另新增missing_identity/wrong_attempt/wrong_pid拒绝边界。旧无参数及中间3个格式节点均以superseded保留，指向当前offset=0实例。历史共58条精简删除与4条参数扩展替代，后者不计精简收益。新增项使用相同STATIC-v1规则，标记必要回归，均无历史CI计时。
- [x] 唯一nodeid、全量集合、分项上限、五项之和、原211条分数不变均通过检查。
- [x] 144,637条历史JUnit结果精确关联到20,436个节点；123条历史行无匹配（其中118条active、4条superseded、1条removed），明确缺失，不填0。
- [x] 144,637个(node_key,source_id)组合唯一，耗时非负；只读取Unit/Integration的执行JUnit，未把collection JUnit当执行。
- [ ] 当前最终SHA的完整矩阵验收、逐项深审及全部独有性证明：本初评未提供。

插件自身独立测试不在这两个测试根目录中；宿主侧plugins、SDK、权限与进程测试仍纳入，未按plugins关键字排除。

## 分数定义与局限

五维沿用标准：必要性30、影响30、独有贡献20、断言15、回归5，直接求和，不换算历史分数。

STATIC-v1读取真实模块/函数docstring、函数AST、实际调用及断言；读取本文件和祖先conftest中的fixture定义位置。CSV保留短摘要和源行，全文以源文件为准；参数实例独立登记但共享函数级证据。未静态解析的参数可能是参数化输入、内建或插件fixture，不能声称全部fixture调用链已深审。

| 项目 | STATIC-v1规则 | 必须保留的解释 |
|---|---|---|
| 必要性 N | 实际函数/文档包含agent/session/config/tool/startup/bootstrap/runner/chat/model信号暂估30；其余辅助路径暂估20 | 关键词与上下文只是分流线索，可能误识别，未证明产品路径重要性 |
| 影响 I | 安全/权限、持久化/数据、恢复/取消、并发信号暂估30；其余主链路信号20；其余10 | 信号来自测试函数体而非仅文件名；仍可能命中mock、变量或子串，不等于实际风险已证实 |
| 独有贡献 U | 统一暂估10 | 未做全库行为等价证明，10是未知0–20区间的排序中值，不声称已证明部分重叠；不得据此删除 |
| 断言 A | 有Eq/Is比较，或raises/warns/mock断言等oracle调用10；仅其他assert 5；无直接识别0 | 无数据流/后置状态证明，因此不自动给15；0不证明helper/fixture无断言；精确比较也可能无效 |
| 回归 R | 0 | 未逐项追溯缺陷历史，0仅表示本轮无可追溯证据，不表示无历史回归 |

`依据`中A/eq/oracle分别是AST assert、Eq/Is比较和识别到的异常/警告/mock等断言调用数量。`强制保留线索`为人工深审入口，既不证明唯一性，也不因为未命中就允许删除。必要功能弱断言应优先增强既有测试。

`U1` = 低置信度静态估计；必要性/影响可能误判、独有贡献未证、参数实例共享函数摘要、断言未负向验证。`U2` = 原语义复核证据仍有效，完整当前SHA矩阵未验收；唯一性仅依据原记录。`REVIEWED`表示保留原复核记录或有独立逐项深审证据，不表示本脚本重新审过该项。

所有STATIC-v1默认保留待深审。分数不是删除证明；只有外部边界、输入、前置状态、断言、平台和门禁均被承接的逐项证据才允许删减。已删除的Hub最小body用例保留在历史CSV，承接节点记录为`TestValidateRequestOutputLimits::test_no_limit_returns_none`，详细对照及复跑见`test-matrix-simplification-20261202.md`。另删除插件用例`test_shared_change_ignores_disjoint_inactive_runtime[False]`，由`[True]`承接相同fixture和共同status/changes断言；负向验证证明承接断言捕获错误status，完整文件101通过、2既有平台跳过（176.43s）。评分20/30/0/15/0=65；定点4项96.59s→3项77.88s，历史CI该例18.422s均不能直接当矩阵收益。详见`slow-unit-slimming-20261202.md`。

## Batch 2逐项深审与永久映射

`test-reduction-batch2-20261202.json`保存56条删除→承接映射、精确输入/请求/断言等价证明、原STATIC-v1五维分数及依据、复核分数和验证摘要。25条portability、10条skill-system、20条真实HTTP弱探针、1条catalog；最终collection恰好减少56，无新增或意外消失，所有承接节点均active。

这56条的独有贡献0来自实际等价证明，不是静态关键词推断。必要性与影响仍按功能分别评价：环境配置隔离和技能真实落盘副本保持80分，语言解析45、调度映射55，原吞错HTTP探针按具体认证/恢复/核心/辅助功能为30–60分；catalog保留root复核45分。portability和skill-system回归维度5分来自可追溯逐输入负向验证，并非编造历史缺陷。原211条复核评分保持未变。

本地验证：portability345→320通过，skill-system256→246通过，HTTP233→213通过，catalog93→92通过。真实HTTP保持同一p1门禁、默认auth/配置和请求边界；setup仍由同模块剩余测试执行，不能把首个被删节点的fixture时长算作节省。本地短跑有波动，所有CI节约仍未测。

## 实际耗时与来源归一化

`test-case-scores-20261202.csv`的`node_key`与完整nodeid一一对应。`test-case-times-20261202.csv`使用`node_key,source_id,total_seconds,outcome`，通过下表还原每条记录的run、SHA、矩阵与原始JUnit路径，避免在144,637行重复这些长字符串。节点key仅为本次快照内关联键，不是跨版本稳定ID。

`HIST`表示存在匹配历史JUnit；`MISSING`表示本次可用来源没有匹配结果。未出现的矩阵/节点组合一律未测或缺结果，不得补0。JUnit的time原样记录为total_seconds，未提供逐条setup/call/teardown，三阶段均“未测”，不能从总值推导。skipped行保留实际报告时间与skipped状态，不能当作行为通过。

匹配严格按pytest classname/name与完整参数实例；不做模糊后缀匹配。历史Unit有554条未匹配JUnit项（原四来源分别83/84/84/76，新增macOS selected两段为4/71，Ubuntu3.13 selected为76，Windows selected两段为5/71），包含历史清单差异，不能强配当前节点或当作当前漏测已解决。参考Windows Unit取消、无完整JUnit，因此没有该reference来源；selected Windows Unit已完整结束但失败，两个分段JUnit仍可如实记录。

所有来源是历史reference/selected诊断，不是当前最终SHA验收，不用单例duration求和替代矩阵wall time，不用删除duration估算并行作业收益。预计与实测节约均未提供。矩阵总耗时、预算与失败状态另见`test-matrix-timing-20261202.csv`；依赖、core、workers存在差异时禁止直接宣称收益。

Windows selected新增S18/S19来自run46824014249、SHA b32214911844c63ac01045ed3f18f6075c8fb60d。完整作业wall=6053.4476414s，test_outcome=failure、budget_outcome=failure、enforce_budget=false，属于失败诊断而非验收。segment-0成功，segment-1有3条失败（SDK取消等待、分段collection匹配、并行默认状态隔离）；三条failure和各自实际time均保留在计时CSV。不因失败删除实际耗时，也不把失败记作通过。S18按integrity.sources采集，S19不采集。

## 历史JUnit来源索引

采集模式按每个selected来源根目录`integrity.json`的`sources`判断segment是否采集；reference未分区来源依据summary中的coverage-copy或pytest --cov参数。requested_core仅是请求值，不能误称实际采集核心已验证。Integration控制进程runtime core=none不等于子进程未采集，因此标为“子进程采集/requested_core=ctrace”。不在sources中的segment标“不采集”，尤其S14 Unit Ubuntu3.11及原生Integration segment-1。

| ID | Run / SHA | 矩阵 | 采集模式 / workers | JUnit（仓库相对路径） |
|---|---|---|---|---|
| S01 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | integration / macos-latest / 3.11.9 | 子进程采集/requested_core=ctrace / auto | `tmp/test-performance-reference/integration-macos311/junit.xml` |
| S02 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | integration / ubuntu-latest / 3.11.18 | 子进程采集/requested_core=ctrace / auto | `tmp/test-performance-reference/integration-ubuntu311/junit.xml` |
| S03 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | integration / ubuntu-latest / 3.13.18 | 子进程采集/requested_core=ctrace / auto | `tmp/test-performance-reference/integration-ubuntu313/junit.xml` |
| S04 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | integration / windows-latest / 3.11.9 | 子进程采集/requested_core=ctrace / auto | `tmp/test-performance-reference/integration-windows311/junit.xml` |
| S05 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | unit / macos-latest / 3.11.9 | 采集/requested_core=ctrace / 1 | `tmp/test-performance-reference/unit-macos311/junit.xml` |
| S06 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | unit / ubuntu-latest / 3.11.18 | 采集/requested_core=ctrace / 1 | `tmp/test-performance-reference/unit-ubuntu311/junit.xml` |
| S07 | 46806739945 / `939b0fc696dc6d2bf6a958735a1b13ec515a6ba7` | unit / ubuntu-latest / 3.13.18 | 采集/requested_core=ctrace / 1 | `tmp/test-performance-reference/unit-ubuntu313/junit.xml` |
| S08 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / macos-latest / 3.11.9 | 子进程采集/requested_core=ctrace / auto | `tmp/test-selected-original-workers/test-performance-integration-macos-latest-py3.11/segment-0/junit.xml` |
| S09 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / macos-latest / 3.11.9 | 不采集 / auto | `tmp/test-selected-original-workers/test-performance-integration-macos-latest-py3.11/segment-1/junit.xml` |
| S10 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / ubuntu-latest / 3.11.18 | 不采集 / auto | `tmp/test-selected-original-workers/test-performance-integration-ubuntu-latest-py3.11/segment-0/junit.xml` |
| S11 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / ubuntu-latest / 3.13.18 | 子进程采集/requested_core=ctrace / auto | `tmp/test-selected-original-workers/test-performance-integration-ubuntu-latest-py3.13/segment-0/junit.xml` |
| S12 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / windows-latest / 3.11.9 | 子进程采集/requested_core=ctrace / auto | `tmp/test-selected-original-workers/test-performance-integration-windows-latest-py3.11/segment-0/junit.xml` |
| S13 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | integration / windows-latest / 3.11.9 | 不采集 / auto | `tmp/test-selected-original-workers/test-performance-integration-windows-latest-py3.11/segment-1/junit.xml` |
| S14 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / ubuntu-latest / 3.11.18 | 不采集 / 1 | `tmp/test-selected-original-workers/test-performance-unit-ubuntu-latest-py3.11/segment-0/junit.xml` |
| S15 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / macos-latest / 3.11.9 | 采集/requested_core=ctrace / 1 | `tmp/test-selected-original-workers/test-performance-unit-macos-latest-py3.11/segment-0/junit.xml` |
| S16 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / macos-latest / 3.11.9 | 不采集 / 1 | `tmp/test-selected-original-workers/test-performance-unit-macos-latest-py3.11/segment-1/junit.xml` |
| S17 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / ubuntu-latest / 3.13.18 | 采集/requested_core=ctrace / 1 | `tmp/test-selected-original-workers/test-performance-unit-ubuntu-latest-py3.13/segment-0/junit.xml` |
| S18 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / windows-latest / 3.11.9 | 采集/requested_core=ctrace / 1 | `tmp/test-selected-original-workers/test-performance-unit-windows-latest-py3.11/segment-0/junit.xml` |
| S19 | 46824014249 / `b32214911844c63ac01045ed3f18f6075c8fb60d` | unit / windows-latest / 3.11.9 | 不采集 / 1 | `tmp/test-selected-original-workers/test-performance-unit-windows-latest-py3.11/segment-1/junit.xml` |

生成和校验脚本、原始评分备份与验证统计在`tmp/test-plan-execution/scores/`；临时目录不作为正式交付依赖。源文件行号以本次评分快照为准，后续变更可能移位。
