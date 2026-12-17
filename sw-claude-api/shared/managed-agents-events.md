<a id="managed-agents---events--steering"></a>
# Managed Agents：事件与运行引导

<a id="events"></a>
## 事件

<a id="sending-events"></a>
### 发送事件

通过 `POST /v1/sessions/{id}/events` 发送。

| 类型 | 用途 |
|---|---|
| `user.message` | 用户消息 |
| `user.interrupt` | 中断正在运行的 agent |
| `user.tool_confirmation` | 同意/拒绝等待审批的调用：`always_ask`，或 `auto` 未能判定 |
| `user.custom_tool_result` | 自定义工具结果 |
| `user.define_outcome` | 启动按 rubric 评分的迭代，见 `shared/managed-agents-outcomes.md` |
| `system.message` | 追加本回合及后续回合的高权限 system 上下文 |

<a id="adding-system-context-mid-session-systemmessage"></a>
#### 中途追加 system 上下文 `system.message`

agent 定义的 `system` 是顶层提示词，在 session 生命周期中固定。`system.message` 以 `role: "system"` 回合**追加**上下文，不替换原提示词，内容作用于当前及后续回合。适合运行时获取的上下文、角色变化或约束调整。

```python
client.beta.sessions.events.send(
    session.id,
    events=[
        {
            "type": "system.message",
            "content": [
                {"type": "text", "text": "The user's current timezone is America/New_York."},
            ],
        },
    ],
)
```

限制：

- **支持模型**：Claude Fable 5.2、Claude Mythos 5.2、Claude Fable 5.1、Claude Mythos 5.1、Claude Fable 5、Claude Mythos 5、Claude Opus 5.5、Claude Opus 5、Claude Opus 4.8、Claude Sonnet 5.5、Claude Haiku 5.5，**不含 Claude Sonnet 5**。只检查 agent **主模型**，因为事件只进入主 thread；子 agent 模型不参与检查。不支持时 `model_does_not_support_mid_conversation_system`。
- `idle` 且 `stop_reason: requires_action` 时，**同请求中先给工具结果、后给 system.message 才接受**。单独发送，或与 `user.message` 一起发送，都会在待处理工具未解决时拒绝。
- `content` 接受 1–1000 个 text 项。

<a id="receiving-events"></a>
### 接收事件

1. **SSE**：`GET /v1/sessions/{id}/events/stream`，长连接，定期 heartbeat。
2. **轮询**：`GET /v1/sessions/{id}/events`，普通分页 GET，立即返回，参数 `limit` 默认 1000、`page`，不是长轮询。
3. **Webhook**：Anthropic 向 HTTPS 端点 POST 状态变化，只带 ID 的精简载荷、HMAC 签名、Console 注册，见 `shared/managed-agents-webhooks.md`。

**无需代码的 Console viewer**：侧边栏 **Managed Agents → Sessions**，仅 Developers、Admins。排查时可先引导用户查看：session 列表含 ID、名称、状态、agent、输入输出 token、成本，可按状态/创建时间筛选、按 ID 搜索；**timeline minimap** 对多 agent 每个 thread 一条轨道；**transcript** 按模型请求分组展示思考进度、工具输入结果、流式文本，**Filter events** 匹配 ID/type/工具名/文字，Enter 跳转匹配，可复制/下载 JSON（有筛选时仅导出筛选结果）。按 `d` 打开 **Inspector**，五个 tab：**Session** 为详情、metadata、累计成本与预算图；**Events** 为服务端顺序原始事件、逐项 JSON，以及页面打开期间的消息 **Deltas**；**Tools** 为配置工具、次数、失败、中位耗时和调用跳转；**Resources** 为挂载文件/仓库/store、本 session memory 变化、`/mnt/session/outputs` 文件和 `/workspace/skills`；**Threads** 为状态、上下文大小、成本、当前 thread 上下文图和切换。session URL 加 `?event={event_id}` 可直达事件，适合错误报告，与 core 文档 Console 链接配合。

所有**持久事件**有 `id`、`type`、处理结束时的 ISO 8601 `processed_at`。发送的事件仍在排队时为 `null`，但 **`user.define_outcome`、`user.custom_tool_result`、`user.tool_result` 收到即处理，回显已带时间**。仅流中的 `event_start`、`event_delta` 只引用被预览事件 ID。

