<a id="managed-agents---common-client-patterns"></a>
# Managed Agents：常见客户端模式

以下是驱动 Managed Agent session 的客户端模式，示例采用 TypeScript。其他语言见 `{lang}/managed-agents/README.md`，cURL/C# 见 `curl/managed-agents.md`。

---

<a id="1-lossless-stream-reconnect"></a>
## 1. 断流重连并补齐事件

**问题**：SSE 不重放。直接重连从当前时刻开始，掉线期间事件会丢失。

**处理**：先打开新流，在消费流之前用 `events.list()` 读取完整历史，再按事件 ID 去重。

```ts
const seenEventIds = new Set<string>()
const stream = await client.beta.sessions.events.stream(session.id)

// Stream is now open and buffering server-side. Read history first.
for await (const event of client.beta.sessions.events.list(session.id)) {
  seenEventIds.add(event.id)
  handle(event)
}

// Tail the live stream. Dedupe only gates handle() - terminal checks must run
// even for already-seen events, or a terminal event that was in the history
// response gets skipped by `continue` and the loop never exits.
for await (const event of stream) {
  if (!seenEventIds.has(event.id)) {
    seenEventIds.add(event.id)
    handle(event)
  }
  if (event.type === 'session.status_terminated') break
  if (event.type === 'session.status_idle' && event.stop_reason.type !== 'requires_action') break
}
```

去重只控制 `handle()`，终态判断仍要对重复事件执行，否则历史里已有终态、实时流跳过它后会一直不退出。

---

<a id="2-processed_at---queued-vs-processed"></a>
## 2. 用 `processed_at` 区分排队与已处理

事件处理结束时设置 ISO 8601 `processed_at`。`user.message`、`user.interrupt`、`user.tool_confirmation` 排在前面事件之后时为 `null`，处理后再带时间回显，因此同一事件可出现两次。预算暂停时 interrupt 被接受但忽略，不出现，见 events 文档。

**三类跳过排队阶段**：`user.define_outcome`、`user.custom_tool_result`、`user.tool_result` 收到即处理，首次回显就有时间。pending → acknowledged UI 不能假定首次必为 null，否则无法完成确认。

```ts
for await (const event of stream) {
  if (event.type === 'user.message') {
    if (event.processed_at == null) onQueued(event.id)
    else onProcessed(event.id, event.processed_at)
  }
}
```

本地乐观渲染消息与服务端 ID 的对应由应用决定，通常用 `events.send()` 返回值或 FIFO。

---

<a id="3-interrupt-a-running-session"></a>
## 3. 中断运行中的 session

发送 `user.interrupt` 后，session 到安全边界才转 idle。

```ts
await client.beta.sessions.events.send(session.id, {
  events: [{ type: 'user.interrupt' }],
})

// Drain until the session is truly done - see Pattern 5 for the full gate.
for await (const event of stream) {
  if (event.type === 'session.status_terminated') break
  if (
    event.type === 'session.status_idle' &&
    event.stop_reason.type !== 'requires_action'
  ) break
}
```

`interrupt.ts` 示例在看到 `span.model_request_start` 后立即中断，持续读取到 idle，再通过 `sessions.retrieve()` 查看。

---

<a id="4-tool_confirmation-round-trip"></a>
## 4. 工具确认回传

`always_ask` 或 `auto` 无法判定时，`agent.tool_use` / `agent.mcp_tool_use` 带 `evaluated_permission === 'ask'`，session idle 等决定。回传 `user.tool_confirmation`。

```ts
for await (const event of stream) {
  if ((event.type === 'agent.tool_use' || event.type === 'agent.mcp_tool_use') && event.evaluated_permission === 'ask') {
    await client.beta.sessions.events.send(session.id, {
      events: [{
        type: 'user.tool_confirmation',
        tool_use_id: event.id,         // not a toolu_ id - use event.id
        result: (await approve(event)) ? 'allow' : 'deny', // you write approve(): ask a person or apply your own rule; deny when unattended
        // deny_message: '...',        // optional, only with result: 'deny'
      }],
    })
  }
}
```

- `tool_use_id` 是事件 ID（通常 `sevt_...`），不是 `toolu_...`。
- result 为 `'allow' | 'deny'`，`deny_message` 向 agent 解释拒绝原因。
- 多个待处理调用逐事件各回应一次。
- 以 `evaluated_permission === 'ask'` 为条件，覆盖两种策略。`auto` 已拒绝的调用（`deny`、`evaluation.evaluated_permission.reason_code === 'high_risk'`）直接返回错误工具结果，session 继续；对它发确认会 400。
- 审计记录 `event.evaluation` 的 type/reason_code；只对已知值分支，未知值透传，避免新枚举破坏客户端。

示例见 `tool-permissions.ts`。

---

<a id="5-correct-idle-break-gate"></a>
## 5. 正确判断何时停止读流

不能仅遇到 idle 就退出。并行工具、待确认、自定义结果等待都可能暂时 idle。`terminated` 或 idle 且 stop_reason **不是 requires_action** 时才退出。budget_reached 只能改预算恢复；不打算更改/移除预算时也退出。

