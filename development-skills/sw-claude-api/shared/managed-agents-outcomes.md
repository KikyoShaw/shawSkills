<a id="managed-agents---outcomes"></a>
<a id="managed-agentsoutcomes"></a>
# Managed Agents — 结果与评分

<!-- 已补充任务阅读指引。 -->

## 使用指引

以明确评分标准推进可检查交付物，区分 define_outcome 和普通消息。按事件处理修订、满足、耗尽及中断，持续问答不自动增加评分循环。

详细参数、字段和代码见下文，示例不代表已在本机执行。


**outcome** 定义可检查的完成标准，harness 按“迭代 → 评分 → 修订”运行，直到交付物满足 rubric、达到 `max_iterations` 或被中断。独立上下文的 **grader** 逐项评分，并将缺口反馈给 agent。

`client.beta.sessions.*` 自动设置 `managed-agents-2026-04-01`，outcome 不需要额外请求头。

**生成代码的默认选择**：单一交付物（文件、报告、PR、数据集）用 `user.define_outcome`，根据任务起草 rubric 并标注待用户调整。聊天、连续问答、客服、求解器用 `user.message`；不要为每个回答设置 outcome、checker agents 或客户端复查循环，无论准确性多重要（确定性检查与准确性指导见 `shared/managed-agents-multiagent.md` 开头）。每个 issue 产生独立 PR 仍是交付物；普通回复或短答案不是。主要工作是修改外部记录（建单、升级、关闭工单）的 session 或计划运行也用 message；产生报告、数据集、PR 后再发邮件或发布仍用 outcome。同时包含两类操作时，以交付物为准。

---

<a id="the-userdefine_outcome-event"></a>
## `user.define_outcome` 事件

outcome 不是 `sessions.create()` 的直接字段。可先建普通 session 再发送事件，收到即开始工作，**不要再重复发 user.message 启动**。例外：类似“修复报告的 bug”的泛化 outcome 需要实际报告；在同一个 `initial_events` 数组中先 message、后 outcome。

也可创建时在 `initial_events` 中只放一个 `user.define_outcome`，一次往返完成，见 core 文档。超过一个 outcome 或缺 rubric 会让整个 create 返回 400。

```python
session = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=ENVIRONMENT_ID,
    title="Financial analysis on Costco",
)

client.beta.sessions.events.send(
    session_id=session.id,
    events=[
        {
            "type": "user.define_outcome",
            "description": "Build a DCF model for Costco in .xlsx",
            "rubric": {"type": "text", "content": RUBRIC_MD},
            # or: "rubric": {"type": "file", "file_id": rubric.id}
            "max_iterations": 5,  # optional; default 3, max 20
        }
    ],
)
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `type` | `"user.define_outcome"` | 固定类型 |
| `description` | string | agent 执行的任务，无需另发启动 message |
| `rubric` | `{type: "text", content}` \| `{type: "file", file_id}` | **必填**，Markdown 中逐项、独立可评分标准；可 `client.files.upload(...)` 上传一次跨 session 复用 |
| `max_iterations` | int | 可选，默认 **3**，最大 **20** |

流中回显事件带服务端 `outcome_id`、`processed_at`。

> **编写 rubric**：写明确标准，如“CSV 有数值型 price 列”，不写“数据看起来不错”。grader 独立评每项，模糊标准会产生无效迭代。可让 Claude 分析可靠样例形成 rubric。用户未提供时，根据格式、必需内容、质量底线起草 5–10 项并注明可调整，不能因此省略 outcome。

---

<a id="outcome-specific-events"></a>
## Outcome 专用事件

它们与 agent/session 事件一起出现在 `sessions.events.stream` / `.list`。

| 事件 | 主要字段 | 含义 |
|---|---|---|
| `span.outcome_evaluation_start` | `outcome_id`、从 0 起的 `iteration` | 开始评分本轮 |
| `span.outcome_evaluation_ongoing` | `outcome_id` | grader 心跳，只显示工作状态，不暴露其思考 |
| `span.outcome_evaluation_end` | `outcome_evaluation_start_id`、`outcome_id`、`iteration`、`result`、`explanation`、`usage` | 一轮结束，result 决定后续 |

<a id="spanoutcome_evaluation_endresult"></a>
### `span.outcome_evaluation_end.result`

| `result` | 后续行为 |
|---|---|
| `satisfied` | session idle，此 outcome 结束 |
| `needs_revision` | agent 再迭代 |
| `max_iterations_reached` | 不再评分；可能最后修订一次，再 idle |
| `failed` | idle；rubric 与任务根本不匹配，如描述和标准矛盾 |
| `interrupted` | outcome 活跃时收到 user.interrupt 即发，**即使尚未开始评分**。此时 start_id 为空字符串，查引用前检查。预算暂停时 interrupt 被忽略，见 events 文档 |

```json
{
  "type": "span.outcome_evaluation_end",
  "id": "sevt_01jkl...",
  "outcome_evaluation_start_id": "sevt_01def...",
  "outcome_id": "outc_01a...",
  "result": "satisfied",
  "explanation": "All 12 criteria met: revenue projections use 5 years of historical data, ...",
  "iteration": 0,
  "usage": { "input_tokens": 2400, "output_tokens": 350, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 1800 },
  "processed_at": "2026-03-25T14:03:00Z"
}
```

---

<a id="checking-status--retrieving-deliverables"></a>
## 查看状态与取得交付物

**状态**：观察 `span.outcome_evaluation_end`，或 retrieve session 查看 `outcome_evaluations`：

```python
session = client.beta.sessions.retrieve(session.id)
for ev in session.outcome_evaluations:
    print(f"{ev.outcome_id}: {ev.result}")  # outc_01a...: satisfied
```

**交付物**：agent 写到 `/mnt/session/outputs/`，idle 后通过 Files API 的 `scope_id=session.id` 取得。机制见 environments 文档，包括 scope_id 所需 `managed-agents-2026-04-01` 头。

---

<a id="interaction-rules--pitfalls"></a>
## 交互规则与注意事项

- **一次一个 outcome**。前一个出现终态 `satisfied`、`max_iterations_reached`、`failed`、`interrupted` 后，才发送下一个 `user.define_outcome`；session 保留历史。
- **可选引导**：中途可发 message 调方向，不需要“继续工作”催促。requires_action、budget_reached 只收 settle events，引导 message 或新 outcome 会 400。
- **interrupt 结束当前 outcome**，标记 interrupted、留下 idle session 供下一任务。预算暂停时 interrupt 被忽略，outcome 仍活跃。
- **outcome 结束后 session 可复用**，继续聊天或定义新 outcome。
- **不是直接创建字段**：不能把 outcome/rubric/description 放在 sessions.create 顶层，始终通过事件，包括 initial_events 中的事件。
- **读流退出条件不变**：`event.type === 'session.status_idle' && event.stop_reason?.type !== 'requires_action'`。不能只看 evaluation_end，needs_revision 时工作继续，见 client-patterns 模式 5。

原始 HTTP 与其他语言绑定见 `https://platform.claude.com/docs/en/managed-agents/define-outcomes.md`（`shared/live-sources.md`）。
