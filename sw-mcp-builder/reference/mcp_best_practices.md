# MCP 服务器最佳实践

<!-- 已整理实现约定与检查项。 -->

<a id="mcp-server-best-practices"></a>
<a id="quick-reference"></a>
## 速查

下表汇总常用约定，具体要求见后文。

| 项目 | 约定 |
|---|---|
| <a id="server-naming"></a>服务器命名 | Python 使用 `{service}_mcp`，如 `slack_mcp`；Node/TypeScript 使用 `{service}-mcp-server`，如 `slack-mcp-server`。 |
| <a id="tool-naming"></a>工具命名 | 使用带服务前缀的 snake_case，格式为 `{service}_{action}_{resource}`，如 `slack_send_message`、`github_create_issue`。 |
| <a id="response-formats"></a>响应格式 | 同时提供供程序处理的 JSON 和便于人阅读的 Markdown。 |
| <a id="pagination"></a>分页 | 遵守 `limit`，通常默认返回 20–50 条；返回 `has_more`、`next_offset` 或 `next_cursor` 及总数信息。 |
| <a id="transport"></a>传输 | 远程、多客户端场景优先考虑 Streamable HTTP；本地集成、命令行工具使用 stdio。具体能力与兼容性取决于目标协议、SDK 和客户端版本。 |

---

<a id="server-naming-conventions"></a>
## 服务器命名约定

统一采用以下命名模式：

- **Python**：`{service}_mcp`，使用小写字母和下划线，例如 `slack_mcp`、`github_mcp`、`jira_mcp`。
- **Node/TypeScript**：`{service}-mcp-server`，使用小写字母和连字符，例如 `slack-mcp-server`、`github-mcp-server`、`jira-mcp-server`。

名称应概括所集成的服务，含义清楚，能够从任务描述中推断；不附加版本号，也不局限于某个细小功能。

---

<a id="tool-naming-and-design"></a>
## 工具命名与设计

<a id="tool-naming-1"></a>
### 工具命名

1. **使用 snake_case**：例如 `search_users`、`create_project`、`get_channel_info`。
2. **加入服务前缀**：考虑客户端同时连接多个 MCP 服务器的情况，使用 `slack_send_message`、`github_create_issue`，避免仅使用 `send_message`、`create_issue`。
3. **体现具体动作**：在服务前缀后的动作部分使用 get、list、search、create 等动词。
4. **名称具体明确**：避免容易与其他服务器冲突的泛化名称。

<a id="tool-design"></a>
### 工具设计

- 描述应聚焦工具实际功能，表意明确，避免歧义。
- 描述必须与真实行为一致。
- 提供 `readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint` 等工具注解。
- 每个工具保持职责集中，操作具有清晰的原子边界。

---

<a id="response-formats-1"></a>
## 响应格式

对于返回数据的工具，本指南约定支持以下两种格式，并保持同类工具的字段名称和类型一致。

<a id="json-format-response_formatjson"></a>
### JSON 格式（`response_format="json"`）

- 返回机器可读的结构化数据，便于程序处理。
- 包含可用字段和元数据，保持字段完整性。
- 使用一致的字段命名与类型。

<a id="markdown-format-response_formatmarkdown-typically-default"></a>
### Markdown 格式（`response_format="markdown"`，通常作为默认值）

- 面向人阅读，使用标题、列表和适当排版提高可读性。
- 将时间戳转换为人可读的时间格式。
- 显示名称，并在括号中附上 ID。
- 省略冗长元数据，突出任务需要的信息。

`response_format` 及其默认值属于本指南的工具接口设计约定，需要由实现明确提供，不能假设 SDK 会为所有工具自动添加。

---

<a id="pagination-1"></a>
## 分页

列举资源的工具应满足以下要求：

- **始终遵守 `limit` 参数**，不能忽略调用方要求的条数上限。
- **实现分页**：使用 `offset` 或基于游标的分页。
- **返回分页元数据**：包括 `has_more`、`next_offset` / `next_cursor` 和总数信息。原稿要求项使用 `total_count`，下方示例使用 `total`；实际接口应明确选择并保持一致，不在本次整理中改动示例字段。
- **避免将全部结果载入内存**，尤其是大数据集。
- **设置合理的默认上限**，通常为 20–50 条。

分页响应结构示例，`[...]` 表示省略的条目，并非可直接解析的完整 JSON：

```json
{
  "total": 150,
  "count": 20,
  "offset": 0,
  "items": [...],
  "has_more": true,
  "next_offset": 20
}
```

---

<a id="transport-options"></a>
## 传输方式

<a id="streamable-http"></a>
### Streamable HTTP

**适用场景**：远程服务器、Web 服务、多客户端接入。

在目标协议、SDK 和客户端支持相应能力的前提下，可通过 HTTP 实现双向通信，服务多个并发客户端，并向客户端发送通知；服务器可以部署为 Web 服务。典型选择包括同时服务多个客户端、部署云服务以及集成 Web 应用。

如果目标 MCP 协议版本已用 Streamable HTTP 替代旧的 HTTP+SSE 传输，应优先采用 Streamable HTTP。旧版 SSE 的弃用状态及兼容需求应按所用协议与客户端版本判断，不将原稿的弃用表述视为所有版本都适用的结论。