```ts
for await (const event of stream) {
  handle(event)
  if (event.type === 'session.status_terminated') break
  if (event.type === 'session.status_idle') {
    if (event.stop_reason.type === 'requires_action') continue // waiting on you - handle it
    break // end_turn, retries_exhausted, or budget_reached - see list below
  }
}
```

| `stop_reason.type` | 处理 |
|---|---|
| `requires_action` | 等客户端确认/结果，应处理后继续。**自托管例外**：若无可回答的 ask/custom-tool 事件，可能 worker 领取失败（常为 store 挂载错误，仅宿主日志可见）；不能无限 continue，应说明、修复宿主，再 user.interrupt 重新排队，见 self-hosted 排查 |
| `retries_exhausted` | 终态失败，退出后 retrieve 查错误 |
| `end_turn` | 正常完成 |
| `budget_reached` | 达消费上限暂停；不是终止，事件不能恢复。改（通常提高）或移除 budget 才恢复，或当作本次结束；此前紧邻 `session.usage` 给最终成本，见 core 预算部分 |

---

<a id="6-post-idle-status-write-race"></a>
## 6. idle 事件与查询状态的写入时差

SSE idle 略早于可查询状态更新，立刻 delete/archive 会偶发 400 “cannot delete/archive while running”。**仅当用户要求归档/删除时**先查询：

```ts
let s
for (let i = 0; i < 10; i++) {
  s = await client.beta.sessions.retrieve(session.id)
  if (s.status !== 'running') break
  await new Promise(r => setTimeout(r, 200))
}
if (s?.status !== 'running') {
  await client.beta.sessions.archive(session.id)
} // else: still running after 2s - don't archive, let it settle or escalate
```

有未结束 workflow run 时，仅看状态还不够：idle 也可能 400，成功 archive 会结束 run。先让 agent 停止 runs，或等每个 run 结束，见 multiagent 的运行期间约束。

---

<a id="7-stream-first-then-send"></a>
## 7. 先开流，再发送启动事件

否则 agent 可能在消费者连接前产生首批事件。

```ts
const stream = await client.beta.sessions.events.stream(session.id)
await client.beta.sessions.events.send(session.id, {
  events: [{ type: 'user.message', content: [{ type: 'text', text: 'Hello' }] }],
})
for await (const event of stream) { /* ... */ }
```

---

<a id="8-file-mount-gotchas"></a>
## 8. 文件挂载注意事项

**挂载副本与原上传文件的 file_id 不同**，session 创建时生成会话范围副本。

```ts
const uploaded = await client.beta.files.upload({ file })
// uploaded.id         -> the original file
const session = await client.beta.sessions.create({
  /* ... */
  resources: [{ type: 'file', file_id: uploaded.id, mount_path: '/data.csv' }],
})
// session.resources[0].file_id !== uploaded.id  <- different IDs
```

原文件一直保留到 `files.delete(uploaded.id)`；会话副本随 session 回收。mount_path 必须绝对路径，见 environments 文档。

---

<a id="9-secrets-for-non-mcp-apis-and-clis---keep-them-host-side-via-custom-tools"></a>
## 9. 用自定义工具把非 MCP secret 留在宿主

**场景**：调用需 API key、token、服务账户凭证的第三方 API/CLI，但不能或不愿放入 vault。

cloud 环境优先考虑 vault `environment_variable`：shell 只见占位符、真实值出站替换，见 tools 的 Vaults。以下情况使用宿主自定义工具：**self_hosted** 尚不支持环境变量凭证；客户端本地校验格式不接受占位符；secret 不能离开自有基础设施；需要宿主二进制程序。

把鉴权调用移到客户端：agent 声明自定义工具，SSE 读取进程收到 `agent.custom_tool_use` 后使用自己的凭证执行，再回 `user.custom_tool_result`，容器看不到 key。

```ts
// Agent template: declare the tool, no credentials
tools: [{ type: 'custom', name: 'linear_graphql', input_schema: { /* query, vars */ } }]

// Orchestrator: handle the call with host-side creds
for await (const event of stream) {
  if (event.type === 'agent.custom_tool_use' && event.name === 'linear_graphql') {
    const result = await linear.request(event.input.query, event.input.vars) // host's key
    await client.beta.sessions.events.send(session.id, {
      events: [{
        type: 'user.custom_tool_result',
        custom_tool_use_id: event.id,
        content: [{ type: 'text', text: JSON.stringify(result) }],
      }],
    })
  }
}
```

同样适用于 `gh`、本地评测脚本等需要宿主鉴权或程序的操作。此机制**不暴露公共端点**：请求沿已用 Anthropic key 鉴权的 SSE 到客户端，结果用同一 key 经 `events.send()` 回传，没有匿名监听服务。

**不要把 key 放进 system prompt 或用户消息**。它们会持久化在事件历史、由 `events.list()` 返回，并进入压缩摘要，在 session 生命周期内可通过 API 读取。
