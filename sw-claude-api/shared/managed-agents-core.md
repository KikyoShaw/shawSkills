<a id="managed-agents---core-concepts"></a>
# Managed Agents：核心概念

<a id="architecture"></a>
## 架构

Managed Agents 围绕四个概念组织：

| 概念 | 端点 | 含义 |
|---|---|---|
| **Agent** | `/v1/agents` | 持久化、有版本的能力与角色配置：模型、system prompt、工具、MCP servers、skills。**启动 session 前必须存在。** |
| **Session** | `/v1/sessions` | 有状态的交互，引用已有 agent ID、环境和初始指令，产生事件流 |
| **Environment** | `/v1/environments` | 容器配置模板 |
| **Container** | N/A | 执行 bash、文件操作、代码等**工具**的隔离计算实例。agent 循环在 Anthropic 编排层，通过工具调用操作容器 |

```
                       +-------------------------------------+
                       |  Anthropic orchestration layer      |
Agent (config) ------->|  (agent loop: Claude + tool calls)  |
                       +--------------+----------------------+
                                      | tool calls
                                      v
Environment (template) --> Container (tool execution workspace)
                                 |
                         Session -+
                                 +-- Resources (files, repos, memory stores - attached at startup)
                                 +-- Vault IDs (MCP credential references)
                                 +-- Conversation (event stream in/out)
```

> **先创建 agent。** session 按 ID 引用已有 agent；`model`、`system`、`tools` 配在 agent 上，单个 session 可覆盖部分字段，见下文。流程从 `POST /v1/agents` 开始。

---

<a id="session-lifecycle"></a>
## Session 生命周期

```
rescheduling -> running <-> idle -> terminated
```

| 状态 | 含义 |
|---|---|
| `idle` | 当前工作停止，可能等待 `user.message`，也可能等 `user.custom_tool_result`、`user.tool_confirmation`，或因达到预算而暂停；查看 `stop_reason` 区分 |
| `running` | 已开始执行，agent 正在工作 |
| `rescheduling` | 可重试错误后重新调度，等待编排系统接手 |
| `terminated` | 不可逆、不可再使用；**可能正常完成，也可能不可恢复错误**。单看此状态不能认定失败，需获取 session 详情 |

- `running`、`idle` 可发事件并按序排队。例外：`requires_action` 或 `budget_reached` 只接受 **settle events**，即解决已有工作的 `user.tool_confirmation`、`user.tool_result`、`user.custom_tool_result`、`user.interrupt`，不能开始新工作；见预算部分。
- 新事件使 `idle → running`，完成后回 `idle`。
- 错误通过 `session.error` 事件呈现，不是单独状态值。

每个 session 的 Console trace 为 `https://platform.claude.com/workspaces/{workspace}/sessions/{session_id}`。创建后立即打印，便于实时看工具和消息。**`{workspace}` 是 API key 所属工作区**，只有组织的 Default 工作区才用 `default`。session 响应没有 workspace 字段，Console 也没有工作区无关路由；非默认工作区使用 Console 地址栏里的 ID，或将其与 API key 一起作为配置。错用 `default` 会显示 **Session not found**，页面 **Search workspaces** 可定位，但不会自动重定向。

<a id="built-in-session-features"></a>
### 内置能力

- **上下文压缩**：接近上限时自动压缩历史，持续交互。
- **提示词缓存**：复用历史 token，降低处理时间和成本。
- **扩展思考**：默认开启；`agent.thinking` 只提示进度，不含思考正文。

<a id="session-operations"></a>
### Session 操作

| 操作 | 说明 |
|---|---|
| 列表/获取 | 分页列表或按 ID 获取 |
| 更新 | 可改 `title`、`metadata`、会话级 `agent.tools` / `agent.mcp_servers`；`budget` 只能更改或移除；`vault_ids` 仅创建时可设，更新会拒绝 |
| 归档 | 只读，不可撤销 |
| 删除 | 永久删除 session、事件历史、容器和 checkpoints |

这些管理/查看操作通常从终端执行，见 `shared/anthropic-cli.md`：

```sh
ant beta:sessions list --transform '{id,title,status,created_at}' --format jsonl
ant beta:sessions retrieve --session-id "$SID"
ant beta:sessions:events stream --session-id "$SID"   # watch events live
ant beta:sessions archive  --session-id "$SID"
ant beta:sessions delete   --session-id "$SID"
```

---

<a id="sessions"></a>
## Sessions

session 是 agent 在某个环境中的运行实例。

<a id="session-object"></a>
### Session 对象