> **原始 HTTP 要自行保证总时限。** `requests`、`httpx` 的读取超时按数据块重置，即使 `timeout=(5, 60)` 或 `httpx.Timeout(120)`，持续滴流、heartbeat、异常代理仍可无限阻塞。循环用 `time.monotonic()` 管时限，单请求超时主动取消，可用 watchdog thread 或异步 httpx 外包 `asyncio.wait_for()`。优先 SDK 的 `sessions.events.stream()`、`sessions.events.list()` 处理超时与重试。
>
> 分页 `/events` 收到头后一直挂起时，检查是否误用了 `/events/stream`，或服务端停滞；应报告，不应简单归咎客户端配置。

<a id="event-types-received"></a>
### 接收的事件类型

| 类型 | 含义 |
|---|---|
| `agent.message` | 文本输出 |
| `agent.thinking` | 正在思考的进度信号，**不含思考内容** |
| `agent.tool_use` | 内置工具调用；带 `evaluated_permission`（`allow`/`ask`/`deny`），通常有 `evaluation`，见 tools 文档 |
| `agent.tool_result` | 内置工具结果 |
| `agent.mcp_tool_use` | MCP 调用，同样带权限判定字段 |
| `agent.mcp_tool_result` | MCP 结果 |
| `agent.custom_tool_use` | 自定义调用，session idle，客户端回传 `user.custom_tool_result` |
| `agent.thread_context_compacted` | 上下文已压缩 |
| `session.status_idle` | 当前工作停止，等待新消息、工具结果/确认，或达到预算；看 `stop_reason` |
| `session.status_running` | 开始执行 |
| `session.status_rescheduled` | 可重试错误后重新调度 |
| `session.status_terminated` | 正常完成或错误后的不可逆终态，并非仅错误 |
| `session.updated` | 更新至少一个字段，仅带变化字段；移除预算带 `budget: null` |
| `session.usage` | 累计用量与 list cost 快照，见预算部分 |
| `session.error` | 处理错误 |
| `span.model_request_start` / `span.model_request_end` | 模型推理开始/完成 |
| `span.outcome_evaluation_start` / `_ongoing` / `_end` | outcome grader 进度，见 outcomes 文档 |
| `session.thread_created` | 子 agent、advisor（名称 `anthropic.advisor`）或 workflow thread 创建；workflow 的 `workflow_run_id` 是 run ID，其他 thread 为 `null` |
| `session.thread_status_running` / `_idle` / `_rescheduled` / `_terminated` | thread 状态；单 agent 主 thread 预算暂停也发 `_idle`，带 `stop_reason` |
| `agent.thread_message_sent` / `_received` | 跨 thread 消息，带 `to_session_thread_id` / `from_session_thread_id` |
| `workflow_run.created` / `.status_running` / `.status_idle` / `.status_ended` / `.phase_started` / `.phase_ended` / `.error` | run 创建、运行、空闲、结束及 `result`、阶段开始结束、run 或被拒启动错误，见 multiagent 文档 |

流还回显 `user.message`、`user.interrupt`、`user.tool_confirmation`、`user.tool_result`、`user.custom_tool_result`、`user.define_outcome`。预算暂停时的 interrupt 被接受但忽略，不入历史。仅流的 `event_start`、`event_delta` 是 `{domain}.{action}` 命名的例外，永不出现在 `/events` 历史。

---

<a id="live-previews"></a>
## 实时预览

默认 `agent.message` 在对应模型请求结束后整条发出。实时预览让生成中的文本逐步显示，**最终缓冲的 agent.message 始终是权威记录**，忽略预览也能收到完整结果。协议不是 Messages API streaming：增量类型 `content_delta`，不是 `content_block_delta`，不能直接复用累积器。

**每个连接单独启用** `event_deltas[]`，每个预览类型重复一个参数，只接受 `agent.message`、`agent.thinking`；其他值或超过 100 个值均 400。session `/events/stream` 和 thread `/threads/{tid}/stream` **都支持**。shell 中 URL 加引号或把 `[]` 编码为 `%5B%5D`，避免 glob。

**预览按 thread 隔离**：子 thread 只在自己的连接输出预览，不转发到 session 主流。要看子 agent 生成过程，打开该 thread stream，每连接一个累积器。

```python
stream = client.beta.sessions.events.stream(
    session_id=session.id,
    event_deltas=["agent.message"],
)
```

开始预览时 `event_start` 给出将产生的事件 type/id，message 后续有文本增量：

