<a id="managed-agents---environments--resources"></a>
# Managed Agents：环境与资源

<a id="environments"></a>
## 环境

创建 session 必须指定 environment_id。环境是**可复用的容器配置模板**，可按数据分析、web 开发等用途选择不同包；Anthropic 管理扩缩、容器生命周期和工作编排。

<a id="networking"></a>
### 网络

| 策略 | 含义 |
|---|---|
| `unrestricted` | 全部出站访问，通用安全阻止名单除外 |
| `limited` | 默认拒绝，用 allowed_hosts / allow_package_managers / allow_mcp_servers 显式放行 |

```json
{
  "networking": {
    "type": "limited",
    "allow_package_managers": true,
    "allow_mcp_servers": true,
    "allowed_hosts": ["api.example.com"]
  }
}
```

limited 三字段均可省略。allow_package_managers 默认 false，放行 PyPI/npm 等；allow_mcp_servers 默认 false，允许已配置的 MCP 端点，无需再列 allowed_hosts。裸主机只匹配自身：example.com 不匹配 www.example.com；`*.example.com` 匹配子域但不含根域。

**MCP**：limited 下必须允许 MCP 或逐主机加入 allowed_hosts，否则创建 session 返回 400 并列被阻断主机。

**包**：limited 下 packages 需要 allow_package_managers=true，否则 400；仅列 registry 主机不足。

**allowed_hosts 也限制在 Anthropic 服务器执行的 web_search/web_fetch**。不匹配的 fetch 返回工具错误，search 省略该主机结果；两个 allow_* 不给 web 工具额外主机。空列表使两者无页面/搜索结果。为 web 放行也同时向沙箱开放。unrestricted 和自托管不以环境网络限制这些工具。任务不需 web 时显式 enabled=false；需要时在 allowed_hosts 和工具 allowed_domains 都列站点，或 blocked_domains 排除。开关/域名表在工具集 configs，见 tools 文档。

<a id="creating-an-environment"></a>
### 创建环境

SDK 自动加 managed-agents-2026-04-01，TypeScript 示例：

```ts
const env = await client.beta.environments.create({
  name: "my_env",
  config: {
    type: "cloud",
    networking: { type: "limited", allow_package_managers: true, allow_mcp_servers: true },
  },
});
```

<a id="self-hosted-sandboxes"></a>
### 自托管沙箱

`config: {type: "self_hosted"}` 把 bash/文件/代码执行移到自己的容器，agent 循环仍在 Anthropic，由仅出站轮询 worker 连接。networking 不适用，出站由你控制。file、github_repository、memory store 行为不同，见 self-hosted 文档的 worker/凭证/对比。

<a id="environment-crud"></a>
### 环境增删改查

| 操作 | 方法 | 路径 | 说明 |
|---|---|---|---|
| 创建 | `POST` | `/v1/environments` | |
| 列表 | `GET` | `/v1/environments` | 分页 limit、after_id、before_id |
| 获取 | `GET` | `/v1/environments/{id}` | |
| 更新 | `POST` | `/v1/environments/{id}` | 仅影响**新容器**，已有 session 保持原配置 |
| 删除 | `DELETE` | `/v1/environments/{id}` | 返回 204 |
| 归档 | `POST` | `/v1/environments/{id}/archive` | 只读，已有 session 继续，新 session 不能引用，无 unarchive |

---

<a id="resources"></a>
## 资源

session 可附文件、GitHub 仓库、memory store。创建时解析资源，错误 file_id/不可达仓库在 create 暴露，不等运行中。创建本身**不启动工作、不一定配置沙箱**；无 initial_events 时仅注册，首次需要才准备沙箱，见 core。每 session 最多 **999** 个 file，多仓库支持；memory_store 最多 **8**，见 memory 文档。

<a id="file-uploads-input---host---agent"></a>
### 输入文件：宿主到 agent

先 Files API 上传，再引用 file_id，可选 mount_path：

```ts
// 1. Upload
const file = await client.beta.files.upload({
  file: fs.createReadStream("data.csv"),
});

// 2. Attach as a session resource
const session = await client.beta.sessions.create({
  agent: agent.id,
  environment_id: envId,
  resources: [
    { type: "file", file_id: file.id, mount_path: "/data.csv" }
  ],
});
```

**文件 mount_path 以 `/mnt/session/uploads/` 为根**：`"/data.csv"` 实际在 `/mnt/session/uploads/data.csv`，不是系统根目录。

mount_path 可选，设置时应为绝对形式；省略则 `/mnt/session/uploads/<file_id>`。提示词应指向完整实际路径。自动创建父目录；agent 默认工作目录 `/workspace`；输入文件只读，修改版另存。

<a id="session-outputs-output---agent---host"></a>
### 输出文件：agent 到宿主

agent 写 `/mnt/session/outputs/` 的文件自动由 Files API 捕获，之后可列出/下载：

```ts
// After the turn completes, list output files scoped to this session:
for await (const f of client.beta.files.list({
  scope_id: session.id,
  betas: ["managed-agents-2026-04-01"],
})) {
  console.log(f.filename, f.size_bytes);
  const resp = await client.beta.files.download(f.id);
  const text = await resp.text();
}
```

**要求：**