| 字段 | 类型 | 说明 |
|---|---|---|
| `type` | string | 固定 `"session"` |
| `id` | string | 唯一 ID |
| `title` | string | 可读标题 |
| `status` | string | `idle`、`running`、`rescheduling`、`terminated` |
| `created_at` | string | ISO 8601 时间 |
| `updated_at` | string | ISO 8601 时间 |
| `archived_at` | string | 可为 null 的 ISO 8601 时间 |
| `environment_id` | string | 环境 ID |
| `agent` | object | agent 配置 |
| `resources` | array | 文件、仓库、memory store |
| `metadata` | object | 用户键值，最多 8 个键 |
| `usage` | object | 累计 token、`server_tool_use`（web search/fetch 次数）、`list_cost`（公开标价计量的 `{amount, currency}`，amount 为最小货币单位即美分的整数字符串）、`active_seconds`（至少一个 thread 工作的时间，并发重叠只算一次） |
| `budget` | object | 创建时设置的消费上限，见预算部分 |
| `stats` | object | 时间统计；`stats.active_seconds` 累加各 thread 时间，与 `usage.active_seconds` 不同 |

<a id="creating-a-session"></a>
### 创建 session

先通过 `agents.create()` 创建可复用的 agent，再引用它：

```ts
// 1. Create the agent (reusable, versioned)
const agent = await client.beta.agents.create(
  {
    name: "Coding Assistant",
    model: "claude-opus-5-5",
    system: "You are a helpful coding agent.",
    tools: [
      {
        type: "agent_toolset_20260401",
        default_config: { permission_policy: { type: "auto" } },
        configs: [
          { name: "web_fetch", enabled: false },
          { name: "web_search", enabled: false },
        ],
      },
    ],
  },
);

// 2. Start a session that references it
const session = await client.beta.sessions.create(
  {
    agent: agent.id,  // string shorthand -> latest version. Or: { type: "agent", id: agent.id, version: agent.version }
    environment_id: environmentId,
    title: "Hello World Session",
  },
);
```

> 本地开发生成的代码应带 `print` / `console.log` 输出 `https://platform.claude.com/workspaces/{workspace}/sessions/{session.id}`。`default` 仅用于 Default 工作区，否则从 Console 或配置取 workspace ID；响应不含该字段。

**创建参数：**

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `agent` | string or object | 是 | `"agent_abc123"` 最新版；`{type: "agent", id, version}` 固定版；`{type: "agent_with_overrides", id, version?, ...}` 单会话覆盖 `model`、`system`、`tools`、`mcp_servers`、`skills` |
| `environment_id` | string | 是 | 环境 ID |
| `title` | string | 否 | 日志/面板中的可读名称 |
| `resources` | array | 否 | 启动挂载文件、仓库、store；store 仅创建时附加，不能 `resources.add()` |
| `initial_events` | array | 否 | 创建时按序发送事件，把 create 与首次 send 合为一次调用 |
| `vault_ids` | array | 否 | `vlt_*`，MCP 自动刷新凭证及出站替换的环境变量 secret，见 tools 文档 |
| `budget` | object | 否 | `{type: "limit", max_list_cost: {amount, currency}}` 硬性金额上限；仅创建时可添加，之后只能更改/移除 |
| `metadata` | object | 否 | 用户键值 |

<a id="seeding-a-session-with-initial_events"></a>
#### 通过 `initial_events` 启动

不提供 `initial_events` 时仅注册 `idle` session，不执行任务；首次需要沙箱时才配置容器。传**非空数组**会在同一调用启动循环，session **直接创建为 `running`，不会先经过 `idle`**。不要等待 `idle → running` 来判断是否开始，应看创建响应 `status`。

```python
session = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=ENVIRONMENT_ID,
    initial_events=[
        {"type": "user.message", "content": [{"type": "text", "text": "Review the auth module."}]},
    ],
)
```

- 仅接受 **`user.message`、`user.define_outcome`**，最多 **50** 个；还没有 agent 回合，所以拒绝工具结果类事件；没有可停止的回合，所以拒绝 `user.interrupt`。与 deployment 不同，session 的 `initial_events` **不接受 `system.message`**。
- 响应返回前，所有事件按列表顺序验证、持久化并分配服务端 ID，内容规则与 send-events 端点一致。
- **创建响应不回显事件**。需要 ID 时调用 `sessions.events.list(session.id)`。
- **全有或全无**：任何事件无效都拒绝整个请求，不创建 session。空数组等于省略。
- 超过一个 `user.define_outcome`、outcome 缺 `rubric`、整个列表超过 100 个 file-sourced `document` 内容块均 400；请求体超过 32 MB 返回 413。

