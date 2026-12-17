<a id="managed-agents---overview"></a>
# Managed Agents：总览

Managed Agents 为每个 session 配置一个容器作为工作区。agent 循环在 Anthropic 编排层运行，容器负责执行工具：bash、文件操作和代码。先创建持久化的 **Agent** 配置（模型、system prompt、工具、MCP servers、skills），再启动引用它的 **Session**。session 向客户端发送事件流，客户端回传用户消息和工具结果。

<a id="warning-the-mandatory-flow-agent-once---session-every-run"></a>
## 必须遵循：Agent 创建一次，Session 每次运行创建

**agent 单独存储是为了版本管理。** 每次产生配置变化的更新都会创建新的不可变版本；session 创建时固定版本。因此可修改提示词、增加工具而不影响正在运行的 session，也可回退或并行比较版本。每次运行重新 `agents.create()` 会破坏这种复用方式。

每个 session 都引用已存在的 `/v1/agents` 对象。创建一次、保存 ID、跨运行复用。

| 步骤 | 调用 | 频率 |
|---|---|---|
| 1 | `POST /v1/agents`：`model`、`system`、`tools`、`mcp_servers`、`skills` 放在这里 | **一次**，保存 `agent.id` 和 `agent.version` |
| 2 | `POST /v1/sessions`：`agent: "agent_abc123"` 或 `{type: "agent", id, version}` | **每次运行**；字符串简写使用最新版本 |

不要把 `model`、`system`、`tools` 作为 `sessions.create()` 顶层字段。它们属于 `agents.create()`。仅针对某个 session 更改时，见 `shared/managed-agents-core.md` 的单会话覆盖部分。

**生成代码时分开初始化和运行。** `agents.create()` 放在 setup 脚本或 `if agent_id is None:` 保护块中。每次调用都创建 agent 会积累孤立资源并增加延迟。推荐将 agent 定义保存为版本控制文件，通过 `ant apply` 同步并在 `claude-lock.json` 记录 ID（`shared/anthropic-cli.md`）；也可用保护式 setup 把 ID 存到配置、环境变量或 secrets manager。每次运行只加载 ID，再 `sessions.create()`。

**修改已有 agent 用 `POST /v1/agents/{id}`。** 使用 `ant apply` 管理的资源应编辑文件后重跑；绕过文件修改会让下次 apply 拒绝执行。配置有变化才增加版本；运行中 session 保持原版本，新 session 采用最新或显式固定版本（`shared/managed-agents-core.md` 的版本管理部分）。只改一个已有 session 的 `tools`、`mcp_servers` 可用 `sessions.update()`；`vault_ids` 只能创建时附加，见同文件的会话中途配置更新部分。

<a id="beta-headers"></a>
## Beta 请求头

Managed Agents 处于 beta，SDK 自动设置对应头：

| Beta 头 | 启用范围 |
|---|---|
| `managed-agents-2026-04-01` | Agents、Environments、Sessions、Events、Session Resources、Session Threads、Outcomes、Multiagent、Vaults、Credentials、Deployments |
| `agent-memory-2026-07-22` | Memory Stores；memory store 端点用它替代 `managed-agents-2026-04-01` |

SDK 的 `client.beta.{agents,environments,sessions,vaults,deployments,deployment_runs}.*` 自动加 `managed-agents-2026-04-01`；`client.beta.memory_stores.*` 自动加 `agent-memory-2026-07-22`。**memory store 请求不要同时发送两者，否则 400**；将 store 挂到 session 是 session 请求，仍用 Managed Agents 头。Files、Skills API 已正式发布，不需要 beta 头；保留 `files-api-2025-04-14` 或 `skills-2025-10-02` 仍可调用，但返回旧 beta 响应形状。**session 文件列表例外**：`scope_id` 需要 `managed-agents-2026-04-01`，`client.beta.files` 不会自动添加；在 `client.beta.files.list({scope_id: session.id})` 显式传 `betas: ["managed-agents-2026-04-01"]`。原始 HTTP 同样发该头；CLI 用 `ant beta:files list --scope-id` 并加 `--beta managed-agents-2026-04-01`。见 `shared/managed-agents-environments.md` 的输出文件部分。

