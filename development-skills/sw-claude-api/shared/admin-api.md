<a id="admin-api-organization-management"></a>
# Admin API：组织管理

需要程序化管理 Anthropic organization 的成员、角色、邀请、workspace 与成员、API key、限额、用量／成本、service account、WIF 或 CMEK 时阅读本页。终端客户归属使用独立 User Profiles API，见文末。

Admin API 位于 `https://api.anthropic.com/v1/organizations/*`，用于管理组织。按 **August 26, 2026** 快照，七种 SDK 均提供 `client.beta.organization`，CLI 为 `ant beta:organization`。当前快照也涵盖 Claude Enterprise 的 `.analytics`、`.rbac_groups`、`.rbac_roles`、`.spend_limits`：Enterprise 由 primary owner 在 claude.ai 创建匹配 scopes 的 key（自定义角色读取需 `read:members`），不使用 `sk-ant-admin`。部分 Console organization 的 early-access preview 可用 admin 凭据管理组织及 workspace 支出上限。

Usage and Cost Analytics（`.analytics.usage`／`.analytics.cost`）虽然共用 `.analytics` 入口，却与 Claude Enterprise Analytics 不同，Console 与 Enterprise 均可用。旧 `GET /v1/organizations/usage_report/messages`、`GET /v1/organizations/cost_report` 仍支持，但不在 SDK 中，应使用原始 HTTP。

<a id="authentication"></a>
## 认证

默认 SDK 和 CLI 自动读取以下凭据：

| 凭据 | 环境变量 | HTTP 头 | 范围 |
|---|---|---|---|
| `sk-ant-admin...` 或绑定用户／service account 的 organization-scoped key | `ANTHROPIC_API_KEY` | `x-api-key` 或 `authorization: Bearer` | 大多数端点。 |
| `org:admin` OAuth token | `ANTHROPIC_AUTH_TOKEN` | `authorization: Bearer` | 全部端点，含 OAuth-only。 |

- API 接受两种 key 头；默认发送 `2026-10-21` 的 SDK／CLI 改用 `authorization: Bearer`。
- Service account、federation issuer、federation rule 只接受 `org:admin` OAuth，不接受 API key。
- 同时设置两环境变量时，部分客户端优先 key；使用 bearer token 时应取消 `ANTHROPIC_API_KEY`。
- Admin key 由 organization admin 在 Console 创建。
- Workspace-scoped key 除 `GET /v1/organizations/me` 外不可用；admin 凭据不可用于 Messages API。
- `org:admin` 不受 workspace 绑定限制，可访问整个 organization。

**交互式 OAuth**：使用独立 admin profile，避免日常命令获得提升权限。token 短期有效，401 时重新导出；profile 与 scope 机制见 `shared/anthropic-cli.md`。

```bash
ant auth login --profile admin --scope "org:admin"
export ANTHROPIC_AUTH_TOKEN=$(ant auth print-credentials --profile admin --access-token)
# When done: unset ANTHROPIC_AUTH_TOKEN && ant profile activate default
```

**自动化工作负载（CI）**：使用目标为 organization_role `admin` 的 service account、scope 为 `org:admin` 的 federation rule；该规则必须由人在 Claude Console 创建。配置以下环境变量，无参构造 SDK／CLI 后由凭据链自动交换和刷新 token。

```bash
export ANTHROPIC_FEDERATION_RULE_ID=fdrl_...       # the org:admin rule
export ANTHROPIC_ORGANIZATION_ID=<org-uuid>
export ANTHROPIC_SERVICE_ACCOUNT_ID=svac_...       # optional: the rule's target service account
export ANTHROPIC_IDENTITY_TOKEN_FILE=/path/to/jwt  # or ANTHROPIC_IDENTITY_TOKEN
```

原始 HTTP 每次还需 `anthropic-version`，如 `2026-10-21`。

<a id="fields-removed-in-api-version-2026-10-21"></a>
## API 版本 `2026-10-21` 移除的字段

`shared/api-version-migration.md` 的 Set the version 表所列 SDK／CLI 默认发送该版本。以下旧响应字段会直接消失而不报错，应改读新字段。

