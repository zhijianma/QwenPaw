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
