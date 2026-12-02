# 测试精简与行为承接

worker 保持原配置；仅移除重复准备，保留所有输入与行为断言。

## MCP 工具名发现

- 文件：`tests/unit/drivers/handlers/test_mcp_tool_name_sanitize.py`。
- 原节点：`test_sanitize_tool_name` 的8个参数实例。
- 新节点：`test_sanitize_tool_name`；一次真实 SDK 工具发现，比较全部8个输出（包含数量）。
- 必要性/重要性：90/100；重复启动价值：20/100。命名空间、碰撞、原始名称和能力ID的独立回归全部保留。
- 本地同选择验证：原8实例9.14秒 → 合并1实例1.92秒；完整文件13项通过。此数据不代表跨平台CI验收。

| 保留输入 | 保留的暴露工具名后缀 |
|---|---|
| `-MCP__get_consensus_forecast` | `-MCP__get_consensus_forecast` |
| `-A__get_esg_data` | `-A__get_esg_data` |
| `-__bond_basic_info` | `-__bond_basic_info` |
| `_get_esg_data` | `_get_esg_data` |
| `get_esg_data` | `get_esg_data` |
| `pat.batch_plan` | `pat_batch_plan` |
| `123` | `123` |
| 空字符串 | `tool` |

## MCP测试准备：无关模块路径扫描

- 候选文件：`tests/integration/driver_mcp_fakes.py::patch_mcp_runtime_clients`。
- 消费者：两个Unit MCP handler文件与七个Integration MCP/ACP流程文件；不删除任何节点。
- 具体功能：在真实已加载SDK模块中替换测试端点客户端，保持真实发现、命名、权限、凭据和生命周期断言。
- 必要性30/30、失效影响20/30、独有贡献20/20、断言有效性15/15、回归历史0/5，总分85/100；保留全部行为。
- 成本证据：cProfile下13项命名测试28.77秒，15次patch准备累计5.043秒；全部Path.resolve调用188943次/11.090秒。profile会增加开销，不与无profile时间直接比较。
- 精简方式：模块文件名不是connection.py时不访问其真实路径；实际SDK加载源为plugins/protocol/mcp/connection.py，其真实路径核对仍保留。不是跨测试缓存，不共享Host/manager或mutable状态。
- 预计收益：本地命名文件profile中最多约5秒；CI真实收益待测，不外推为整个矩阵已达标。
- 验证：原13项通过；修改后跑全部九个直接消费者，核对节点集不变及真实SDK边界行为。

- 实测结果：九个直接消费者55项通过（47.67秒）；同条件cProfile命名文件13项28.77→24.39秒，准备函数累计5.043→0.055秒。各输入节点不变，定点pre-commit通过。仅本地结果，不替代矩阵验收。

## Hub最小请求的同文件重复断言

- 删除：`tests/unit/hub/test_model_service_protocol.py::TestValidateRequestShape::test_minimal_body_is_accepted`。
- 承接：同文件 `TestValidateRequestOutputLimits::test_no_limit_returns_none`。
- 两处均为 `pr.validate_request(_body()) is None`，相同纯函数、输入和断言，class没有不同setup/fixture，self未使用；其他输入/输出限制边界全部保留。
- 评分75/100（30+30+0+15+0），独有贡献0；功能重要，但此独立副本没有增量证据。
- 原完整模块137项通过0.29秒；此项只清理重复，不承诺可观矩阵提速。

- 删除后完整模块136项通过0.52秒，定点pre-commit通过。总时长波动大于该单条用例成本，不据此宣称提速。