- 启用 write 或 bash 才能产出文件。
- session 范围 files.list/download 捕获 `/mnt/session/outputs/`。
- 过滤名为 **scope_id**，HTTP `?scope_id=<session_id>`。需要 Managed Agents beta 头，client.beta.files 不自动加，显式传 `betas: ["managed-agents-2026-04-01"]`；原始 HTTP 发同名头。list 使用 beta namespace 是为了传头；上传/下载也可 client.files。至少 @anthropic-ai/sdk 0.88.0 或 Python anthropic 0.92.0，旧版无 scope_id 类型。CLI 用 `ant beta:files list --scope-id <session_id> --beta managed-agents-2026-04-01`。
- 原样使用 create 返回的 session ID（如 sesn_011CZx...），API 验证前缀。
- idle 到列表索引约延迟 1–3 秒，空时重试一两次。

> scope_id 不可用的后备：发 follow-up message，让 agent read 输出目录各文件并返回内容，以 agent.message 传回。仅适用文本、消耗输出 token，用于解阻，不作主要路径。

由此可双向传文件：输入参考数据、取回产物。

<a id="github-repositories"></a>
### GitHub 仓库

初始化时在执行前克隆，agent 可通过 bash/git 读、改、提交、推送。多仓库每个一个 resources 项；有缓存，同仓库后续 session 更快。

cloud 挂仓库还从根 `.claude/skills` 加载 skills，按启动检出状态发现一次，见 tools 的仓库 skills。

仓库绑定整个 session，要换仓库应新建 session；运行中**可以轮换 authorization_token**：`client.beta.sessions.resources.update(resource_id, {session_id, authorization_token})`，resource ID 由 create/resources.list 返回。

| 字段 | 必填 | 说明 |
|---|---|---|
| `type` | 是 | github_repository |
| `url` | 是 | 仓库 URL |
| `authorization_token` | 是 | 有仓库权限的 GitHub PAT，**响应不回显** |
| `mount_path` | 否 | 默认 `/workspace/<repo-name>` |
| `checkout` | 否 | `{type: "branch", name: "..."}` 或 `{type: "commit", sha: "..."}`，默认分支 |

fine-grained PAT：`Contents: Read` 只克隆，`Contents: Read and write` 推送修改与创建 PR。

authorization_token **不进入容器**。附加仓库的 git pull/push、GitHub REST 经 Anthropic git 代理，在请求离开沙箱后注入，容器代码（含 agent 编写的代码）无法读取它。

> **PR 还需 GitHub MCP**：仓库资源只提供文件+git。编辑挂载仓库 → bash 推分支（git proxy 用 authorization_token）→ MCP create_pull_request（vault 鉴权），见 tools 文档。

**TypeScript：**

```ts
// 1. Create the agent - declare GitHub MCP (no auth here)
const agent = await client.beta.agents.create(
  {
    name: 'GitHub Agent',
    model: 'claude-opus-5-5',
    mcp_servers: [
      { type: 'url', name: 'github', url: 'https://api.githubcopilot.com/mcp/' },
    ],
    tools: [
      {
        type: 'agent_toolset_20260401',
        default_config: { enabled: true, permission_policy: { type: 'auto' } },
        configs: [
          { name: 'web_fetch', enabled: false },
          { name: 'web_search', enabled: false },
        ],
      },
      { type: 'mcp_toolset', mcp_server_name: 'github' },
    ],
  },
);

// 2. Start a session - attach vault for MCP auth + mount the repo
const session = await client.beta.sessions.create({
  agent: agent.id,
  environment_id: envId,
  vault_ids: [vaultId],  // vault contains the GitHub MCP OAuth credential
  resources: [
    {
      type: 'github_repository',
      url: 'https://github.com/owner/repo',
      authorization_token: process.env.GITHUB_TOKEN,  // repo clone token (!= MCP auth)
      checkout: { type: 'branch', name: 'main' },
    },
  ],
});
```

**Python:**

```python
import os

agent = client.beta.agents.create(
    name="GitHub Agent",
    model="claude-opus-5-5",
    mcp_servers=[{
        "type": "url",
        "name": "github",
        "url": "https://api.githubcopilot.com/mcp/",
    }],
    tools=[
        {
            "type": "agent_toolset_20260401",
            "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
            "configs": [
                {"name": "web_fetch", "enabled": False},
                {"name": "web_search", "enabled": False},
            ],
        },
        {"type": "mcp_toolset", "mcp_server_name": "github"},
    ],
)

session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=env_id,
    vault_ids=[vault_id],  # vault contains the GitHub MCP OAuth credential
    resources=[{
        "type": "github_repository",
        "url": "https://github.com/owner/repo",
        "authorization_token": os.environ["GITHUB_TOKEN"],  # repo clone token (!= MCP auth)
        "checkout": {"type": "branch", "name": "main"},
    }],
)
```

---

## Files API

上传/管理 session 输入文件，并下载 `/mnt/session/outputs/` 产物。

| 操作 | 方法 | 路径 | SDK |
|---|---|---|---|
| 上传 | `POST` | `/v1/files` | `client.beta.files.upload({ file })` |
| 列表 | `GET` | `/v1/files?scope_id=...` | `client.beta.files.list({ scope_id, betas: ["managed-agents-2026-04-01"] })` |
| 元数据 | `GET` | `/v1/files/{id}` | `client.beta.files.retrieveMetadata(id)` |
| 下载 | `GET` | `/v1/files/{id}/content` | `client.beta.files.download(id)` → `Response` |
| 删除 | `DELETE` | `/v1/files/{id}` | `client.beta.files.delete(id)` |

scope_id 限定该 session 输出目录文件；省略时返回账户全部上传文件。
