<a id="claude-model-catalog"></a>
# Claude 模型目录

只能使用本文列出的精确模型 ID；不要自行拼接，错误 ID 会导致 API 错误。有别名时优先使用别名。以下目录、价格和生命周期均为文件快照；需要实际最新信息时，按授权查 `shared/live-sources.md` 的 Models Overview 或 Models API。

<a id="programmatic-model-discovery"></a>
## 通过 API 发现模型能力

上下文窗口、最大输出、thinking、vision、effort、结构化输出等运行时能力，使用 Models API 查询；不要把快照表当作实时结果。

```python
m = client.models.retrieve("claude-opus-4-8")
m.id                 # "claude-opus-4-8"
m.display_name       # "Claude Opus 4.8"
m.max_input_tokens   # context window (int)
m.max_tokens         # max output tokens (int)

# capabilities is an untyped nested dict - bracket access, check ["supported"] at the leaf
caps = m.capabilities
caps["image_input"]["supported"]                       # vision
caps["thinking"]["types"]["adaptive"]["supported"]     # adaptive thinking
caps["effort"]["max"]["supported"]                     # effort: max (also low/medium/high)
caps["structured_outputs"]["supported"]
caps["context_management"]["compact_20260112"]["supported"]

# filter across all models - iterate the page object directly (auto-paginates); do NOT use .data
[m for m in client.models.list()
 if m.capabilities["thinking"]["types"]["adaptive"]["supported"]
 and m.max_input_tokens >= 200_000]
```

顶层 `id`、`display_name`、`max_input_tokens`、`max_tokens` 是类型化属性；`capabilities` 是字典，应使用方括号。API 为完整能力树的叶子返回 `supported: true/false`，按此契约可直接索引。TypeScript 方法名称相同，迭代时也自动分页；不要只遍历 `.data`。

<a id="raw-http"></a>
### 原始 HTTP

```bash
curl https://api.anthropic.com/v1/models/claude-opus-4-8 \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21"
```

```json
{
  "id": "claude-opus-4-8",
  "display_name": "Claude Opus 4.8",
  "max_input_tokens": 1000000,
  "max_tokens": 128000,
  "capabilities": {
    "image_input": {"supported": true},
    "structured_outputs": {"supported": true},
    "thinking": {"supported": true, "types": {"enabled": {"supported": false}, "adaptive": {"supported": true}}},
    "effort": {"supported": true, "low": {"supported": true}, ..., "max": {"supported": true}},
    ...
  }
}
```

上例含 `...`，用于展示响应字段，不是可直接解析的完整 JSON。

<a id="current-models-recommended"></a>
## 快照中的推荐模型

| 名称 | 别名 | 完整 ID | 上下文 | 最大输出 | 快照状态 |
|---|---|---|---|---|---|
| Claude Fable 5.2 | `claude-fable-5-2` | - | 1M | 128K | 可用 |
| Claude Mythos 5.2 | `claude-mythos-5-2` | - | 1M | 128K | 仅已验证 organization |
| Claude Fable 5.1 | `claude-fable-5-1` | - | 1M | 128K | 可用 |
| Claude Mythos 5.1 | `claude-mythos-5-1` | - | 1M | 128K | 仅已验证 organization |
| Claude Fable 5 | `claude-fable-5` | - | 1M | 128K | 可用 |
| Claude Mythos 5 | `claude-mythos-5` | - | 1M | 128K | 仅已验证 organization |
| Claude Opus 5.5 | `claude-opus-5-5` | - | 1M | 128K | 可用 |
| Claude Opus 5 | `claude-opus-5` | - | 1M | 128K | 可用 |
| Claude Opus 4.8 | `claude-opus-4-8` | - | 1M | 128K | 可用 |
| Claude Opus 4.7 | `claude-opus-4-7` | - | 1M | 128K | 可用 |
| Claude Opus 4.6 | `claude-opus-4-6` | - | 1M | 128K | 可用 |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | - | 1M | 128K | 可用 |
| Claude Sonnet 5 | `claude-sonnet-5` | - | 1M | 128K | 可用 |
| Claude Sonnet 4.6 | `claude-sonnet-4-6` | - | 1M | 128K | 可用 |
| Claude Haiku 5.5 | `claude-haiku-5-5` | - | 1M | 128K | 可用 |
| Claude Haiku 4.5 | `claude-haiku-4-5` | `claude-haiku-4-5-20251001` | 200K | 64K | 可用 |

