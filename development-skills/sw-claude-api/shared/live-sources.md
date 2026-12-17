# 官方文档入口

<!-- 已整理资料导航与读取说明。 -->

本文列出 Claude API 官方文档与 SDK 仓库，按当前任务选择页面。网址存在于本表不代表本次已经联网核验，模型、价格与功能支持以实际返回的现行文档为准。

<a id="how-to-fetch"></a>
## 获取方式

- 若会话提供 Claude Platform 文档 MCP，可优先使用其 `search_docs`、`get_doc`、`get_navigation` 和 `get_api_endpoint`。服务名应包含 `claude-platform`，不能把其他服务的同名工具当作该文档服务。
- 没有对应工具，或一次调用失败时，在已有联网授权内改用网页读取工具；必要时使用 HTTP 客户端。以 `.md` 结尾的文档地址可直接返回 Markdown，不因当前无某工具就认定网络被阻断。
- 只维护文件、无联网授权或访问受限时，使用本包资料，说明可能过时的范围，不循环重试或伪造读取结果。

<a id="claude-api-documentation-urls"></a>
## API 文档

<a id="models--pricing"></a>
### 模型与价格

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 模型概览 | `https://platform.claude.com/docs/en/about-claude/models/overview.md` | 准确 ID、上下文、价格及延迟比较 |
| 迁移入口 | `https://platform.claude.com/docs/en/about-claude/models/migration-guide.md` | 找到目标型号的迁移指南 |
| Fable 5.2 新特性 | `https://platform.claude.com/docs/en/models/fable-5-2/whats-new-fable-5-2.md` | Fable 5.2、Mythos 5.2 的能力、变化与可用范围 |
| Fable 5.2 提示策略 | `https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2.md` | effort、提前停止、授权、代码归属、进度、子代理、过度谨慎、旧指令与报告及应用顺序 |
| Fable 5 介绍 | `https://platform.claude.com/docs/en/about-claude/models/introducing-claude-fable-5.md` | Fable 5、Mythos 5 的能力、API 与发布阶段 |
| 价格 | `https://platform.claude.com/docs/en/about-claude/pricing.md` | 输入、输出及其他计费项目的当前费率 |
| 成本优化 | `https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence.md` | 缓存、批处理、effort、模型与多模型的每任务成本、预算和时间提示 |
| 降低延迟 | `https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-latency.md` | 所有适用优化手段及测量方法 |
| 发布记录 | `https://platform.claude.com/docs/en/release-notes/overview.md` | 带日期的模型、功能、参数与默认值变化 |
| 功能概览 | `https://platform.claude.com/docs/en/build-with-claude/overview.md` | 功能用途和平台范围 |

<a id="core-features"></a>
### 核心功能

| 主题 | 地址 | 重点核对 |
|---|---|---|
| Extended Thinking | `https://platform.claude.com/docs/en/build-with-claude/extended-thinking.md` | 参数、budget_tokens 适用条件与示例 |
| Adaptive Thinking | `https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking.md` | 配置、effort 与 Opus 5.5 示例 |
| Thinking 总览 | `https://platform.claude.com/docs/en/build-with-claude/thinking.md` | 各型号配置、关闭条件、Models API、display、beta、流式及进度行为 |
| Effort | `https://platform.claude.com/docs/en/build-with-claude/effort.md` | 等级、质量与成本、thinking，以及会话内两种修改方式 |
| 每消息 Effort | `https://platform.claude.com/docs/en/build-with-claude/effort-per-message.md` | system 消息结构、beta、位置、生效范围、错误与平台型号限制 |
| 工具调用 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview.md` | 定义、tool_choice 与结果处理 |
| 流式 | `https://platform.claude.com/docs/en/build-with-claude/streaming.md` | 事件、SDK 与使用方法 |
| 提示缓存 | `https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md` | 标记、TTL、预热限制、失效、并发时序、计费与示例 |
| 缓存诊断 | `https://platform.claude.com/docs/en/build-with-claude/cache-diagnostics.md` | 未命中原因及是否需要 beta |
| Preserved Thinking | `https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks.md` | 受检查的历史编辑、型号差异、失败结果与处理 |
| Fast Mode | `https://platform.claude.com/docs/en/build-with-claude/fast-mode.md` | 型号、平台、beta、访问、价格、计费 token、组合限制、限流、TTFT 与输出速度、缓存及回退 |
| 任务预算 | `https://platform.claude.com/docs/en/build-with-claude/task-budgets.md` | 计数范围、模型感知、支持范围及耗尽行为 |
| 会话内 system 消息 | `https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages.md` | 追加方法、型号、单轮消息及 beta、缓存影响 |

