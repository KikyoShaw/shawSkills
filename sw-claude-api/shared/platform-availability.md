<a id="platform-availability"></a>
# 平台功能支持表

本表是 skill 内平台支持范围的统一依据；其他功能页引用此表。编写 Bedrock、Vertex、Foundry 或 Claude Platform on AWS 代码前先确认支持情况，不支持时选择第一方 Claude API 或其他实现。状态描述是本文件快照，实际可用性需以对应官方页面为准。

列名：**1P** 为第一方 Claude API；**P-AWS** 为 Anthropic 运营、同日 API 对齐的 Claude Platform on AWS；**Bedrock** 为 Amazon Bedrock；**Vertex** 为 Google Cloud Vertex AI；**Foundry** 为 Microsoft Foundry。Yes 表示 GA，beta 表示测试阶段，No 表示不支持，unconfirmed 表示编写时尚未确认。

**Bedrock 上的 Claude Fable 5.2／Mythos 5.2** 仅经 `bedrock-runtime` 提供，不能单靠 Bedrock 列判断。该端点页面列出限制，自动缓存则仍按下表。文档未列出这两个模型支持按需、后台、keep-tail compaction、tool runner compaction helper、fallback credit、中途工具变更，或连接自有浏览器／桌面的 SDK 类，不应依赖；token counting 也未确认。

**Claude Models on Google Cloud (Anthropic managed)** 的规则在表后单列；文档称 Vertex 上的服务为 “Claude Models on Google Cloud (Google managed)”。