<a id="model-descriptions"></a>
### 模型说明与版本边界

- **Fable 5.2**：面向所有客户开放的最高能力档，适合复杂推理和长程 agent 工作。本代相对 5.1 降价：每 MTok 输入／输出 $8 / $40，缓存读取 $0.20（0.025x），5 分钟／1 小时写入 $10／$16，batch $4 / $20。沿用始终开启思考、默认 effort `high`、无 prefill／采样参数、强制 tool_choice 400、`refusal`、512-token 缓存门槛、相同 tokenizer、1M／128K。四项变化：所有账号强制历史编辑检查；更早模型（含 5.1）不能读其 thinking，5.2 可在 Claude API 及有提供的 Vertex 读取旧版；除 Bedrock 外拒绝 `computer_20251124`，改用 `computer_toolset_20260801`；5.2 executor 的 advisor 仅接受 `claude-fable-5-2`／`claude-mythos-5-2`。Thinking 仅在产生它的账号或关联账号使用。CMEK organization 不支持结构化输出。属 Covered Model，需 30 天保留，ZDR 请求 400；无 Priority Tier，fast mode 见 `SKILL.md`。有独立于 Fable 5／5.1 共用池的限额。多数任务先用 Opus 5.5，仅在较高 effort 的 eval 仍不达标时再选择此档。
- **Mythos 5.2**：与 Fable 5.2 为同一模型，能力、价格、限制、API 及全账号历史检查相同，仅供通过 Cyber Verification Program 等验证计划的 organization。Claude API 和 Anthropic managed Google Cloud 提供；其他平台须查官方页，文档未列 P-AWS。与 Mythos 5／5.1 共用限额。无访问权时用 `claude-fable-5-2`。
- **Fable 5.1**：上一代，仍可按 ID 选择，新任务优先 5.2。输入／输出 $10/$50，缓存读取 $0.25（0.025x，为 Fable 5 的四分之一），batch $5/$25。强化长任务编码、文档／表格／幻灯片、多步研究、vision、长上下文检索和 computer use。继承始终开启思考、无 prefill／采样、`refusal`、512 门槛；三项变化为强制 `any`／`tool` 返回 400、thinking 绑定产生模型（仅 Mythos 5.1 及后来的 Fable／Mythos 5.2 可读）、历史编辑使 thinking 失效。400 强制范围按模型决定；Bedrock／Vertex 的 2026-08-31 起新账号／项目适用潜在 400，旧账号也不保证豁免。控制 beta 在 Claude API、P-AWS、Bedrock、Vertex，Foundry 未确认。新增消息级 effort、`clear_at`、`thinking.display: "updates"` 和内容来源信息。Tokenizer 与 Fable 5 相同，1M／128K；Covered Model 需 30 天保留，ZDR 仅 Anthropic 明确授权例外，通常 400。无 Priority Tier，与 Fable 5 共用限额。
- **Fable 5／Mythos 5**：较早版本，仍可指定，档位、限制和 token 单价同 Fable 5.1，但缓存读取 $1/MTok。Mythos 5 没有安全分类器，不产生 `stop_reason: "refusal"`。新任务优先 Fable 5.2。
- **Mythos 5.1**：与 Fable 5.1 同模型，仅已验证 organization；Claude API、Vertex、Foundry 默认强制历史编辑检查。承接 Mythos 5 与更早的 `claude-mythos-preview`，本代按访问计划启用 safeguards，应处理 `refusal`。不在 P-AWS 提供。获授权的新任务优先 Mythos 5.2，否则 Fable 5.2。
- **Opus 5.5**：本快照的默认 Opus，面向长程编码与知识工作。相对 Opus 5 降为 $4 / $20，缓存读取 $0.20；沿用 1M／128K、tokenizer、功能集。四项变化：不能关闭思考（仅 effort 控制，默认 `medium`）、强制 tool_choice 400、thinking 绑定模型与会话、computer use 需要 `computer_toolset_20260801`。安全分类增加 `bio`，与 `cyber`、`reasoning_extraction` 并列。
- **Opus 5**：复杂 agent 编码与企业任务，相对 4.8 强化深度推理、长程任务和测试时计算扩展；$5/$25，为 Fable 5.1 的一半，Fable 仍为最高能力档。先处理分类器的 `refusal` 再读 content。默认 adaptive，省略 thinking 与显式 adaptive 等效；`disabled` 仅在 effort 不高于 `high` 时接受，`xhigh`／`max` 400。不会返回原始 thinking。支持到 `max`，缓存门槛 512（4.8 为 1024），fast mode 仅 Claude API；独立于 Opus 4.x 共用限额，1M／128K。
- **Opus 4.8**：Opus 4 系列最高能力档，适合自主长程任务、知识工作和记忆，写作更清楚温和。与 4.7 请求面相同：adaptive only、去掉采样和 budget，1M 标准价格无长上下文溢价；从 4.7 迁入主要改模型 ID 并调提示词。
- **Opus 4.7**：较早 Opus，长程 agent、知识工作、vision 和 memory 较强；adaptive only，无采样／budget，1M。
- **Opus 4.6**：支持 adaptive（推荐）、128K 最大输出，大输出需 streaming，1M。
- **Sonnet 5**：上一代 Sonnet，编码／agent 接近 Opus 档。默认 adaptive，移除 budget，拒绝非默认采样值（`2026-10-21` 拒绝任何值）；effort 为 `low`／`medium`／`high`／`xhigh`／`max`。相同文本相对 4.6 约多 30% token，新 vision 上限 2576px，1M／128K。
- **Sonnet 5.5**：承接 Sonnet 5，$2 / $10，缓存读取 $0.10；tokenizer 相同，1M／128K。默认 adaptive、effort `high`，各档重校准。五项变化：`disabled` 400，需 `between_tools` 且 effort 不高于 `high` 才关闭；强制 tool_choice 400；thinking 绑定模型和会话；Claude API／Google Cloud 的 computer use 需 toolset；advisor 拒绝 Opus 4.8、4.7 和 Sonnet 5（更完整有效组合见工具页）。
- **Sonnet 4.6**：上一代，支持推荐的 adaptive，1M／128K。
- **Haiku 5.5**：本快照默认 Haiku，适合高并发、低延迟的分类、路由、抽取和子 agent。承接 Haiku 4.5，1M／128K；prompt ≤100K 时 $0.10 / $0.50，超过后 $0.50 / $2.50。默认 adaptive、effort `medium`，支持 `low` 至 `max`；`disabled` 仅在不高于 `high` 时接受。旧代码的 budget、非默认采样（`2026-10-21` 为任何采样值）、prefill 会 400。Claude API／Google Cloud 的 computer use 需 toolset，历史编辑会使回传 thinking 失效。默认 thinking 文本 omitted，需 `summarized` 才见摘要；新 tokenizer 约多 30% token。分类器可返回 `refusal`，无服务端 fallback。
- **Haiku 4.5**：上一代仍提供，200K／64K，手动 budget thinking，不支持 effort。

