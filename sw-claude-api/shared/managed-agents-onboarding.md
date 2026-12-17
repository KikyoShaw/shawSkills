<a id="managed-agents---onboarding-flow"></a>
# Managed Agents：入门采访流程

> **通过 `/sw-claude-api managed-agents-onboard` 进入？** 按下面流程提问，不把采访摘要当作交付。**后面是 URL**（`/sw-claude-api managed-agents-onboard https://...`）时，页面替代采访，改读 `shared/managed-agents-onboarding-from-url.md`。**后面是模板名**（`/sw-claude-api managed-agents-onboard deep-researcher`；名称为 `shared/managed-agents-quickstarts/` 文件 stem）时，读 `shared/managed-agents-onboarding-from-quickstart.md`。用户描述任务后，若有合适模板，继续前只推荐一次。

Managed Agents 由 Anthropic 运行 agent 循环，并为每个 session 配置工具执行沙箱；`self_hosted` 时由自己的 worker 执行，见 self-hosted 文档。你提供可复用、有版本的 **agent 配置**（工具、skills、模型、system prompt）和跨 agent 复用的 **environment 配置**。每次运行是一个 **session**。

流程是**描述 → agent → environment → session**，与 Console 快速入门一致：先明确价值，再处理凭证。§2 在设计用到服务时提示需要什么凭证，§4 session 配置时一次收集、通过 sessions.create 绑定并做 smoke test。字段细节同时参考 `shared/managed-agents-core.md`，本页保留完整采访流程。

---

<a id="1-describe-the-task"></a>
## 1. 描述任务

**先简短介绍，再只问一个开放问题，不猜需求、不发问卷。** 可用自己的话表达：

> Managed Agents 由 Anthropic 托管循环、沙箱和基础设施，你定义 agent 即可。我们先配置 agent，再确定环境，最后做一次真实 session 测试。请描述你希望它做什么，以及由人、事件还是计划触发。

等用户完整回答再配置。

<a id="2-configure-the-agent---propose-dont-interrogate"></a>
## 2. 根据描述提议配置

把描述转为具体配置，**建议直接写在方案中**，让用户回应可审阅结果；真正缺口最多一次集中追问。

- **工具**：启用 `agent_toolset_20260401`，包含 bash/read/write/edit/glob/grep/web_fetch/web_search，但**显式关闭两个 web 工具**：`configs: [{name: web_fetch, enabled: false}, {name: web_search, enabled: false}]`。裸工具集开启全部八种；环境只有 limited 才按 allowed_hosts 限制 web。任务明确需要找网页才开 search，明确需要读 URL 才开 fetch；开放式/通用任务不足以自动开启，应说明后续开关方式。开启时在方案说明，站点已知则加工具 allowed_domains，limited 环境还要加 allowed_hosts（同时向沙箱开放）。工具集 default_config 用 `permission_policy: {type: auto}`：安全调用运行、高风险拒绝、不能判断则等待。必须人工审阅的工具设 always_ask，mcp_toolset 保持默认 always_ask。任务提到 GitHub/Linear/Slack 等服务时推荐 MCP，并当时提示所需凭证（例如 Linear token），§4 才收集。仅用户应用必须处理调用时用自定义工具，描述 name/description/input_schema；不替用户生成其 handler。
- **Skills**：产出相应文档时推荐 xlsx/docx/pptx/pdf；自定义按 skill_id，总计每 session 最多 500。
- **Outcome**：单个可检查交付物（文件、报告、PR、数据集）默认起草 rubric 并与配置一起提议。写独立可评分标准，如“每 SKU 的 CSV 有数值 price 列”，标为待调整起点；用户没提供不等于省略。聊天、人机交互或连续问答用普通 message，不为每答配 outcome。
- **现有资源**：需要时提出仓库 github_repository（URL、可选 mount_path/checkout，token §4 提供）和文件上传后 `{type: "file", file_id, mount_path}`（只读）。
- **模型**：默认 `claude-opus-5-5`；最困难长任务 `claude-fable-5-2`，见 `shared/model-migration.md` 的 Fable 5.2 部分。
- **动态 workflows**：任务需多 agent，或大量文档/来源/重复项目时，方案加 `multiagent: {type: "multiagent_20261001", workflows: {type: "enabled"}}`，并在 system prompt 说明哪些任务启动 run（multiagent 文档）。说明开启、具体用途、每个 agent 都耗 token，因此 session 要设预算。简单任务、用户禁止或明确降成本时关闭。

> **创建 PR 还需要 GitHub MCP**。仓库挂载只提供文件与 git：编辑 → bash 推分支 → MCP `create_pull_request`。

详见 tools 文档的工具/MCP/skills，以及 environments 文档的仓库/文件。

<a id="3-environment"></a>
## 3. 环境

通常无需提问，或只问一次：

- **复用还是新建**：环境跨 agent 共享，先查现有。
- **网络显式配置**，不依赖 API 默认。优先 limited，仅放行所需：装包才 allow_package_managers；MCP 则 allow_mcp_servers 或逐域列入 allowed_hosts，否则创建 session 会 400 并列阻断主机。启用 web 工具时也要列其站点；空 allowed_hosts 使它们无结果。必须访问无法预列的主机才用 unrestricted。
- **有理由才建议 self_hosted**：必须在自己的基础设施执行、secret 不外流、需要 cloud 没有的程序/数据。AWS 平台 worker 用 IAM，不能附 memory store。其他默认 cloud，简单任务不主动展开自托管。

<a id="4-session---auth-then-test-run"></a>
## 4. Session：鉴权后测试