<a id="reading-guide"></a>
## 阅读路由

| 用户目标 | 阅读文件与关键机制 |
|---|---|
| 从零配置 agent | `shared/managed-agents-onboarding.md`：引导采访，然后生成代码 |
| 按名称使用 Console 模板 | `shared/managed-agents-onboarding-from-quickstart.md`；模板在 `shared/managed-agents-quickstarts/` |
| 按页面描述配置 | `shared/managed-agents-onboarding-from-url.md`：读取页面、写 `agents/<agent-name>/`、`ant apply` |
| 理解 API | `shared/managed-agents-core.md` |
| 查全部端点 | `shared/managed-agents-api-reference.md` |
| 创建 agent（首要前提） | `shared/managed-agents-core.md` 的 Agents 部分及语言文档 |
| 更新、固定 agent 版本 | `shared/managed-agents-core.md` 的版本管理：更新已有资源 |
| 创建 session | `shared/managed-agents-core.md` 与 `{lang}/managed-agents/README.md`；cURL/C# 用 `curl/managed-agents.md` |
| 配置工具和权限 | `shared/managed-agents-tools.md` |
| 开关 web 工具、限制站点、搜索本地化、限制抓取量 | `shared/managed-agents-tools.md` 的 Agent Toolset、web 设置：`configs` 上的 `enabled`、`allowed_domains`、`blocked_domains`、`user_location`、`max_content_tokens`；limited 环境还受 `allowed_hosts` 限制，见 `shared/managed-agents-environments.md` |
| 配置 MCP | `shared/managed-agents-tools.md` 的 MCP Servers |
| 订阅事件、处理 tool_use | `shared/managed-agents-events.md` 与语言文档 |
| 通过 webhook 接收状态变化 | `shared/managed-agents-webhooks.md`：Console 注册、HMAC 验签、精简通知后取资源 |
| 定义 outcome 与 rubric 迭代 | `shared/managed-agents-outcomes.md`：`user.define_outcome`、grader、`span.outcome_evaluation_*` |
| 多 agent、子 agent、thread | `shared/managed-agents-multiagent.md`：agent 上 `multiagent: {type: "multiagent_20261001", subagents: {...}, workflows: {type: "enabled"}}`、运行触发 system-prompt 说明、threads、转发确认 |
| 配置环境 | `shared/managed-agents-environments.md` 与语言文档 |
| 在自有基础设施/VPC 执行工具 | `shared/managed-agents-self-hosted-sandboxes.md`：`config:{type:"self_hosted"}`、`ANTHROPIC_ENVIRONMENT_KEY`、`EnvironmentWorker.run()`、`ant beta:worker poll` |
| 上传文件、挂仓库 | `shared/managed-agents-environments.md` 的 Resources |
| 跨 session 持久记忆 | `shared/managed-agents-memory.md`：store、resource、precondition、版本/redact；自托管另看 `shared/managed-agents-self-hosted-sandboxes.md` 的 Memory stores，SDK worker 同步本地副本 |
| 无代码查看 transcript、工具统计、成本、thread | `shared/managed-agents-events.md` 的 Console viewer；事件深链 `?event={event_id}` |
| 版本控制 agent/environment/skill 文件、CLI 操作 | `shared/anthropic-cli.md`：`ant apply`、`claude-lock.json`、`--transform`、`@file` |
| 存 MCP、CLI、SDK 凭证 | `shared/managed-agents-tools.md` 的 Vaults：`mcp_oauth`、`static_bearer`、`environment_variable` |
| 调需 secret 的非 MCP API/CLI | Vault `environment_variable` 出站替换；不适用时用 `shared/managed-agents-client-patterns.md` 模式 9，自定义工具把 secret 留在宿主 |
| cron 周期运行 | `shared/managed-agents-scheduled-deployments.md`：deployment、run、暂停/自动暂停 |
| session 硬性美元预算 | `shared/managed-agents-core.md` 的 Session budgets：`budget`、`budget_reached`、更改/移除以恢复；deployment 预算见计划文档 |
| 固定推理地域 | `shared/managed-agents-core.md`：agent `model.inference_geo`、单 session 覆盖、名单模型统一约束 |
| 从仓库加载 skills | `shared/managed-agents-tools.md`：session 启动发现根 `.claude/skills` |
| 分阶段后台并行处理大量文档、来源 | `shared/managed-agents-multiagent.md` 的动态 workflows：所有团队可用，`workflows: {type: "enabled"}` 可与名单组合，system-prompt 触发说明、`workflow_run.*`、完成判断、带运行时 interrupt |
| 优化 workflow 成本、速度、效果 | 先读 `shared/managed-agents-multiagent.md` 中 agent 实际编写的 workflow，再修改 |
| session 中途咨询 advisor | `shared/managed-agents-multiagent.md` 的 Advisor：`multiagent` 内 `advisor: {type: "enabled", model}`、咨询 thread、明文/脱敏交付 |

