<a id="managed-agents---scheduled-deployments"></a>
# Managed Agents：计划运行 Deployment

**scheduled deployment** 按 cron 周期自主创建 session，适用于夜间分诊、每周合规扫描、每小时监控等固定频率任务。

需 `managed-agents-2026-04-01`，SDK 在 `client.beta.deployments.*` / `client.beta.deployment_runs.*` 自动设置。

<a id="create-a-deployment"></a>
## 创建 deployment

deployment 包含 session 所需 agent、environment、可选文件/GitHub/store/vault，以及 `schedule` 和每轮启动的 `initial_events`：

- `agent`、`environment_id` 必填，形状同 sessions.create（core 文档）。**self_hosted** 可附 memory_store，但需 SDK worker；file、github_repository 需 cloud。Console 自托管表单不提供 store，需 API/SDK 附加，见 self-hosted 文档。
- `initial_events` 至少一个启动事件：`user.message` 或 `user.define_outcome`。单交付物（报告、扫描结果文件、数据集）默认 outcome 并起草 rubric；聊天或没有可检查输出用 message。主要修改外部记录（建单、升级、关闭）也用 message；产生报告/数据集/PR 后再发送或发布仍用 outcome。**deployment initial_events 还接受 system.message，session 不接受。**
- schedule 为 cron `expression` 和 IANA `timezone`，最细到分钟。

```bash
curl -fsSL https://api.anthropic.com/v1/deployments \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21" \
  -H "anthropic-beta: managed-agents-2026-04-01" \
  -H "content-type: application/json" \
  -d @- <<EOF
{
  "name": "Weekly compliance scan",
  "agent": "$AGENT_ID",
  "environment_id": "$ENVIRONMENT_ID",
  "initial_events": [
    {"type": "user.message", "content": [{"type": "text", "text": "Run the weekly compliance scan."}]}
  ],
  "schedule": {
    "type": "cron",
    "expression": "0 20 * * 5",
    "timezone": "America/New_York"
  }
}
EOF
```

```python
deployment = client.beta.deployments.create(
    name="Weekly compliance scan",
    agent=agent.id,
    environment_id=environment.id,
    initial_events=[
        {
            "type": "user.message",
            "content": [{"type": "text", "text": "Run the weekly compliance scan."}],
        },
    ],
    schedule={
        "type": "cron",
        "expression": "0 20 * * 5",
        "timezone": "America/New_York",
    },
)
```

响应为 `depl_` 前缀对象。检查 `schedule.upcoming_runs_at` 的下次触发时间，确认计划解析符合预期：

```json
{
  "id": "depl_01xyz",
  "status": "active",
  "paused_reason": null,
  "schedule": {
    "type": "cron",
    "expression": "0 20 * * 5",
    "timezone": "America/New_York",
    "last_run_at": null,
    "upcoming_runs_at": ["2026-05-09T00:00:00Z", "2026-05-16T00:00:00Z", "2026-05-23T00:00:00Z"]
  }
}
```

`upcoming_runs_at` 显示精确计划，但**实际执行为分散负载会加入抖动：周期的最多 15%，下限 5 秒、上限 9 分钟**。每小时任务可能晚 9 分钟，下游不要假定准点。每组织最多 **1000** 个计划 deployment，更多需联系支持。

<a id="cron-and-timezone-semantics"></a>
### Cron 与时区

- expression：标准 POSIX `minute hour day-of-month month day-of-week`。
- timezone：IANA，如 `"America/Los_Angeles"`。
- DST：按本地钟点匹配，纽约 `"0 20 * * *"` 无论 EST/EDT 都当地晚 8 点。

> 春季跳时不存在的钟点（如 2AM）会**跳过**，秋季重复钟点会**执行两次**。不可漏/重复时用 UTC，或避开本地 1–3AM。

<a id="deployment-budgets"></a>
## Deployment 预算

budget 形状同 session：`{type: "limit", max_list_cost: {amount, currency}}`，amount 为美分整数字符串，仅 USD，见 core 文档。**触发时复制到每个 session**，该 session 按普通预算规则执行。

与 session 更新区别：