```json
{"type": "event_start", "event": {"type": "agent.message", "id": "sevt_01abc..."}}
{"type": "event_delta", "event_id": "sevt_01abc...", "delta": {"type": "content_delta", "index": 0, "content": {"type": "text", "text": "Here is the summary"}}}
```

start/delta 没有自己的 `id`、`processed_at`，仅引用目标事件。thinking **只有 start，没有 delta**，最终 `agent.thinking` 也无内容；只表示进度。

**累积后对账**：用 `(event_id, index)` 作临时缓冲键；start 初始化，delta 追加 `delta.content.text`，message 按 ID 到达后**丢弃临时预览，改渲染最终内容**。`event_start.event.id`、`event_delta.event_id`、最终 `id` 相同。正常顺序：`session.status_running → span.model_request_start → event_start → event_delta* → agent.message → span.model_request_end`。错误/中断可能没有最终 message，但仍有 request_end，应关闭未对账预览。Python/TS/Go 有 SDK 累积器，其他语言照此实现。

两项保证：按到达顺序、按键拼接的增量是最终 `content[index].text` 的**前缀**（负载下可能丢弃后续 delta）；每连接每 event ID 最多一个 start，该 ID 最后交付的是最终缓冲事件。

限制：

- **尽力交付**：负载下可能只得到连续前缀，最终 message 仍完整；不能把预览当最终结果。
- **不重放**：只在已启用且打开的连接交付；模型请求开始后才开的连接收不到该进行中事件的 delta。断线后通过历史找最终事件，补不了漏掉的 delta，session/thread 都一样。
- **仅连接所在 thread 的助手文本**：工具调用、工具结果、MCP、其他 thread 不预览。
- **不持久化**：start/delta 不进入任何事件历史。

| 现象 | 排查 |
|---|---|
| 有缓冲事件，无 start/delta | 本连接未启用，或运行在其他 thread；列 `GET /v1/sessions/{sid}/threads` |
| stream URL 404 | 路径/ID 错，或缺 beta 头。thread 路径 `/threads/{tid}/stream`，不是不存在的 `/threads/{tid}/events/stream`；`/events/stream` 只用于 session |
| 400 指向 event_deltas | 仅两种允许值，最多 100 |

---

<a id="steering-patterns"></a>
## 运行引导模式

<a id="stream-first-ordering"></a>
### 先开流再发送

**先开 stream，再发送事件**。stream 只交付打开之后的事件，不重放状态和历史；之前发出的事件不会出现在该流，需列表读取。

```ts
// Correct - open the stream, then send
const stream = await openStream(sessionId);  // opens SSE connection
await sendMessage(sessionId, text);

// Wrong - events emitted before the stream opens never arrive on it
await sendMessage(sessionId, text);
const stream = await openStream(sessionId);
```

完整历史用 `GET /v1/sessions/{id}/events`。

<a id="reconnecting-after-a-dropped-stream"></a>
### 断流后重连

SSE 无 replay；掉线期间的事件不会从新流补发。每次重连**先开流，重叠拉历史，按 ID 去重**：

```python
def connect_with_consolidation(client, session_id):
    # 1. Open the SSE stream first
    stream = client.beta.sessions.events.stream(session_id=session_id)

    # 2. Fetch history to cover any gap
    history = client.beta.sessions.events.list(
        session_id=session_id,
    )

    # 3. Yield history first, then stream - dedupe by event.id
    seen = set()
    for ev in history.data:
        seen.add(ev.id)
        yield ev
    for ev in stream:
        if ev.id not in seen:
            seen.add(ev.id)
            yield ev
```

<a id="message-queuing"></a>
### 消息排队

**无需等待回复再发下一条**，服务端按序处理，适合快速跟进的聊天桥接：

```ts
const stream = await openStream(sessionId);
// All three go into one session; agent processes them in order
await sendMessage(sessionId, "Summarize the README");
await sendMessage(sessionId, "Actually also check the CONTRIBUTING guide");
await sendMessage(sessionId, "And compare the two");
// Read that stream - agent responds to all three as a coherent turn
```

`events.send()` 通常无需等特定状态。`requires_action`、`budget_reached` 例外，仅接受 settle events，`user.message` 会 400。

<a id="interrupt"></a>
### 中断

`user.interrupt` **插队到待处理消息前面**，使 session idle；预算暂停时会被接受但忽略、不持久化、不改变状态。