逐模型完整迁移规则见 `shared/model-migration.md` 相应章节。

<a id="deprecated-models-retiring-soon"></a>
## 已弃用、等待退役的模型

此表及下表日期适用于 Claude API、P-AWS、Anthropic managed Google Cloud、Foundry；Bedrock 与 Google managed Google Cloud 自定时间表。

| 名称 | 别名 | 完整 ID | 状态 | 退役日期 |
|---|---|---|---|---|
| Claude Opus 4.5 | `claude-opus-4-5` | `claude-opus-4-5-20251101` | 已弃用 | Jan 22, 2027 |
| Claude Mythos Preview | - | `claude-mythos-preview` | 已弃用 | TBA |

<a id="retired-models-no-longer-available"></a>
## 快照中已退役的模型

| 名称 | 完整 ID | 退役日期 |
|---|---|---|
| Claude Sonnet 4.5 | `claude-sonnet-4-5-20250929` | Nov 30, 2026（Bedrock `bedrock-runtime` 仍提供） |
| Claude Opus 4.1 | `claude-opus-4-1-20250805` | Aug 5, 2026 |
| Claude Sonnet 4 | `claude-sonnet-4-20250514` | Jun 15, 2026 |
| Claude Opus 4 | `claude-opus-4-20250514` | Jun 15, 2026 |
| Claude Haiku 3 | `claude-3-haiku-20240307` | Apr 20, 2026 |
| Claude Sonnet 3.7 | `claude-3-7-sonnet-20250219` | Feb 19, 2026 |
| Claude Haiku 3.5 | `claude-3-5-haiku-20241022` | Feb 19, 2026 |
| Claude Opus 3 | `claude-3-opus-20240229` | Jan 5, 2026 |
| Claude Sonnet 3.5 | `claude-3-5-sonnet-20241022` | Oct 28, 2025 |
| Claude Sonnet 3.5 | `claude-3-5-sonnet-20240620` | Oct 28, 2025 |
| Claude Sonnet 3 | `claude-3-sonnet-20240229` | Jul 21, 2025 |
| Claude 2.1 | `claude-2.1` | Jul 21, 2025 |
| Claude 2.0 | `claude-2.0` | Jul 21, 2025 |