因此 outcome session 可在 `initial_events` 中传一个 `user.define_outcome` 一次完成，见 `shared/managed-agents-outcomes.md`。

**agent 配置字段，传给 `agents.create()`：**

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | 是 | 1–256 字符名称 |
| `model` | string or object | 是 | 模型 ID，或含 `id`、`speed`、`effort`、`inference_geo` 的对象 |
| `system` | string | 否 | 行为提示词，最多 100K 字符 |
| `tools` | array | 否 | 内置 `agent_toolset_20260401`、`mcp_toolset`、自定义客户端工具三类，最多 256 |
| `mcp_servers` | array | 否 | 如 GitHub、Asana 等连接，最多 20，名称唯一，见 tools 文档 |
| `skills` | array | 否 | 按需逐步加载的专业上下文，最多 500，见 tools 文档 |
| `description` | string | 否 | 最多 2048 字符 |
| `multiagent` | object | 否 | `{type: "multiagent_20261001", subagents: {type: "enabled", predefined_agents: [...]}, workflows: {type: "enabled"}}`；名单和动态 workflow（除非禁用默认开启，需运行触发 system-prompt 说明），见 multiagent 文档 |
| `metadata` | object | 否 | 最多 16 对，键 <=64 字符，值 <=512 字符 |

<a id="session-budgets"></a>
### Session 预算

预算是创建时可选的硬性消费上限。平台持续按**公开标价**计算 session 的 **list cost**，累计达到上限后不再发起新模型请求。达到预算时 **`idle`，`stop_reason: budget_reached`**；不终止，历史与沙箱保留，更改或移除预算会自动恢复工作。

```python
session = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=ENVIRONMENT_ID,
    budget={
        "type": "limit",
        "max_list_cost": {"amount": "2500", "currency": "USD"},  # minor units: "2500" = $25.00
    },
)
```

- `type` 固定 `"limit"`。`amount` 是**最小货币单位美分的整数字符串**，大于 0、无前导零。`"2500"` 表示 $25.00，`"50"` 表示 50 美分；用字符串避免浮点舍入，`"25.00"` 会拒绝。currency 用大写 ISO-4217，**仅支持 `USD`**。
- **计入内容**：各实际服务模型的标价 token、每 1000 次 $10 的 web search、每小时 $0.08 的运行时间。list cost 不等于合同价，有折扣时实际账单可能较低。
- **每次请求前检查**：越过上限的那次请求仍会完成，所以每个运行 thread 最多额外消耗一次模型请求。它限制新增工作，不是精确瞬停。
- `list_cost` 显示值**四舍五入到美分**，执行检查用精确金额；显示值可偏差半美分，显示等于上限不一定已暂停。以 `budget_reached` 或 `user.message` 的 400 为准。
- **只可创建时添加**。原本无预算的 session 后加会 400。更新只能**改上限**（可高可低，但必须严格大于已消耗 list cost，否则 `budget.max_list_cost must be greater than the session's consumed list cost`）或**移除**（`budget: null`；`session.updated` 带 `budget: null`）。暂停时消费通常略超旧上限，新值依据 `usage.list_cost`。**移除不可逆，不能重加**；需要持续限制就更改而非移除。
- **到上限仅接受 settle events**：`user.tool_confirmation`、`user.tool_result`、`user.custom_tool_result`、`user.interrupt`。所有 thread 都因预算暂停时，interrupt 被接受但忽略，不入历史、不改变状态。`user.message` 等新工作会 400，错误列出允许类型。任何事件都不能恢复，只有改/移除预算能恢复。
- **多 agent 共用一个预算**，无 thread 独立上限；各 thread 独立暂停，按各自模型计价。待确认动作优先：一个 thread `requires_action`、另一个 `budget_reached` 时，session 汇总为 `requires_action`，照常回传 settle event。
- **无公开标价模型不能设预算**：agent、名单成员或 advisor 使用未定价模型，带预算创建会 400；运行中若出现这种消费，预算更改会拒绝，需移除预算才恢复。
- 流事件见 `shared/managed-agents-events.md` 的预算部分，包含 `session.usage`。
- deployment 也可携带预算，复制给每次新 session；其预算可移除后再加，与 session 不同，见计划文档。

> Session budget 是平台执行、以美元计价的单会话上限；Messages API 的 `task_budget` 是以 token 计价、帮助模型规划循环的建议预算，两者不同。

---

<a id="agents"></a>
## Agents

agent 是持久化、有版本的配置。创建一次，每次 session 按 ID 引用。

<a id="agent-object"></a>
### Agent 对象