**配置确定后一次处理 §2 提示的凭证**：已有或新建 vault，每个 MCP 添加 credential，API key 用 environment_variable（沙箱只见占位符，出站替换），每个仓库提供 authorization_token。secret 只写不读，MCP 按 URL 匹配、自动刷新，见 tools 的 Vaults。

**输出前静默检查可行性，只提出缺口**：每个动作有已启用工具（PR 要 MCP；在线查找要显式启用 web），每个 MCP/仓库有凭证，每个主机可达，每份文件/仓库/数据已挂载，完成标准可检查。已知缺口先解决。

**启动方式三选一，默认 outcome：**

- 单交付物 `user.define_outcome` + §2 rubric，harness 迭代评分。
- 对话、连续问答、修改外部工单记录等 `user.message`。
- 计划任务直接创建 deployment，schedule + initial_events，每次自主创建 session，见 scheduled 文档。

运行代码必须包含：创建 session 时解析资源（错误挂载在消费 token 前暴露），但此时尚未必配置沙箱；**先开事件流再启动**；terminated 或 idle 且 stop_reason 非 requires_action 时退出（budget_reached 不是终态，仅改/移除预算可恢复）；每个 evaluated_permission=ask 的 agent.tool_use / agent.mcp_tool_use 都回 user.tool_confirmation，否则无限等并阻塞新消息。用量看 span.model_request_end，文件写 `/mnt/session/outputs/`，用 files.list({scope_id: session.id, ...}) 获取。见 client-patterns 模式 4、5。

<a id="5-integrate---emit-the-code"></a>
## 5. 输出集成代码

收到最后回答后直接给代码，不再讲初始化与运行的抽象区别，用**两个清晰分块**体现。

**第 1 块：初始化文件和 ant apply，ID 保存在 claude-lock.json。**

1. 写 `agents/<name>.md`：YAML frontmatter 为 name/model/tools/mcp_servers/skills，Markdown 正文为 system prompt；环境写 `environments/<name>.yaml`。复用环境则不写新文件、不加入命令，所有引用用现有 env_... ID。
2. 点名文件应用：

   ```sh
   ant apply --dry-run -v agents/<name>.md environments/<name>.yaml   # prints the full plan, every field; changes nothing
   ant apply agents/<name>.md environments/<name>.yaml                # asks, then creates; run it again after any edit to update
   ```

   不用 `.` 或目录遍历，否则可能把仓库其他看似资源的插件 agents/*.md、skills/*/SKILL.md 一并创建。非终端中第二条只打印退出，只有 --yes 才应用；**yes 必须来自用户**，展示计划后同意才加。计划涉及未写文件，或所需路径已有别人的文件，暂停询问；不自行加 --force/--prune。
3. lockfile 与定义一起保存/提交，缺它会重复创建。一次把第 2 块需要的 agent/environment/deployment ID 从 `resources["./agents/<name>.md"].id` 等（键按计划路径）复制到应用配置/环境，使运行不依赖 lockfile。

ant 未装或低于 1.30.0 时说明并提出安装/升级（anthropic-cli 文档）；AWS 至少 1.42.0，设置 AWS_REGION、ANTHROPIC_AWS_WORKSPACE_ID 代替 ant auth login；Anthropic managed Google Cloud 用最新 ant，按 `shared/google-cloud-anthropic-managed.md` 的 CLI 说明鉴权。安装前询问，不静默切换 SDK；仅用户拒绝或无法安装才用后备。

用户要求 SDK 时，一次性初始化标 `# ONE-TIME SETUP - run once, save the IDs`，`environments.create()` 再 `agents.create()`；上述平台用各自 platform client。

> deployment 较新，生成 CLI/SDK 调用前先确认安装版本暴露资源（`ant beta:deployments --help`、`hasattr(client.beta, "deployments")`）。没有则提供带 Managed Agents beta 头的 POST /v1/deployments 原始 HTTP，并注明升级后可简化的调用。

**计划任务的 deployment 属于第 1 块**。ant apply 写 `deployments/<name>.md` 加入同一命令；按路径引用 agent/environment（复用环境用 ID），frontmatter 为 schedule 和其余创建字段，正文变 user.message；Outcome 要在 frontmatter 写 initial_events，正文留空，不两处重复。SDK 则 ID 已有后 create deployment。**第 2 块此时不写 session loop**，改给手动 run（兼作 smoke test）、取最新 deployment_runs → session_id → Console URL/产物的 helper。无人读取计划 session 流时 ask 会无限等，因此同时给 session.status_idled webhook handler（用户在 Console 注册 URL）：列事件逐个回确认，**没有用户规则就拒绝**。

**第 2 块：每次运行的 SDK 代码，对话或 outcome。** 按检测语言（Python/TS/cURL，见入口语言检测），此处不写 shell 循环：

1. 从配置/环境加载 agent_id、env_id。
2. `sessions.create(agent=AGENT_ID, environment_id=ENV_ID, resources=[...], vault_ids=[...])`，立即输出 `https://platform.claude.com/workspaces/default/sessions/{session.id}`，按真实 workspace 替换 default。
3. **依赖 MCP/凭证/受限主机时先 smoke test**：blocked MCP host 会在 create 400，但错误凭证、沙箱运行才访问的阻断主机首次使用才暴露。先廉价探测“确认能访问服务并列 1–2 项，不开始任务”，通过再启动；没有外部依赖则跳过。
4. 先开流 → 发送 §4 启动事件 → 按 §4 退出条件处理。

> **不把 agents.create 和 sessions.create 放进同一个无保护运行块**。单文件需求至少用 `if not os.getenv("AGENT_ID"):` 保护创建，避免每次新建。

精确绑定查 `{lang}/managed-agents/README.md`，cURL/C# 以 `curl/managed-agents.md` 为协议参考，不编造字段。