<a id="media--files"></a>
### 图片与文件

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 图片输入 | `https://platform.claude.com/docs/en/build-with-claude/vision.md` | 格式、大小、分辨率、token 成本与代码 |
| PDF 输入 | `https://platform.claude.com/docs/en/build-with-claude/pdf-support.md` | 能力、限制与示例 |

<a id="api-operations"></a>
### API 操作

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 创建消息 | `https://platform.claude.com/docs/en/api/messages/create.md` | 响应、usage、缓存与思考计数、停止原因及流式事件 |
| 批处理 | `https://platform.claude.com/docs/en/build-with-claude/batch-processing.md` | 端点、请求和结果获取 |
| Files API | `https://platform.claude.com/docs/en/build-with-claude/files.md` | 上传、下载、expires_in_seconds、引用、类型及旧 beta 迁移 |
| Token 计数 | `https://platform.claude.com/docs/en/build-with-claude/token-counting.md` | 接口及示例 |
| 限流 | `https://platform.claude.com/docs/en/api/rate-limits.md` | 各等级、各模型的限额 |
| Usage and Cost Analytics | `https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api.md` | 端点、beta、组织与平台凭据、维度过滤、时间粒度与范围、刷新延迟及旧报告迁移 |
| API 版本 | `https://platform.claude.com/docs/en/api/versioning.md` | 每个版本的迁移指南 |
| 错误 | `https://platform.claude.com/docs/en/api/errors.md` | 状态码、含义与重试 |
| Amazon Bedrock | `https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock.md` | 各语言 Mantle 客户端、模型前缀、鉴权、支持范围与区域 |
| Bedrock runtime | `https://platform.claude.com/docs/en/build-with-claude/claude-on-amazon-bedrock-legacy.md` | AnthropicBedrock 客户端、ID、全局／区域端点和不支持功能 |
| Claude Platform on AWS | `https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws.md` | AnthropicAWS 客户端、SigV4、凭据优先级、临时 key、工作区和区域 |
| AWS IAM | `https://platform.claude.com/docs/en/api/claude-platform-on-aws-iam-actions.md` | IAM 动作、资源 ARN 与策略 |
| Anthropic 托管 Google Cloud | `https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/anthropic-managed.md` | AnthropicGoogleCloud 客户端、凭据、设置与限制 |

<a id="opentelemetry"></a>
### OpenTelemetry

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 概览 | `https://platform.claude.com/docs/en/manage-claude/opentelemetry.md` | SDK 与 API 追踪范围、内容模式、限制及 token 计数 |
| SDK 追踪 | `https://platform.claude.com/docs/en/manage-claude/opentelemetry/sdk.md` | 本语言安装、provider、配置与环境变量 |
| API 追踪 | `https://platform.claude.com/docs/en/manage-claude/opentelemetry/api.md` | Admin API／Console 目标、工作区、traceparent、投递及错误 |
| 追踪目标 API | `https://platform.claude.com/docs/en/api/beta/organization/telemetry_destinations.md` | 创建、列表、修改、删除、测试、全部字段及 delivery_health |
| Span 参考 | `https://platform.claude.com/docs/en/api/opentelemetry/spans.md` | 名称、父子关系与所需属性 |

读取失败时使用 [opentelemetry.md](opentelemetry.md)。

<a id="admin-api-organization-management"></a>
### 组织管理

| 主题 | 地址 | 重点核对 |
|---|---|---|
| Admin API 指南 | `https://platform.claude.com/docs/en/manage-claude/admin-api.md` | 认证、SDK／CLI、成员、邀请和 key |
| Admin API 参考 | `https://platform.claude.com/docs/en/api/admin.md` | 端点、参数、响应与分页 |
| 工作区 | `https://platform.claude.com/docs/en/manage-claude/workspaces.md` | 创建、列表、归档与成员管理 |
| 限流报告 | `https://platform.claude.com/docs/en/manage-claude/rate-limits-api.md` | 组织／工作区端点与过滤 |
| WIF 管理 | `https://platform.claude.com/docs/en/manage-claude/wif-admin-api.md` | 服务账号、issuer 与 rule |
| 历史 Usage／Cost 报告 | `https://platform.claude.com/docs/en/manage-claude/usage-cost-api.md` | 仅 raw HTTP 的旧报告及平台范围 |