<a id="resolving-user-requests"></a>
## 用户名称与模型 ID 的映射

| 用户表达 | 模型 ID／处理 |
|---|---|
| “fable”、“fable 5.2”、“most capable model”、“most powerful” | `claude-fable-5-2` |
| “mythos”、“mythos 5.2” | `claude-mythos-5-2`，仅已验证 organization；否则 `claude-fable-5-2`。 |
| 明确指定 “fable 5.1”、“mythos 5.1” | `claude-fable-5-1`／`claude-mythos-5-1`，仍提供；新任务优先 5.2。 |
| 明确指定 “fable 5”、“mythos 5” | `claude-fable-5`／`claude-mythos-5`，仍提供；新任务优先 Fable 5.2。 |
| “mythos preview” | 后继为 `claude-mythos-5-2`，见迁移指南及访问条件。 |
| “opus”／“opus 5.5” | `claude-opus-5-5` |
| “opus 5” | `claude-opus-5` |
| “opus 4.8”／“opus 4.7”／“opus 4.6” | `claude-opus-4-8`／`claude-opus-4-7`／`claude-opus-4-6` |
| “opus 4.5” | `claude-opus-4-5`；已弃用，2027-01-22 退役，建议 `claude-opus-5-5`。 |
| “opus 4.1”、“opus 4”、“opus 4.0” | 已退役，建议 `claude-opus-5-5`。 |
| “sonnet”、“balanced”、“sonnet 5.5”、“cheapest/newest/latest sonnet”等属性描述 | `claude-sonnet-5-5` |
| “sonnet 5” | `claude-sonnet-5` |
| “sonnet 4.6” | `claude-sonnet-4-6` |
| “sonnet 4.5” | Anthropic 运营平台已退役，建议 `claude-sonnet-5-5`。 |
| “sonnet 4”、“sonnet 4.0”、“sonnet 3.7”、“sonnet 3.5” | 已退役，建议 `claude-sonnet-5-5`。 |
| “haiku”、“fast”、“cheap”、“haiku 5.5”、“newest/latest haiku”等属性描述 | `claude-haiku-5-5` |
| “haiku 4.5” | `claude-haiku-4-5` |
| “haiku 3.5”、“haiku 3” | 已退役，建议 `claude-haiku-5-5`。 |
