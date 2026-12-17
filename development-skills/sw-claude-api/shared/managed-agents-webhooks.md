<a id="managed-agents---webhooks"></a>
<a id="managed-agentswebhook"></a>
# Managed Agents — Webhook

<!-- 已补充任务阅读指引。 -->

## 使用指引

核对订阅、原始请求验签、去重和资源查询，区分通知与任务触发。不假定投递顺序或只关注成功，注册和修改外部目标需明确授权。

详细参数、字段和代码见下文，示例不代表已在本机执行。


Managed Agents 资源状态变化时，Anthropic 可向你的 HTTPS 端点 POST，代替持续 SSE 或轮询。载荷**精简为事件类型和资源 ID**，收到后获取资源当前状态；每次交付都有 HMAC 签名。

> 本页是 **Anthropic → 你的应用** 的通知。第三方 webhook 触发 `sessions.create()`（如 GitHub push）属于你自己的应用逻辑，没有 Anthropic 专用格式。

---

<a id="register-an-endpoint-console-only"></a>
## 注册端点（仅 Console）

在 **Manage → Webhooks** 注册和轮换 secret，尚无程序化端点管理 API。

| 字段 | 约束 |
|---|---|
| URL | HTTPS、443 端口、可公开解析的主机名 |
| Event types | 按 `data.type` 订阅，只收到已订阅类型 |
| Signing secret | `whsec_` 前缀、32 bytes，**创建时仅显示一次**，妥善保存 |

---

<a id="verify-the-signature"></a>
## 验证签名

每次交付带 `webhook-id`、`webhook-timestamp`、`webhook-signature`。使用 **`client.beta.webhooks.unwrap()`** 验签、拒绝约 5 分钟前的交付并解析事件；从 `ANTHROPIC_WEBHOOK_SIGNING_KEY` 读取 secret。原样传 headers，不要自行假设单个 `X-Webhook-Signature` 头。

```python
import anthropic
from flask import Flask, request

client = anthropic.Anthropic()  # reads ANTHROPIC_WEBHOOK_SIGNING_KEY from env
app = Flask(__name__)


@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        event = client.beta.webhooks.unwrap(
            request.get_data(as_text=True),
            headers=dict(request.headers),
        )
    except Exception:
        return "invalid signature", 400

    if event.id in seen_event_ids:  # dedupe retries - id is per-event, not per-delivery
        return "", 204
    seen_event_ids.add(event.id)

    match event.data.type:
        case "session.status_idled":
            session = client.beta.sessions.retrieve(event.data.id)
            notify_user(session)
        case "vault_credential.refresh_failed":
            alert_oncall(event.data.id)

    return "", 204
```

必须传**原始请求体**；Express `.json()`、Flask `.get_json()` 后重新序列化会改变字节，导致 MAC 失败。其他语言在 SDK 仓库查 `beta.webhooks.unwrap`（`shared/live-sources.md`），不要自行实现验签。

---

<a id="payload-envelope"></a>
## 载荷结构

```json
{
  "type": "event",
  "id": "whe_9d5c1f7e...",
  "created_at": "2026-03-18T14:05:22Z",
  "data": {
    "type": "session.status_idled",
    "id": "session_01XYZ...",
    "organization_id": "8a3d2f1e-...",
    "workspace_id": "c7b0e4d9-..."
  }
}
```

按 `data.type` 分支，按 `data.id` 获取资源，以任意 **2xx** 确认接收。`created_at` 是事件发生时间，交付尝试时间看 `webhook-timestamp`。顶层 `id` 等于 `webhook-id`，按事件而非交付生成，重试不变，按它去重。

---

<a id="supported-datatype-values"></a>
## 支持的 `data.type`