API 为**扁平结构**；`model`、`system`、`tools` 等为顶层字段，不包在 `agent:{}`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | 是 | 可读名称 |
| `model` | string or object | 是 | 模型 ID 或 `{id, speed?, effort?, inference_geo?}` |
| `system` | string | 否 | system prompt |
| `tools` | array | 否 | 内置/MCP/自定义工具 |
| `mcp_servers` | array | 否 | MCP 连接 |
| `skills` | array | 否 | 最多 500 个引用 |
| `description` | string | 否 | 描述 |
| `multiagent` | object | 否 | subagents、动态 workflows、advisor，见 multiagent 文档 |
| `metadata` | object | 否 | 任意键值 |

<a id="lifecycle-create-once-run-many-update-in-place"></a>
### 生命周期：创建一次，多次运行，原地更新

```
+- setup (once) ---------+     +- runtime (every invocation) -+
| agents.create()        |     | sessions.create(             |
|   -> store agent_id    | ---> |   agent={type:..., id: ID}   |
|     in config/env/db   |     | )                            |
+------------------------+     +------------------------------+
```

每次脚本、请求或 cron 都执行 `agents.create()` 是反模式：累积孤立对象、增加延迟、失去版本管理。把创建移到一次性 setup，持久化 ID。

> **推荐文件加 `ant apply`。** CLI 管理 agent/environment 等相对静态的控制面资源，文件进版本控制、手动或 CI 同步；SDK 驱动每次任务的 session 数据面。文件布局、`claude-lock.json` 和 CI 见 `shared/anthropic-cli.md` 的版本控制部分。SDK 创建适合程序化配置，人工维护优先文件。

<a id="effort-on-the-agent-model"></a>
### agent 模型的 effort

对象形式 `{"id": "claude-opus-5-5", "effort": "high"}`。effort 接受 `low`、`medium`、`high`、`xhigh`、`max` 字符串或 `{"type": "high"}` 对象。create/update 响应回显对象形式，并补未写模型字段的默认值。

> 单 session 覆盖 `model` 会**整体替换模型对象**，不会继承原 effort。要固定 effort 必须写入 override 的 model；不支持的等级 400，省略则采用该模型默认等级。

fast mode 同样写在对象中：`{"id": "claude-opus-5-5", "speed": "fast"}`。

<a id="pinning-inference-geography-inference_geo"></a>
### 固定推理地域 `inference_geo`

`{"id": "claude-opus-5-5", "inference_geo": "us"}` 接受 `"us"`、`"global"`。Managed Agents 始终放在 `model` 内，不同于 Messages API 的顶层参数。未设置时每次请求跟随当时工作区默认地域。

- **各阶段都验证**：保存 agent、创建 session、每次回合都检查 workspace `allowed_inference_geos`。工作区收窄允许列表后，既不允许新建，也会让**已有 session 拒绝后续回合**；不存在旧配置豁免。
- 不支持地域固定的模型设置后 400。
- **session 生命周期内不能改变**。在 agent 上设置，或创建时通过 model override 设置/清除。
- **多 agent 名单地域一致**：协调者和所有名单成员必须同值或都未设置，见 multiagent 文档。
- override 中的 `inference_geo` 会生效；整体替换时若省略则清除该 session 的 agent pin，改用工作区默认。

<a id="versioning"></a>
### 版本管理

`POST /v1/agents/{id}` 更新实际改变配置时创建不可变版本；版本为从 1 开始的递增整数，未改变则返回当前版本。历史只追加，不能修改旧版本。

**更新的 `version` 可选**，可用于乐观并发控制：

| `version` | 行为 | 场景 |
|---|---|---|
| 传入且 >=1 | 与当前版本不符返回 409，**即使传入字段已经等于现值**；重读后重试 | 交互操作的推荐默认 |
| 省略 | 无条件更新，后写静默覆盖并发更新，双方都不报错 | 完全拥有该 agent 的自建同步循环，如 CI 用 `agents.update()` 推送文件定义 |

**更新语义**：省略字段保留；标量 `model`、`system`、`name`、`description` 替换。`system`、`description` 可 `null` 清空，`model`、`name` 不可。数组 `tools`、`mcp_servers`、`skills` 整体替换，`null` 或 `[]` 清空。**提供 model 对象时只有 effort 特殊**：ID 不变且省略 effort 则保留原等级；ID 改变则省略 effort 重置为新模型默认。其他模型字段随对象替换，**提供 model 却省略 inference_geo 会清除 pin**。