<a id="tools"></a>
### 工具

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 代码执行 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool.md` | 配置、文件、容器复用和响应 |
| 计算机操作 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool.md` | computer_toolset_20260801、configs、成员工具、批动作、toolset_name、支持与迁移 |
| Bash | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool.md` | schema、实现和执行边界 |
| 文本编辑 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/text-editor-tool.md` | 命令、schema 与实现 |
| 内存 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool.md` | 命令、目录和实现 |
| 工具搜索 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md` | 配置、场景与缓存 |
| 并行调用 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use.md` | 多调用语义、结果消息格式及关闭方式 |
| 程序化调用 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling.md` | PTC 配置、执行模型、代码中调用及收益条件 |
| 工具输入流式 | `https://platform.claude.com/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming.md` | 输入增量、支持范围、无效及不完整 JSON |
| Skills | `https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview.md` | 目录、入口格式和加载方式 |
| Skills API | `https://platform.claude.com/docs/en/build-with-claude/skills-guide.md` | /v1/skills 和旧 beta 的迁移 |

<a id="advanced-features"></a>
### 高级功能

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 结构化输出 | `https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md` | output_config.format、schema、语法编译与缓存 |
| 压缩 | `https://platform.claude.com/docs/en/build-with-claude/compaction.md` | 配置、触发方法、型号、beta 与流式 |
| Message Threads | `https://platform.claude.com/docs/en/build-with-claude/message-threads.md` | thread、回放、结束、保留期、缓存、价格、限流、SDK helper、兼容与数据保留 |
| 上下文编辑 | `https://platform.claude.com/docs/en/build-with-claude/context-editing.md` | 阈值、清理对象、最小清理量、缓存影响与配置 |
| 引用 | `https://platform.claude.com/docs/en/build-with-claude/citations.md` | 引用格式和实现 |
| 上下文窗口 | `https://platform.claude.com/docs/en/build-with-claude/context-windows.md` | 大小和 token 管理 |

<a id="managed-agents"></a>
### Managed Agents

本包概念文档或对应语言示例没有覆盖所需绑定、行为或 wire-level 细节时，查对应页面。

| 主题 | 地址 | 重点核对 |
|---|---|---|
| 概览 | `https://platform.claude.com/docs/en/managed-agents/overview.md` | agent、session、environment 和 vault 关系 |
| 快速开始 | `https://platform.claude.com/docs/en/managed-agents/quickstart.md` | 最小端到端设置与流式流程 |
| Agent 设置 | `https://platform.claude.com/docs/en/managed-agents/agent-setup.md` | 创建、更新、版本、归档与参数 |
| Outcome | `https://platform.claude.com/docs/en/managed-agents/define-outcomes.md` | 定义、评分与成功标准 |
| Session | `https://platform.claude.com/docs/en/managed-agents/sessions.md` | 生命周期、idle／terminated 与恢复 |
| Environment | `https://platform.claude.com/docs/en/managed-agents/environments.md` | cloud／网络、管理及复用 |
| 自托管沙箱 | `https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes.md` | self_hosted、环境 key、worker、poller、工具、CLI、Webhook 唤醒及内存同步 |
| 自托管安全 | `https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes-security.md` | 加固、网络出口、凭据与信任边界的职责 |
| 事件与流式 | `https://platform.claude.com/docs/en/managed-agents/events-and-streaming.md` | 事件、先开流、重连、去重和控制 |
| 工具 | `https://platform.claude.com/docs/en/managed-agents/tools.md` | 内置、自定义工具与结果协议 |
| 文件 | `https://platform.claude.com/docs/en/managed-agents/files.md` | 上传、挂载、作用域、输出列表和下载 |
| 网页工具限制 | `https://platform.claude.com/docs/en/managed-agents/tools-web-restrictions.md` | 域名过滤、allowed_hosts、Console 策略、错误及会话中修改 |
| 权限策略 | `https://platform.claude.com/docs/en/managed-agents/permission-policies.md` | always_allow／always_ask／auto、auto 的三种结果与事件字段 |
| 多代理 | `https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration.md` | 编排、子代理与结果交接 |
| 可观测性 | `https://platform.claude.com/docs/en/managed-agents/observability.md` | 日志、追踪和用量 |
| Webhook | `https://platform.claude.com/docs/en/managed-agents/webhooks.md` | 注册、HMAC、事件和投递 |
| GitHub | `https://platform.claude.com/docs/en/managed-agents/github.md` | 仓库资源、多仓库及 token 轮换 |
| MCP | `https://platform.claude.com/docs/en/managed-agents/mcp-connector.md` | agent 声明与会话凭据注入 |
| Vault | `https://platform.claude.com/docs/en/managed-agents/vaults.md` | 创建、凭据、轮换、刷新与归档 |
| Skills | `https://platform.claude.com/docs/en/managed-agents/skills.md` | 打包与加载 |
| Memory | `https://platform.claude.com/docs/en/managed-agents/memory.md` | 资源结构、作用域及生命周期 |
| 入门 | `https://platform.claude.com/docs/en/managed-agents/onboarding.md` | 首次设置、账号与区域前提 |
| 云容器 | `https://platform.claude.com/docs/en/managed-agents/cloud-containers.md` | 运行时、镜像、网络与存储 |
| 迁移 | `https://platform.claude.com/docs/en/managed-agents/migration.md` | 旧 API／preview 到新形态 |