| 值 | 触发条件 |
|---|---|
| `session.status_scheduled` | session 已创建，可接收事件 |
| `session.status_run_started` | 每次转 running |
| `session.status_idled` | 等消息/确认/结果，或预算暂停。载荷不含原因；列事件看最新 `session.status_idle.stop_reason`，session 对象本身无 stop_reason。budget_reached 时 user.message 400，只能改/移除预算恢复 |
| `session.status_rescheduled` | 短暂错误，正在自动重试 |
| `session.status_terminated` | 正常完成或错误终止，并非仅失败 |
| `session.thread_created` | 协调者创建子 thread 或咨询 advisor，见 multiagent 文档 |
| `session.thread_idled` | 仅子 thread，等输入或预算暂停。全 session 预算暂停还发 status_idled，流中 budget_reached；其他 thread 的工具 ask 优先于预算 |
| `session.thread_terminated` | 仅子 thread，工作完成或归档；主 thread 结束使用 session.status_terminated |
| `session.outcome_evaluation_ended` | grader 完成一次评估 |
| `session.updated` | 名称、配置等变化 |
| `session.deleted` | 永久删除，无对象可取，以事件为最终记录 |
| `vault.archived` | vault 归档 |
| `vault.created` | vault 创建 |
| `vault.deleted` | vault 删除，底下每个凭证还发 credential.deleted；无对象可取 |
| `vault_credential.archived` | 直接归档或随 vault 归档 |
| `vault_credential.created` | 凭证创建 |
| `vault_credential.deleted` | 直接或随 vault 删除，无对象可取 |
| `vault_credential.refresh_failed` | MCP OAuth 刷新失败 |
| `agent.created` | agent 创建 |
| `agent.updated` | 发布新版本；未产生新版本的更新不触发 |
| `agent.archived` | agent 归档 |
| `agent.deleted` | 永久删除，无对象可取 |
| `deployment.created` | 计划 deployment 创建 |
| `deployment.updated` | 属性如计划变化 |
| `deployment.paused` | 手动暂停，或不可恢复错误（归档子 agent、归档/缺失环境）自动暂停；限流等可恢复错误不自动暂停 |
| `deployment.unpaused` | 恢复计划 |
| `deployment.archived` | 直接或随 agent 归档/删除而归档 |
| `deployment.deleted` | 永久删除，无对象可取 |
| `deployment_run.started` | **计划** run 开始，手动 run 不发 deployment_run.* |
| `deployment_run.succeeded` | 计划 run 成功创建 session；与 started 使用相同 run ID，取 run.session_id 后跟踪 session |
| `deployment_run.failed` | 未创建 session，取 run.error.type / error.message |
| `environment.created` | 环境创建 |
| `environment.updated` | 至少一字段变化；无变化不发 |
| `environment.archived` | 环境归档；重复归档不发 |
| `environment.deleted` | 含已归档环境的删除，无对象可取 |
| `memory_store.created` | 用户创建，或 Anthropic 管理进程克隆用户 store |
| `memory_store.archived` | store 归档，重复归档不发 |
| `memory_store.deleted` | 含已归档 store 删除，级联 memory/version **不逐项发事件**；此单事件就是信号，无对象可取 |

**有意没有 `memory_store.updated`**。单条 memory、memory version、自托管 work item 都不发 webhook；需要逐 memory 变化时轮询版本端点（memory 文档）。

这些是 **webhook 命名空间**，不同于 SSE 的 `session.status_idle`、`span.outcome_evaluation_end`，不要复用 SSE 常量。

---

<a id="delivery-behavior--pitfalls"></a>
## 交付规则与注意事项

- **可重复交付**，顶层 event.id/webhook-id 不变，按它去重。
- **按产生时订阅状态交付**。未订阅时产生的事件不补发，因此提前订阅。
- **不保证顺序**：idled 可先于 outcome_evaluation_ended，deleted 可先于 archived。**以获取的资源状态驱动逻辑**，不用到达顺序推断。
- **每事件每端点最多尝试三次**，5–120 秒带抖动指数退避。触发自动禁用的响应不重试；最后失败直接丢弃，无排队、无丢失通知。webhook 不是持久日志，必须观察每个状态时用列表/获取协调。
- **每次尝试重写 webhook-timestamp**，重试不会因旧事件时间不满足 SDK 五分钟检查；事件原始时间看 created_at。
- **三种自动禁用条件**，写 disabled_reason，均可在 Console 恢复；禁用期间事件不重放：3xx 首次即禁用、不跟随，原因为 `auto-disabled: endpoint URL returned a redirect (3xx)`；连接时解析为非公开 IP，立即禁用，`auto-disabled: endpoint URL resolved to an invalid address`；持续一段时间失败，`auto-disabled after sustained delivery failures`，按**持续时间而非次数**触发，任一 2xx 重置窗口，单次不稳定事件不足以禁用。
- **精简载荷是设计**：无 stop_reason、outcome_evaluations、secret 等。stop_reason 从 session 事件取，不在 session 对象上；其余按资源取。