<a id="common-pitfalls"></a>
## 常见陷阱

- **先有 agent，再创建 session。** session 必须引用已有 agent ID。`model`、`system`、`tools`、`mcp_servers`、`skills` 是 `POST /v1/agents` 顶层字段。
- **agent 创建一次并复用。** 配置变化时更新已有 ID，产生新版本；session 可固定版本保证复现。
- **MCP 鉴权通过 vault。** agent 的 `mcp_servers` 只声明 `{type, name, url}`；凭证存 `client.beta.vaults.credentials.create`，session 用 `vault_ids` 附加。OAuth 使用 refresh token 自动刷新。非 MCP 的 `environment_variable` 在出站替换；沙箱只看到占位符，除非服务回传 secret。
- **首次运行前核对资源。** 每个任务动作都有工具/MCP，每个 server 有凭证，文件已挂载，主机可达，必要上下文齐全。见 `shared/managed-agents-onboarding.md` §4 的静默可行性检查。
- **实时输出用事件流**：`GET /v1/sessions/{id}/events/stream`。
- **SSE 不重放，重连要合并历史。** 待处理 `agent.tool_use`、`agent.mcp_tool_use`、`agent.custom_tool_use` 在断流期间出现，客户端若不回传确认或结果，会使 session 卡在 idle。每次重连先开 stream，再取 `/events` 历史，按事件 ID 去重，继续处理。见事件文档的重连部分。
- **HTTP 读超时不是总时限。** `requests timeout=(c, r)`、`httpx.Timeout(n)` 每收到数据会重置读取计时，滴流可无限占用；原始 HTTP 要以 `time.monotonic()` 管总时限并显式退出。优先用 SDK 的 `sessions.events.stream()`、`sessions.events.list()`。
- **消息按序排队。** `running`、`idle` 都可发送，无需等上一条回复。但等待客户端动作的 `stop_reason: requires_action` 只接受用于结束等待的事件，`user.message` 会 400；`budget_reached` 同样受限，需更改或移除预算才能恢复，见 core 预算部分。
- **环境类型为 `cloud` 或 `self_hosted`。** 前者由 Anthropic 运行容器，后者把工具执行移到自有基础设施。
- **归档不可撤销。** agent/environment/session/vault/credential 归档后只读；memory store 归档后禁止写入，具体可读范围见 memory 文档。新 session 不能引用归档 agent、environment、store；已有 session 可继续，但不能写回归档 store。**只有用户明确要求时才归档或删除**，不要作为常规清理。