| 端点 | 旧字段 | 新字段 |
|---|---|---|
| RBAC groups：create、list、retrieve、update | `roles` | `role_ids` |
| RBAC group members：list、add、remove | `group_id` | `rbac_group_id` |
| RBAC roles：list、retrieve | `name` | `display_name` |
| Organization／workspace rate limits：list、设置 workspace 限额 | `group_type` | `group.type` |
| API keys：list、retrieve、update | `workspace_id` | `scope`，语义见下文 |
| Enterprise Analytics 用户用量／成本报告 | `actor.email` | `actor.email_address` |
| Enterprise Analytics 活动摘要 | `summaries` | `data` |

`2023-06-01` 的 key.workspace_id 在 Default Workspace 和全 workspace key 两种情况均为 `null`。`2026-10-21` 的 `scope.workspace_id` 是实际 ID，包含 Default Workspace；全 workspace key 为 `scope: {"type": "organization"}`，不存在 `workspace_id`。`group_type` 查询参数与 API key 列表的 `workspace_id` 过滤参数不变，迁移见版本指南的变更 4。

<a id="endpoint-coverage"></a>
## 端点覆盖

SDK 列采用 Python 拼写，其他语言命名见后表。

| 资源 | REST 路径 | SDK（`client.beta.organization` 后接） | CLI（`ant beta:organization` 后接） |
|---|---|---|---|
| Organization 信息 | `GET /v1/organizations/me` | `.retrieve()` | `retrieve` |
| 成员 | `/v1/organizations/users` | `.users`：`list`、`update`、`remove` | `:users list\|update\|remove` |
| 邀请 | `/v1/organizations/invites` | `.invites`：`create`、`list`、`delete` | `:invites create\|list\|delete` |
| Workspace | `/v1/organizations/workspaces` | `.workspaces`：`create`、`retrieve`、`list`、`update`、`archive` | `:workspaces create\|list\|update\|archive` |
| Workspace 成员 | `/v1/organizations/workspaces/{id}/members` | `.workspaces.members`：`add`、`list`、`update`、`remove` | `:workspaces:members add\|list\|update\|remove` |
| API key | `/v1/organizations/api_keys` | `.api_keys`：`list`、`update` | `:api-keys list\|update` |
| Organization 限额 | `GET /v1/organizations/rate_limits` | `.rate_limits.list(model=..., group_type=...)` | `:rate-limits list` |
| Workspace 限额 | `GET /v1/organizations/workspaces/{id}/rate_limits` | `.workspaces.rate_limits.list(workspace_id)` | `:workspaces:rate-limits list` |
| Service account（*） | `/v1/organizations/service_accounts` | `.service_accounts`：`create`、`list`、`archive` | `:service-accounts create\|list\|archive` |
| Federation issuer（*） | `/v1/organizations/federation_issuers` | `.federation.issuers`：`create`、`list`、`archive` | `:federation:issuers create\|list\|archive` |
| Federation rule（*） | `/v1/organizations/federation_rules` | `.federation.rules`：`create`、`list`、`archive` | `:federation:rules create\|list\|archive` |
| CMEK 外部 key | `/v1/organizations/external_keys` | `.external_keys`：`create`、`validate` | - |
| 用量与成本分析（beta） | `/v1/organizations/analytics/usage`、`/v1/organizations/analytics/cost` | `.analytics.usage.list`、`.analytics.cost.list` | `:analytics:usage list`、`:analytics:cost list` |

（*）仅接受 `org:admin` bearer token。将 CMEK key 绑定 workspace 使用 `client.beta.organization.workspaces.update("<workspace-id>", external_key_id="ekey_...")`。

<a id="per-language-naming--pagination"></a>
## 各语言命名与分页