<a id="anthropic-cli"></a>
### Anthropic CLI

`ant` 提供各 API 资源的终端入口。agent、environment、Skills、memory store、vault 和 deployment 可用版本化文件配合 `ant apply` 维护；session 等资源也可脚本调用或交互查看。详见 [anthropic-cli.md](anthropic-cli.md)。

| 主题 | 地址 | 重点核对 |
|---|---|---|
| CLI 快速开始 | `https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart.md` | 安装、认证、命令与首次请求 |
| ant apply | `https://platform.claude.com/docs/en/cli-sdks-libraries/cli/apply.md` | 各资源文件结构、类型推导、路径引用、claude-lock.json、dry-run／yes／force／prune／upgrade／lock-file 与 CI |
| session connect | `https://platform.claude.com/docs/en/cli-sdks-libraries/cli/sessions-connect.md` | 快捷键、调用许可、web 查看器及 URL／存活期 |
| 认证 | `https://platform.claude.com/docs/en/manage-claude/authentication.md` | API key、OAuth、WIF 及适用情形 |
| WIF | `https://platform.claude.com/docs/en/manage-claude/wif-reference.md` | 优先级、profile schema 和配置目录 |

<a id="claude-api-sdk-repositories"></a>
## 官方 SDK 仓库

未覆盖的类、方法、命名空间和字段应在对应语言仓库中确认，不从其他语言示例推断。Managed Agents 可搜索 `BetaManagedAgents`、`beta.agents`、`beta.sessions` 或本语言等价名称。

| SDK | 地址 | 查找范围 |
|---|---|---|
| Python | `https://github.com/anthropics/anthropic-sdk-python` | beta 命名空间、类与方法签名 |
| TypeScript | `https://github.com/anthropics/anthropic-sdk-typescript` | beta 命名空间、类与方法签名 |
| Java | `https://github.com/anthropics/anthropic-sdk-java` | builder、beta 类和签名 |
| Go | `https://github.com/anthropics/anthropic-sdk-go` | 类型、方法与事件 |
| Ruby | `https://github.com/anthropics/anthropic-sdk-ruby` | 模块、类与参数 |
| C# | `https://github.com/anthropics/anthropic-sdk-csharp` | NuGet 包、类型与方法 |
| PHP | `https://github.com/anthropics/anthropic-sdk-php` | 命名空间、字段与方法 |

各仓库的 examples/ 还提供 refusal fallback、状态与服务端 fallbacks 等示例。获取本语言准确写法，不凭 JSON 形状猜 SDK 绑定。

<a id="sdk-major-version-upgrade-guides"></a>
### SDK 大版本升级

包自身的大版本升级查官方迁移说明；本包按语言提供的 sdk-upgrade.md 负责执行流程。存在分歧时以适用版本的官方指南为依据。

| SDK | 地址 | 查找范围 |
|---|---|---|
| Python 0.x → 1.x | `https://github.com/anthropics/anthropic-sdk-python/blob/main/MIGRATION.md` | 全部破坏性变化、修改前后代码、最低 Python 版本和升级命令 |

<a id="fallback-strategy"></a>
## 读取受阻

请求失败或地址变化时，改用本包语言资料并说明日期及未确认范围；必要时提供官方入口供用户核实。不重复发起同类失败请求，也不将未读取到的页面说成已验证。