版本用于：固定已知可靠配置以复现；更新不影响运行中 session；回归时让新 session 固定旧版。session 引用省略 version 或使用字符串简写时，取创建时最新版本；显式 `{type: "agent", id, version: N}` 则固定。

create/update 返回 `version`，应与 `agent_id` 一起保存。现有 agent 最新版取 `GET /v1/agents/{id}` 的 `.version`。同一角色改进提示词或工具时更新；用途/人格不同才新建，可用“仍会起同一个 name 吗”判断。

<a id="agent-endpoints"></a>
### Agent 端点

| 操作 | 方法 | 路径 |
|---|---|---|
| 创建 | `POST` | `/v1/agents` |
| 列表 | `GET` | `/v1/agents` |
| 获取 | `GET` | `/v1/agents/{id}` |
| 更新 | `POST` | `/v1/agents/{id}` |
| 归档 | `POST` | `/v1/agents/{id}/archive` |

> **归档永久生效**：只读，已有 session 继续，新 session 不能引用，不能 unarchive。agent 没有 `delete`，归档就是终态，不作为常规清理。

<a id="using-an-agent-in-a-session"></a>
### 在 session 中引用 agent

字符串取最新版，对象可固定版本：

```python
# String shorthand - uses the agent's latest version
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment_id,
)

# Or pin to a specific version (int)
session = client.beta.sessions.create(
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    environment_id=environment_id,
)
```

<a id="override-agent-configuration-for-a-session"></a>
### 单个 session 覆盖 agent 配置

第三种形式 `agent_with_overrides` 只替换本次 session 的部分配置，不增加 agent 版本。传 `id`、可选 `version`（省略取最新），再传 `model`、`system`、`tools`、`mcp_servers`、`skills` 中所需字段。

```python
session = client.beta.sessions.create(
    agent={
        "type": "agent_with_overrides",
        "id": agent.id,
        "model": "claude-opus-5-5",   # replace the agent's model for this session
        "system": None,           # clear the system prompt for this session
    },
    environment_id=environment_id,
)
```

三态规则：

- **省略**：继承所引用版本。
- **`null`，列表也可 `[]`**：清空。`system`、`skills` 完整适用；三项例外：`model: null` 返回 400 `agent_model_required`；有效 skills 非空时清 tools 会 400（skills 依赖 `read`）；有效 tools 仍有引用原 server 的 `mcp_toolset` 时清 `mcp_servers` 会 400，应同请求覆盖 tools 去掉引用。
- **有值**：**整体替换，不合并**。tools 要列全本 session 所需工具；model 对象不会继承 effort，省略即用模型默认，不支持等级 400。model 中 inference_geo 生效，省略则清除原 pin，采用工作区默认；创建时仍按 `allowed_inference_geos` 验证。

这些覆盖不改 agent 资源、不新增版本。响应 `agent` 是覆盖后配置，`id`、`version` 仍指向基础 agent 以便追溯。多 agent 中覆盖作用于协调者及其 `{type: "self"}` 副本，ID 引用的名单成员保留自己的配置，见 multiagent 文档。

<a id="updating-the-agent-configuration-mid-session"></a>
### session 中途更新配置

`sessions.update()` 可改已有 session 的 `agent.tools`、`agent.mcp_servers`，包括策略和 web 工具 `allowed_domains`、`blocked_domains` 等，更新后的域名表作用于余下 session（见 tools 文档）。属于会话覆盖，不改 agent、不创建版本。数组**整体替换**：保留工具集 `default_config`、`configs`，否则策略回 `always_allow`，web 工具重新开启。追加工具时先 GET、修改、POST。session 必须 `idle`，运行中先 interrupt。**vault_ids 仅创建时可设**：SDK 虽有更新参数，API 会以 “Not yet supported” 拒绝。

agent 配置里只有 tools、mcp_servers 能中途改；model、system、skills 不同要在创建时 `agent_with_overrides`。title、metadata、budget 按前面的独立规则更新。模型配置（含 inference_geo）和配置的 system 在整个 session 固定，但可用 `system.message` 在回合间**追加 system 上下文**，见事件文档。

```python
client.beta.sessions.update(
    session.id,
    agent={
        "tools": [
            {
                "type": "agent_toolset_20260401",
                "default_config": {"permission_policy": {"type": "auto"}},
                "configs": [
                    {"name": "web_fetch", "enabled": False},
                    {"name": "web_search", "enabled": False},
                ],
            },
            {"type": "mcp_toolset", "mcp_server_name": "linear"},
        ],
        "mcp_servers": [{"type": "url", "name": "linear", "url": "https://mcp.linear.app/sse"}],
    },
)
```