| 语言 | 成员列表示例 | 分页 |
|---|---|---|
| Python | `client.beta.organization.users.list(limit=10)` | 直接迭代自动翻页，limit 为每页数量。 |
| TypeScript | `client.beta.organization.users.list({ limit: 10 })`；子资源为 `apiKeys`、`rateLimits`、`serviceAccounts`、`externalKeys` | `for await` 自动翻页。 |
| C# | `client.Beta.Organization.Users.List(new() { Limit = 10 })` | `await foreach (var u in page.Paginate())`。 |
| Go | `client.Beta.Organization.Users.ListAutoPaging(ctx, params)`；组织信息为 `Organization.Get(ctx)` | `.Next()`／`.Current()`。 |
| Java | `client.beta().organization().users().list(params)`；参数如 `UserListParams.builder().limit(10).build()` | `.autoPager()`。 |
| PHP | `$client->beta->organization->users->list(limit: 10)` | 此处普通调用仅单页，遍历 `->getItems()`；尚未接入自动分页 helper。 |
| Ruby | `client.beta.organization.users.list(limit: 10)` | 此处普通调用仅单页，遍历 `.data`；尚未接入自动分页 helper。 |
| CLI | `ant beta:organization:users list --limit 10` | 成员、邀请、workspace、workspace 成员、key 列表的 `--limit` 限制总结果，区别于大多数 ant 命令的 page-size 语义。 |
| curl | `GET /v1/organizations/users?limit=10` | 每请求一页，游标见 Admin API reference。 |

限额列表 `rate_limits`、`workspaces.rate_limits` 也必须分页。Go 参数类型如 `anthropic.BetaOrganizationUserListParams`，Limit 用 `anthropic.Int(10)`；Java builder 来自 `com.anthropic.models.beta.organization.*`。

```go
users := client.Beta.Organization.Users.ListAutoPaging(ctx, anthropic.BetaOrganizationUserListParams{Limit: anthropic.Int(10)})
for users.Next() {
	user := users.Current() // ...
}
if err := users.Err(); err != nil { /* handle */ }
```

```java
for (var user : client.beta().organization().users().list(params).autoPager()) { /* ... */ }
```

<a id="examples"></a>
## 示例

以下使用 Python 方法名，其他语言按上表映射；代码中的操作保持相同语义。

```python
# Organization info
org = client.beta.organization.retrieve()

# List members (iterator auto-fetches more pages; limit = page size)
for user in client.beta.organization.users.list(limit=10):
    print(f"{user.id}: {user.email} ({user.role})")

# Change a member's role / remove a member
client.beta.organization.users.update("user_...", role="developer")
client.beta.organization.users.remove("user_...")

# Invite someone
client.beta.organization.invites.create(email="user@example.com", role="developer")

# Create a workspace and add a member to it
ws = client.beta.organization.workspaces.create(name="Production")
client.beta.organization.workspaces.members.add(
    ws.id, user_id="user_...", workspace_role="workspace_developer"
)

# Deactivate / rename an API key
client.beta.organization.api_keys.update("apikey_...", status="inactive", name="New Key Name")

# Rate limit reports (optional filters: model=..., group_type=...)
client.beta.organization.rate_limits.list(model="claude-opus-5-5")
client.beta.organization.workspaces.rate_limits.list("wrkspc_...")

# Service accounts + WIF (org:admin OAuth token required)
sa = client.beta.organization.service_accounts.create(name="inference-worker", organization_role="developer")
issuer = client.beta.organization.federation.issuers.create(
    name="github-actions",
    issuer_url="https://token.actions.githubusercontent.com",
    jwks={"type": "discovery"},
)
client.beta.organization.federation.rules.create(
    name="gha-deploy",
    issuer_id=issuer.id,
    match={"subject_prefix": "repo:my-org/my-repo:ref:refs/heads/main",
           "claims": {"repository_owner": "my-org"}},
    target={"type": "service_account", "service_account_id": sa.id},
    workspace_id="wrkspc_...",
    oauth_scope="workspace:developer",
    token_lifetime_seconds=600,
)

# CMEK: register, validate, then attach an external key to a workspace
# (on Claude Platform on AWS the client differs and there is no validate step: see Platform Restrictions)
key = client.beta.organization.external_keys.create(
    display_name="prod-key", geo="us",
    provider_config={"type": "aws", "kms_arn": "arn:aws:kms:..."},
)
client.beta.organization.external_keys.validate(key.id)
client.beta.organization.workspaces.update("wrkspc_...", external_key_id=key.id)
```