| 功能 | 1P | P-AWS | Bedrock | Vertex | Foundry | 说明 |
|---|---|---|---|---|---|---|
| Messages、streaming、tool use | Yes | Yes | Yes | Yes | Yes | 核心 API。 |
| PDF 输入 | Yes | Yes | Yes | Yes | Yes | |
| 结构化输出／strict tool use | Yes | Yes | Yes | Yes | Yes | CMEK organization 的 Fable／Mythos 不支持，见 `shared/tool-use-concepts.md`。 |
| 自适应思考／effort | Yes | Yes | Yes | Yes | Yes | |
| Extended thinking | Yes | Yes | Yes | Yes | Yes | |
| Prompt caching（5m、1h） | Yes | Yes | Yes | Yes | Yes | |
| 自动 prompt caching | Yes | Yes | Yes | Yes | Yes | Bedrock `bedrock-runtime` 的顶层 `cache_control` 返回 400，应使用显式断点。 |
| Token counting | Yes | Yes | Yes | Yes | Yes | |
| Citations | Yes | Yes | Yes | Yes | Yes | |
| Search results 内容块 | Yes | Yes | Yes | Yes | Yes | |
| 细粒度工具流式输入 | Yes | Yes | Yes | Yes | Yes | Bedrock 文档为所有模型列出 `eager_input_streaming`，但旧部署（Opus 4.5/4.6、Sonnet 4.0/4.5、Haiku 4.5）曾对该字段返回 400。 |
| Compaction | beta | beta | beta | beta | beta | |
| 上下文编辑 | beta | beta | beta | beta | beta | |
| Message threads | beta | beta | No | No | beta | beta 为 `message-threads-2026-08-12`；thread 搭配服务端 `fallbacks` 仅在 Claude API 有文档。 |
| 1M 上下文窗口 | Yes | Yes | Yes | Yes | Yes | |
| `inference_geo`（数据驻留） | Yes | Yes | No | No | No | |
| **服务端工具** | | | | | | |
| Web search | Yes | Yes | No | Yes | Yes | Vertex 仅 basic `web_search_20250305`，无 `_20260209` 动态过滤；Foundry Hosted on Azure 也仅 basic `web_search_20250305`。 |
| Web fetch | Yes | Yes | No | No | Yes | Foundry Hosted on Azure 仅 basic `web_fetch_20250910`。 |
| 代码执行 | Yes | Yes | No | No | Yes | Foundry 仅 Hosted on Anthropic；Hosted on Azure 返回 400。 |
| 工具搜索 | Yes | Yes | Yes | Yes | Yes | Bedrock 仅 InvokeModel API，Converse 不支持。 |
| Advisor tool | beta | beta | No | No | No | |
| **客户端实现的工具** | | | | | | |
| Bash、文本编辑器、Memory | Yes | Yes | Yes | Yes | Yes | |
| Computer use | beta | beta | beta | beta | beta | `computer_20251124` 及更早版本在五平台为 beta。Opus 5.5 在 Claude API／Google Cloud 仅接受 `computer_toolset_20260801`（GA、无 beta 头），Bedrock 仍接受 `computer_20251124`。Sonnet 5.5 在 Claude API／Google Cloud 同样仅用 toolset，Bedrock 仍接受 `computer_20251124`，所有平台拒绝 `computer_20250124`。Fable 5.2／Mythos 5.2 除 Bedrock 外都拒绝 `computer_20251124`，所有平台拒绝 `computer_20250124`；有 computer use 的平台可使用 toolset。各模型细节见 `shared/model-migration.md`。 |
| **Agent 与编排** | | | | | | |
| Agent Skills（Messages API） | Yes | Yes | No | No | Yes | Foundry 仅 Hosted on Anthropic，Hosted on Azure 返回 400。 |
| 程序化工具调用 | Yes | Yes | No | No | Yes | Foundry 仅 Hosted on Anthropic，Hosted on Azure 返回 400。 |
| MCP connector | beta | beta | No | No | beta | |
| Managed Agents | beta | beta | beta | No | No | Bedrock 由 AWS 运营，region 与 API 差异见 Claude in Amazon Bedrock 官方页面，其他 Managed Agents 行不覆盖它。Foundry 的 No 是推断，文档未明确列出支持与否。 |
| Self-hosted sandbox | beta | beta | No | No | No | P-AWS worker 用 IAM／SigV4 或 AWS Console API key，加 `AnthropicSelfHostedEnvironmentAccess`；普通 environment key 不适用。其 self-hosted 会话不能挂载 memory store；不支持 `GET /v1/environments/{id}/work` 列表端点，其他 work 端点可用。 |
| OpenTelemetry：SDK spans | beta | beta | beta | beta | beta | 由应用内 SDK 发出，见 `shared/opentelemetry.md`。 |
| OpenTelemetry：API spans（destinations） | beta | beta | No | No | No | 通过 Admin API 或 Console 添加目的地；P-AWS 走 Amazon gateway 的 SigV4／IAM 或 Console。适用 Messages API 与 Managed Agents，见 `shared/opentelemetry.md`。 |
| **API 端点** | | | | | | |
| Message Batches | Yes | Yes | No | No | No | |
| Files API | Yes | Yes | No | No | Yes | Foundry 仅 Hosted on Anthropic，Hosted on Azure 返回 400。 |
| Models API | Yes | Yes | No | No | No | |
| **其他** | | | | | | |
| 会话中途 system 消息 | Yes | Yes | Yes | Yes | Yes | 支持 Opus 5、5.5、4.8，Fable 5、5.1、5.2，Mythos 5、5.1、5.2，Sonnet 5.5、Haiku 5.5；不支持 Sonnet 5。Bedrock InvokeModel 覆盖更少，不支持 ARN 版本模型及旧 Mythos；Converse 全不支持。 |
| 会话中途工具变更 | beta | beta | beta | beta | beta | 模型范围同中途 system 消息。引用式用 `mid-conversation-tool-changes-2026-07-01`；Claude API、P-AWS、Anthropic managed Google Cloud、Foundry 的值式或引用式用 `inline-tools-2026-09-15`。Bedrock 文档说明 InvokeModel 不支持。 |
| 回合级 `clear_at` system 消息 | beta | beta | beta | beta | beta | 模型范围同中途 system 消息；`mid-conversation-system-clear-at-2026-08-21`，Bedrock／Vertex 也需按平台传 beta。 |
| 消息级 `effort`（system 消息 `output_config`） | beta | beta | beta | beta | beta | Fable 5.2、Mythos 5.2、Fable 5.1、Mythos 5.1、Opus 5、5.5、Sonnet 5.5、Haiku 5.5；仅 thinking 开启时可用，Sonnet 的 `between_tools`／Haiku 的 `disabled` 会 400。beta `mid-conversation-output-config-2026-07-01`。Claude API／Google Cloud 对发送该头的 organization 开放（5.2 依平台是否提供）；P-AWS 不含 Mythos。Claude in Amazon Bedrock 支持 Fable 5.1、Mythos 5.1、Opus 5.5；InvokeModel 支持 Fable 5.2、Mythos 5.2、Fable 5.1、Opus 5.5，值放请求体 `anthropic_beta` 数组。Foundry 支持上述模型，Fable／Mythos 仅 Hosted on Anthropic。 |
| `thinking.display: "updates"` | beta | beta | beta | beta | beta | Fable 5.2、Mythos 5.2、Fable 5.1、Mythos 5.1、Fable 5、Opus 5.5、Sonnet 5.5（adaptive thinking）；beta `thinking-display-updates-2026-08-18`，缺失时 `"updates"` 被视为未知 display 值。 |
| Thinking block-binding controls | beta | beta | beta | beta | unconfirmed | `thinking.block_binding`、`input_transformations`，beta `thinking-binding-controls-2026-08-01`。Claude API／P-AWS／Claude in Amazon Bedrock 用 `anthropic-beta`；Bedrock InvokeModel 用请求体 `anthropic_beta`；Vertex 用 HTTP `anthropic-beta`。Foundry 未确认，头被拒绝时采用 strip-and-retry。历史编辑强制规则见 `shared/model-migration.md` 的 Fable 5.1 部分；Fable 5.2／Mythos 5.2 对所有账号强制。 |
| 服务端 `fallbacks` | beta | unconfirmed | No | No | No | `"default"` 用 `server-side-fallback-2026-07-01`；数组形式也可用 `server-side-fallback-2026-06-01`。官方页未列 P-AWS，该处使用 SDK middleware，见 `shared/model-migration.md`。 |
| Fast mode | Yes | No | No | unconfirmed | Yes | Opus 5.5 为 $8 / $40，无 beta；Foundry 仅 Hosted on Azure 的独立 `claude-opus-5-5-fast` 部署。Opus 5 在第一方为 research preview，Messages 使用 `fast-mode-2026-02-01`，$10 / $50。Fable 5.2／Mythos 5.2 见 `SKILL.md` 的 Fast Mode；Vertex／Foundry 仅在对应官方页明确列出时可用，Vertex 添加或移除 `speed` 前先读该页。Opus fast mode 不支持 Vertex。 |
| 缓存诊断 | Yes | unconfirmed | No | No | unconfirmed | 用 `diagnostics` 显式启用，无 beta 头。官方页未列 P-AWS／Foundry，依赖前须实际确认。 |
| Task budgets | beta | beta | No | beta | beta | beta `task-budgets-2026-03-13`。 |

