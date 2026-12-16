# sw-mcp-builder

帮助设计、实现和改进 MCP 服务器，将外部 API、内部服务或数据源接入模型工具。支持 TypeScript MCP SDK 和 Python FastMCP。

## 功能

- **接口与工具设计**：明确工具范围、命名、输入输出 schema、鉴权、分页和错误处理。
- **开发与维护**：按现有语言和 SDK 版本选择指南，复用 API 客户端，处理传输与资源生命周期。
- **自检与评测**：检查实现和真实调用路径，按需准备 10 个复杂、独立、只读且答案可核实的问题。

## 安装与调用

将整个 `sw-mcp-builder` 目录复制到 `~/.claude/skills/`；Windows 通常为 `%USERPROFILE%\.claude\skills\`。保留 `reference/`、`scripts/` 和许可文件。

```text
/sw-mcp-builder 为内部工单 API 设计 MCP 工具，先分析鉴权、分页和返回结构，不运行服务。
/sw-mcp-builder 在现有 TypeScript MCP 项目中新增查询工具，保留当前 SDK 版本。
/sw-mcp-builder 用 Python FastMCP 封装提供的接口，并准备只读评测问题。
```

提供目标工程、服务文档、真实任务、允许访问的范围及预期交付。仅设计时交付方案；实现、运行与评测遵循项目规则和已有授权，不自动安装依赖或修改宿主配置。

## 环境与资料

| 场景 | 前提与指南 |
|---|---|
| 设计工具 | 服务 API、数据模型与鉴权约定；[通用实践](reference/mcp_best_practices.md) |
| TypeScript | 对应 Node 环境、项目依赖与锁文件；[v2 指南](reference/node_mcp_server_v2.md) 或 [v1 指南](reference/node_mcp_server.md) |
| Python | 对应 Python 环境、MCP SDK 及所需依赖；[Python 指南](reference/python_mcp_server.md) |
| 模型评测 | Python 3.10+、可用服务、模型 API 凭据及 scripts/requirements.txt 中的依赖；[评测指南](reference/evaluation.md) |

现有工程沿用 SDK 版本；新工程结合实际可用版本选择，不混用 v1、v2 导入和注册方式。文档示例不代表已在本机运行通过。

本地进程通常使用 stdio，远程服务通常使用 Streamable HTTP。附带评测工具连接真实服务并调用模型，问题的只读要求不能替代工具与服务的访问控制。

完整流程、读取顺序、受阻处理和交付标准见 [SKILL.md](SKILL.md)。

## 许可

保留 [Apache 2.0 许可](LICENSE.txt) 与原版权声明。