<a id="usage-and-cost-analytics-beta"></a>
## 用量与成本分析（beta）

`GET /v1/organizations/analytics/usage` 返回 token／请求数，`GET /v1/organizations/analytics/cost` 返回费用；可按 `model`、`workspace_id`、`api_key_id`、`service_tier`、`product`、`actor` 等维度查询。curl 每次需 `anthropic-beta: analytics-usage-cost-2026-08-24`，参数名含 `[]` 时用 `--globoff`。SDK／ant 自动加头并翻页；此处 PHP 可用 `pagingEachItem()`，Ruby 可用 `auto_paging_each`，与普通 Admin 列表的单页限制不同。完整参数和旧报告映射见文末官方文档。

- **时间范围**：`starting_at` 必填，不早于 2026-01-01 且在最近 365 天。一次最多 31 天，`1m` 桶最多 24 小时，长区间拆分。两端向下对齐 UTC 桶边界；不设桶宽则对齐小时。比较两次读取时使用两者都不会移动的边界，例如 `1d` 对比用 UTC 午夜。
- **行与桶**：`time_bucket_width` 可为 `1m`／`1h`／`1d`，无默认值；设置后还需 `ending_at`。不设时每组 `group_by[]` 组合一行覆盖整段范围。`order_by` 默认大值优先；有桶宽时 `order_by=time` 给最新桶在前的时间序列，`order=asc` 改旧桶在前；空桶无行。
- **分页**：limit 计行，默认 20、最大 1,000；`/cost` 按 `cost_type`／`token_type` 拆出的额外行不计入。curl 在 `has_more` 为 true 时保持参数并传 `page=<next_page>`；410 表示数据刷新导致游标过期，重新从第一页开始。
- **分组与过滤**：最多五个 `group_by[]`，未分组维度为 `null`。cost 可额外按 cost_type／token_type 分，不占五项；旧 cost 的 `description` 分组不再提供。过滤条件对两个新端点均适用。
- **空结果**：范围内还无数据时 `data` 空且 `data_refreshed_at: null`。未知 ID、拼错的 `models[]` 不报错而是零匹配；Enterprise 的 api_key_id／workspace_id／service_tier 过滤也可能零匹配，不能直接视为无支出。
- **新鲜度**：通常延迟 4 小时，最多 24 小时；`data_refreshed_at` 标记完整数据截止。稳定比较需 ending_at 不晚于已观察的该时间。结算月仍可能修订，账单以 invoice 为准。
- **金额**：`amount` 是折扣后、credits 前费用，`list_amount` 是标价，两者都是以美分计的十进制字符串。Priority commitment 请求在 usage 为 `service_tier: "priority"`，cost 的 token 费用为零，承诺费不包含在数据中。
- **凭据**：Console 用 Admin key 或 `org:admin`；Enterprise 用 `read:analytics` key。P-AWS 需 `ListAccountUsage`／`ListAccountCost` IAM action，每次仅覆盖端点 region 的 workspace。Anthropic managed Google Cloud 用 organization 级 URL、`usageAnalytics.list`／`costAnalytics.list` 权限。
- **旧 Admin 报告**：`/v1/organizations/usage_report/messages` 与 `/v1/organizations/cost_report` 无日期下限，适合 2026-01-01 前或 365 天以前。Console 两者都有，Anthropic managed Google Cloud 仅 usage，P-AWS 均无。limit 计桶，1d／1h／1m 默认 7／24／60、上限 31／168／1,440，按 has_more／next_page 翻页；重复轮询约每分钟一次。今日 token 用 usage_report/messages 的 `bucket_width=1h` 或 `1m`，约延迟 30 分钟且桶结束后才出现；1d 截到最近 UTC 午夜。cost_report 仅日级、截止最近午夜，且不含 Priority Tier 成本。今日金额只能查新 analytics/cost，截止其 data_refreshed_at。
- **旧 Enterprise 报告**：`/v1/organizations/analytics/` 下 usage_report、cost_report、user_usage_report、user_cost_report 也为 legacy，仍受新端点的 2026 起始日、365 天回溯和 4–24 小时延迟限制，不能补足当天或 2026 以前数据。