```ts
await client.beta.sessions.events.send(sessionId, {
  events: [{ type: 'user.interrupt' }],
});
```

agent 不把 interrupt 当消息，只停止；后续用 user 事件解释新的方向。进行中的 outcome 会标记 `span.outcome_evaluation_end.result: "interrupted"`，但预算暂停时不发生。

中断回合也以 **`stop_reason: end_turn`** 结束，没有专属中断 stop reason；客户端应记住自己是否发送过 interrupt。

对已经 idle 的 session 通常无效；例外是自托管 worker 领取后失败（例如 store 挂载失败），session 停在 `requires_action` 却无 error 事件时，interrupt 会重新排队供下个 worker 领取，见 self-hosted 文档。

多 agent 省略 `session_thread_id` 会中断**所有未归档 thread（含主 thread）**；要只停一个就传其 ID。workflow run 的影响见 multiagent 文档。当前 interrupt ID 可能为空，排查结合 `processed_at` 和前后事件；预算暂停 interrupt 完全不入历史，无从定位。

<a id="reaching-a-session-budget"></a>
### 达到预算

创建时设置预算的 session 在每次模型请求前检查 list cost。达到后暂停 thread，session idle，`stop_reason: budget_reached`，不终止。流中顺序：

1. 各 thread 暂停时 `session.thread_status_idle`，通常 budget_reached。若最后一次请求既越限又完成回合，thread 可为 end_turn，而 session 仍 budget_reached；**以 session 级 stop_reason 判断**。
2. `session.usage` 累计用量/成本快照。
3. `session.status_idle`，budget_reached；usage 始终紧邻它之前。

此时只接受 `user.tool_confirmation`、`user.tool_result`、`user.custom_tool_result`、`user.interrupt`。新工作如 user.message 400；所有 thread 都预算暂停时 interrupt 接受但忽略。一个 thread 等确认、另一个预算暂停时，session 显示 requires_action，照常回传确认，因为 settle 不会直接触发模型请求。有 workflow run 时预算使 run 发 status_idle，恢复后 status_running；预算暂停下 interrupt 不结束 run。

**只有改预算才恢复**：上限改为大于已消耗成本的值（可高于或低于旧上限），或 `"budget": null` 移除；成功更新自动继续。

`session.usage` 含累计 token、四舍五入到美分的 `list_cost {amount, currency}`、并发重叠只计一次的 `active_seconds`（运行时间计费依据）、`server_tool_use` 中 `web_search_requests`、`web_fetch_requests`（后者目前无计量，始终 0），以及已设 budget。它出现在 session 历史和主流，不出现在子 thread 流。session 对象 usage 也有相同累计值；thread usage 各有 list_cost/active_seconds，但**不能加总得到 session 成本**：session 额外计运行时间，各值独立舍入，因此以 session 为权威。要控支出应设平台预算，不用自行轮询后 interrupt。

<a id="event-payloads"></a>
### 事件载荷

`session.status_idle` 的 `stop_reason` 说明停止原因及需要的客户端动作：

```json
{
  "id": "sevt_456",
  "processed_at": "2026-04-07T04:27:43.197Z",
  "stop_reason": {
    "event_ids": [
      "sevt_123"
    ],
    "type": "requires_action"
  },
  "type": "status_idle"
}
```

`span.model_request_end.model_usage` 可用于成本/效率分析：

```json
{
  "type": "span.model_request_end",
  "id": "sevt_456",
  "is_error": false,
  "model_request_start_id": "sevt_123",
  "model_usage": {
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 6656,
    "input_tokens": 3571,
    "output_tokens": 727
  },
  "processed_at": "2026-04-07T04:11:32.189Z"
}
```

`agent.thread_context_compacted` 表示历史被压缩以适配上下文；文档机制说明还提到 `pre_compaction_tokens` 用于表示压缩前大小：

```json
{
  "id": "sevt_abc123",
  "processed_at": "2026-03-24T14:05:15.787Z",
  "type": "agent.thread_context_compacted"
}
```

<a id="archive-and-delete"></a>
### 归档与删除

运行后保留 session，作为用户在 Console 中的排查记录。**只有用户明确要求才** `client.beta.sessions.archive(sessionId)`（只读、不可撤销）或 `client.beta.sessions.delete(sessionId)`（永久删除）。agent、environment 归档也永久生效，新 session 无法再引用，见 overview 的常见陷阱。