- create、update 均可设置，不限创建。
- `budget: null` 清除，之后**可以重新加**。
- 修改仅影响下次触发，已有 session 保持原预算，需单独更新。

<a id="deployment-runs"></a>
## Deployment runs

每次触发尝试，无论成功失败，都写 `drun_` 记录，便于独立于 session 生命周期审计。成功带 session_id，照常用事件流/webhook 跟踪。触发时没有客户端守候，`auto` 未判定或 `always_ask`（MCP 默认）的调用，应由 `session.status_idled` webhook handler 回答，否则无限等待。失败 error.type 解释创建拒绝原因。

```python
# All runs for a deployment
for run in client.beta.deployment_runs.list(deployment_id=deployment.id):
    print(run.created_at, run.session_id or run.error.type)

# Failures only
for run in client.beta.deployment_runs.list(deployment_id=deployment.id, has_error=True):
    print(run.created_at, run.error.type, run.error.message)
```

```typescript
for await (const run of client.beta.deploymentRuns.list({
  deployment_id: deployment.id,
  has_error: true,
})) {
  console.log(run.created_at, run.error?.type, run.error?.message);
}
```

原始 HTTP：`GET /v1/deployment_runs?deployment_id=...&has_error=true`。单条获取 `GET /v1/deployment_runs/{deployment_run_id}`，SDK `client.beta.deployment_runs.retrieve(run_id)`；webhook 的 `data.id` 是 run ID。

失败记录示例：

```json
{
  "type": "deployment_run",
  "id": "drun_01abc124",
  "deployment_id": "depl_01xyz",
  "trigger_context": { "type": "schedule", "scheduled_at": "2026-05-09T00:00:00Z" },
  "session_id": null,
  "error": { "type": "environment_archived_error", "message": "environment `env_01abc` is archived" },
  "agent": { "type": "agent", "id": "agent_01ghi789", "version": 3 },
  "created_at": "2026-05-09T00:00:01Z"
}
```

错误类型包括 `environment_archived_error`、`agent_archived_error`、`vault_not_found_error`、`vault_archived_error`、`session_rate_limited_error`、`unknown_error`。

**计划** run 的 started/succeeded/failed 及 deployment 的 created/updated/paused/unpaused/archived/deleted 都有 webhook，见 webhooks 文档；**手动 run 不发 deployment_run.* 通知**。

<a id="lifecycle-pause--unpause--archive"></a>
## 生命周期：pause / unpause / archive

| 操作 | SDK | 效果 |
|---|---|---|
| 暂停 | `client.beta.deployments.pause(id)` | 停止后续计划触发，已有 session 继续；**仍可手动运行**。paused_reason 为 `{"type": "manual"}` |
| 恢复 | `client.beta.deployments.unpause(id)` | 从下一计划时刻恢复，**不补漏掉的触发**，清除 paused_reason |
| 归档 | `client.beta.deployments.archive(id)` | **终态**，停止计划、不可修改。可逆需求用 pause |

HTTP 为 `POST /v1/deployments/{deployment_id}/pause`，另有 `/unpause`、`/archive`。

<a id="failure-behavior"></a>
### 失败行为

- **限流**：立即记录 session_rate_limited_error，**不重试**，等下一计划；session 内部 API 限流由 session 自行处理。
- **子 agent 归档**：下次触发记录 agent_archived_error 并暂停。更新 agent 移除/替换该子 agent，再以同一 agent ID 更新 deployment 的 agent 字段，使其转向最新版本，然后 unpause；deployment 不会自动跟随 agent 更新。
- **其他不可恢复创建错误**：如 environment_archived_error、vault_archived_error、vault_not_found_error，记失败并**暂停**，paused_reason.error.type 与 run 一致。修资源或改引用，再恢复。
- **主 agent 归档**：同操作自动归档 deployment。**主 agent 删除**：下次计划发现后归档。这两种情况都不记录 run、不再创建 session。

<a id="manual-runs"></a>
## 手动运行

`POST /v1/deployments/{deployment_id}/run`，SDK `client.beta.deployments.run(id)`，立即创建 session 并记录 trigger_context.type 为 manual。适合启用计划前测试，**暂停期间也可运行**。