<a id="organization-roles"></a>
## Organization 角色

| 角色 | 权限 |
|---|---|
| `user` | Playground。 |
| `claude_code_user` | Playground 与 Claude Code。 |
| `developer` | Playground 与 API key 管理。 |
| `billing` | Playground 与账单管理。 |
| `admin` | 以上全部及用户管理。 |

此表适用于 Console organization。Enterprise 使用另一套角色，API 仅能分配 `user`／`managed`。Workspace 角色为 `workspace_user`、`workspace_developer`、`workspace_admin`、`workspace_billing`。

<a id="platform-restrictions"></a>
## 平台限制

- **P-AWS**：仅 workspace、CMEK external-key、telemetry destination、usage／cost analytics 端点。经 Amazon gateway，以 AWS 凭据 SigV4 签名；Admin key／OAuth 不适用。没有 external-key validate，绑定 workspace 时验证，也可在 Console 注册绑定。不提供成员、workspace 成员、邀请、key、限额报告、旧 usage／cost。
- **Anthropic managed Google Cloud**：多数端点不提供，Admin key 不适用。新 analytics 与旧 usage_report/messages 使用 organization 级 URL 和 Google 凭据；预定义角色仅 `roles/claude.admin` 含所需权限。没有旧 cost；CMEK 注册、验证、绑定及 workspace 管理在 Console。
- **Claude Enterprise（claude.ai）**：提供成员、邀请、新 analytics，以及 Enterprise 专用 groups／group members 读写、自定义角色读取、spend limits、Enterprise Analytics。使用本文开头说明的 scoped claude.ai key，SDK 入口为 `client.beta.organization`。

<a id="user-profiles-end-customer-attribution"></a>
## User Profiles：终端客户归属

Claude API 的 `/v1/user_profiles` 使用普通 API key。平台、gateway、API 转售等服务应为每个客户注册一次，保存返回的 `uprof_` ID；创建不幂等。每个客户请求携带 `anthropic-user-profile-id`，以便安全处置作用于客户而非整个 organization。SDK／CLI 参数为各语言大小写的 `user_profile_id`。企业客户以公司为一个 profile，不为其每人各建。转售 API 的客户用 `access_type: "passthrough"`，使用产品的客户省略该项（默认 `application`）；无 profile 的请求计为自身使用。

Bedrock 须把 ID 放顶层 `user_profile_id` 请求体字段，且仅在支持的模型／端点上使用，否则可能 400。Bedrock、Vertex、Foundry 没有这些创建端点，应先在 Claude API organization 创建，再关联 AWS account、Google Cloud project 或 Foundry resource 所属 organization；Foundry 仅 Hosted on Anthropic。Bedrock／Vertex 请求成功不代表 ID 匹配有效 profile。步骤和 Bedrock 支持范围见 `https://platform.claude.com/docs/en/manage-claude/user-profiles/platforms.md`。

```python
profile = client.user_profiles.create(  # TypeScript: client.userProfiles.create
    name="Example Corp",
    access_type="passthrough",
    external_user_details={"reference_id": "cust-123"},
)
message = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Hello"}],
    user_profile_id=profile.id,
)
```

完整指南：`https://platform.claude.com/docs/en/manage-claude/user-profiles/attribute-requests.md`

---

<a id="live-docs"></a>
## 官方文档

| 主题 | URL |
| --- | --- |
| Admin API 指南 | `https://platform.claude.com/docs/en/manage-claude/admin-api.md` |
| Admin API 参考 | `https://platform.claude.com/docs/en/api/admin.md` |
| Workspace | `https://platform.claude.com/docs/en/manage-claude/workspaces.md` |
| Rate limits API | `https://platform.claude.com/docs/en/manage-claude/rate-limits-api.md` |
| WIF 管理 | `https://platform.claude.com/docs/en/manage-claude/wif-admin-api.md` |
| 用量与成本分析 | `https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api.md` |
| 旧用量／成本报告（仅 curl） | `https://platform.claude.com/docs/en/manage-claude/usage-cost-api.md` |