<a id="claude-models-on-google-cloud-anthropic-managed"></a>
## Claude Models on Google Cloud（Anthropic 托管）

此平台由 Anthropic 运营，默认参考 **1P** 列，以下例外优先。**Vertex** 列及上表 Notes 的 “Google Cloud” 指 Google 的 Vertex AI；客户端设置见 `shared/google-cloud-anthropic-managed.md`。

依赖 unconfirmed 功能前先查 `shared/live-sources.md` 的官方页面；没有页面或未明确列本平台时，说明尚未确认，得到相应授权后再验证。

| 功能 | 本平台状态 |
|---|---|
| OpenTelemetry API spans（destinations） | No |
| Fast mode | Opus 5.5 支持普通 Messages 请求的 `speed: "fast"`，无需 `fast-mode-2026-02-01`；此处 Managed Agents 也仅 Opus 5.5 支持。Opus 5 仅在 Claude API 的 Messages／Managed Agents 可用。Fable 5.2／Mythos 5.2 添加或移除 `speed` 前先读官方 Fast Mode 页。其他模型未确认；Opus 4.6 的 `speed: "fast"` 返回 400。 |
| Thinking block-binding controls | unconfirmed |
| 消息级 `effort`（system 消息 `output_config`） | beta：Fable 5.2、Mythos 5.2、Fable 5.1、Mythos 5.1、Opus 5.5、Opus 5、Sonnet 5.5、Haiku 5.5。 |
| Managed Agents webhooks | unconfirmed |
| MCP tunnels | No |
| Computer use | beta；可接受工具版本未确认，已知 Fable 5.2／Mythos 5.2 在此拒绝 `computer_20251124`（除 Bedrock 外的平台同样拒绝）。 |
| Self-hosted sandbox | beta；自行对接 Environments Work 端点编写 worker，不支持 `ant beta:worker` 或 SDK worker helper。使用 Google Cloud 凭据而非 environment key，会话不支持 memory store。 |
| 服务端 `fallbacks` | beta，包含 Sonnet 5.5 的 `"default"`；若 API 拒绝字段，移除并使用 SDK 的 `BetaRefusalFallbackMiddleware`，见 `shared/model-migration.md`。 |
| 细粒度工具流式输入 | Yes；若 `eager_input_streaming` 返回 400，关闭该字段。 |
| `inference_geo` | Yes；默认 `"global"`，每次请求设 `"us"` 为 US-only（1.1x 价格），workspace geo 设置只读。 |
| User profiles | create、retrieve、list、update 可用，文档未列 delete。使用新 SDK 或 organization 级 base URL。Python <2.3.0、TypeScript `@anthropic-ai/google-cloud-sdk` <1.1.1、Java <3.3.0、C# `Anthropic.GoogleCloud` <1.0.1、PHP <1.3.0 错发到 workspace URL；Go <2.3.0 只有 `client.Beta.UserProfiles`；Ruby <2.3.0 抛 `NotImplementedError`。 |