<a id="stdio"></a>
### stdio

**适用场景**：本地集成、命令行工具，以及单用户、单会话的使用方式。

通过标准输入/输出流通信，配置简单，无需配置网络，通常作为客户端的子进程运行。适合本地开发环境中的工具和桌面应用集成。

**日志要求**：stdio 服务器不得向 stdout 写入日志；应将日志写入 stderr，避免污染协议消息。

<a id="transport-selection"></a>
### 传输方式选型

| 维度 | stdio | Streamable HTTP |
|---|---|---|
| **典型部署** | 本地 | 远程 |
| **典型客户端数量** | 单客户端 | 多客户端 |
| **配置复杂度** | 较低 | 中等 |
| **通知与实时交互** | 按目标协议、SDK 与客户端能力核对 | 按目标协议、SDK 与客户端能力核对 |

此表用于典型部署选型。原稿将实时能力概括为 stdio 的“No”和 Streamable HTTP 的“Yes”，该概括不能作为协议能力的固定判定，也不能据此认定 stdio 不支持通知。

---

<a id="security-best-practices"></a>
## 安全最佳实践

<a id="authentication-and-authorization"></a>
### 身份认证与授权

**OAuth 2.1**：

- 在目标部署和协议版本适用时，采用安全的 OAuth 2.1 授权流程，并使用受认可证书颁发机构签发的证书保护相关网络连接。
- 处理请求前验证访问令牌。
- 只接受明确签发给本服务器的令牌，不能接受面向其他服务的令牌。

**API Keys**：

- 将 API key 存储在环境变量中，不写入代码。
- 服务器启动时校验密钥配置。
- 认证失败时提供清楚的错误信息，同时避免泄露凭据。

<a id="input-validation"></a>
### 输入校验

- 规范化并校验文件路径，防止目录遍历。
- 校验 URL 和外部标识符。
- 检查参数长度、大小和取值范围。
- 防止系统调用中的命令注入。
- 使用 Pydantic / Zod 等 schema 校验机制处理所有输入。

<a id="error-handling"></a>
### 安全相关错误处理

- 不向客户端暴露内部错误细节。
- 在服务器侧记录安全相关错误。
- 返回有帮助且不泄露敏感信息的提示。
- 发生错误后正确清理资源。

<a id="dns-rebinding-protection"></a>
### DNS 重绑定防护

对运行在本地的 Streamable HTTP 服务器：

- 启用 DNS 重绑定防护；具体配置方式以目标 SDK 版本为准。
- 校验所有入站连接的 `Origin` 请求头。
- 绑定到 `127.0.0.1`，避免不必要地监听 `0.0.0.0`。

---

<a id="tool-annotations"></a>
## 工具注解

使用注解帮助客户端理解工具行为。下表保留原稿列出的字段、类型与默认值；默认值及解释应与对应 MCP 规范和 SDK 版本核对，尤其要结合 `readOnlyHint` 理解破坏性与幂等性提示的适用条件。

| 注解 | 类型 | 原稿默认值 | 含义 |
|---|---|---|---|
| `readOnlyHint` | boolean | false | 工具不修改其运行环境。 |
| `destructiveHint` | boolean | true | 工具可能执行破坏性更新。 |
| `idempotentHint` | boolean | false | 使用相同参数重复调用不会产生额外效果。 |
| `openWorldHint` | boolean | true | 工具会与外部实体交互。 |

**注解仅是提示，不构成安全保证。客户端不应仅凭注解作出涉及安全的关键决策。**

---

<a id="error-handling-1"></a>
## 错误处理

- 协议层错误使用标准 JSON-RPC 错误码。
- 工具执行产生的业务错误放在工具结果对象中报告，避免误作协议层错误。
- 错误消息应具体、有帮助，并给出建议的下一步操作。
- 避免暴露内部实现细节。
- 在错误路径上正确释放资源。

以下保留原稿的错误结果示例。实际接入时，只有经过检查、适合向调用方展示的错误消息才应进入 `error.message` 的输出位置。

```typescript
try {
  const result = performOperation();
  return { content: [{ type: "text", text: result }] };
} catch (error) {
  return {
    isError: true,
    content: [{
      type: "text",
      text: `Error: ${error.message}. Try using filter='active_only' to reduce results.`
    }]
  };
}
```

---

<a id="testing-requirements"></a>
## 测试要求

实际开发阶段的测试应覆盖以下内容。本次文档整理未执行这些测试。

- **功能测试**：有效、无效输入下的行为是否正确。
- **集成测试**：与外部系统的交互是否符合预期。
- **安全测试**：认证、输入清理和限流是否有效。
- **性能测试**：负载与超时条件下的行为。
- **错误处理**：错误报告与资源清理是否正确。

---

<a id="documentation-requirements"></a>
## 文档要求

- 清楚说明全部工具及能力。
- 为每项主要功能提供至少 3 个可用示例，并说明其依赖和适用前提；未经实际验证的示例不得标为已通过验证。
- 说明安全注意事项。
- 列明必需权限与访问级别。
- 说明限流规则与性能特征。
