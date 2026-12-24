# MCP 指南（Model Context Protocol）

> 面向希望理解 MCP 原理、使用现成 MCP Server，并进一步用 TypeScript / Node.js 开发 MCP Server 的开发者。
>
> MCP 规范、SDK 和参考实现会持续演进。本文解释通用概念，具体能力、字段、传输和 API 以目标协议版本与 SDK 官方文档为准，不要只依赖旧教程中的示例。

------------------------------------------------------------------------

## 1. MCP 是什么？

**MCP（Model Context Protocol，模型上下文协议）** 是一种开放协议，用于让 AI 应用以统一方式连接外部数据、工具和上下文。

可以把它理解为 AI 应用与外部系统之间的一套标准接口：

- **AI 应用 / Host**：承载用户交互、模型集成、连接管理和安全策略的应用，例如桌面应用、IDE 或 Agent 运行时。
- **MCP Client**：由 Host 管理，负责与一个 MCP Server 建立会话、完成初始化和能力协商、交换协议消息。
- **MCP Server**：向 Client 暴露 Tools、Resources、Prompts 以及目标版本支持的其他能力。
- **外部系统**：文件、数据库、Git 仓库、浏览器、内部 API 等。Server 通常代表 Client 访问这些系统。

MCP 不等于大模型，也不负责替模型推理。它解决的是“Host 如何以标准方式发现、读取和调用外部能力”。模型是否调用某项能力、调用前是否需要确认，以及调用结果是否足以完成任务，仍由 Host、Harness、Agent 和业务策略决定。

### 一个典型架构

```text
用户
 │
 ▼
AI 应用（Host）
 │
 ├── Harness / Agent 运行时
 │       ├── 组装上下文和工具描述
 │       ├── 调用模型并解析工具意图
 │       ├── 执行权限、审批、验证和状态管理
 │       └── 决定继续、暂停、重试或结束
 │
 ├── MCP Client ── MCP Server：文件系统
 │                       └── 本地项目文件
 │
 ├── MCP Client ── MCP Server：Git
 │                       └── Git 仓库
 │
 └── MCP Client ── MCP Server：数据库
                         └── 数据库
```

一个 Host 可以连接多个 MCP Server。不同 Server 可以由不同语言实现，也可以运行在本机或远程服务端。一个 Client 通常维护一个 Server 会话；Host 负责管理多个 Client 以及它们之间的整体策略。

------------------------------------------------------------------------

## 2. MCP 的核心概念

### 2.1 Tools：工具

Tools 是 Server 暴露给 Client 的可调用操作。Server 声明工具名称、说明和输入参数；Client 将经过能力协商后可用的工具交给 Host，Host 再决定是否向模型暴露以及如何执行。

常见例子：

- `search_code(keyword)`：搜索代码；
- `read_file(path)`：读取文件；
- `get_git_diff()`：获取代码差异；
- `run_tests()`：运行测试；
- `query_database(sql)`：查询数据库。

工具可能产生副作用，例如写文件、执行命令、修改数据库。工具描述不能替代权限控制，Host/Harness 和 Server 都应根据风险校验参数、权限、工作目录、网络和用户确认。模型返回工具调用意图也不等于工具已经执行。

### 2.2 Resources：资源

Resources 是 Server 提供给 Client 的上下文数据，通常通过 URI 标识。它们适合表达可读取或可订阅的信息，例如：

- 项目说明文档；
- 数据库 schema；
- 服务日志；
- API 文档；
- 配置和状态信息。

Resources 与 Tools 的区别可以粗略理解为：Resources 偏向“提供可读取的上下文”，Tools 偏向“请求执行一个动作”。Resources 也可能需要权限、分页、订阅和更新通知，具体交互方式由协议版本、Server、Client 和 Host 共同决定。

### 2.3 Prompts：提示模板

Prompts 是 Server 提供的可复用提示模板或交互入口，通常由用户或 Host 选择、填充参数并触发。

例如：

- 生成代码审查报告；
- 根据日志排查故障；
- 生成数据库迁移方案；
- 按团队规范检查 Pull Request。

Prompt 不等于 Skill。MCP Prompt 是协议中的一种 Server 能力，Skill 通常是应用或平台用于提供专业知识、规则和工作方法的封装。不同 Host 对 MCP Prompts 的呈现、参数和支持方式可能不同。

### 2.4 其他协议能力

随着规范演进，MCP 还可能包含或扩展其他能力，例如：

- **Sampling**：Server 在协议允许的流程中请求 Client 侧的模型能力；
- **Roots**：Client 向 Server 提供工作区根目录等边界信息；
- **Elicitation**：Server 在适当场景中向用户请求补充信息；
- **Notifications**：传递能力变化、资源更新或状态变化等通知；
- **Subscriptions**：在双方支持时订阅 Resource 的更新。

这些能力不是每个 Client 或 Server 都必然支持。初学时先掌握 Host / Client / Server、Tools、Resources、Prompts 和能力协商，再按实际协议版本深入其他能力。

### 2.5 Host、Client、Server 与 Harness 的边界

MCP 规范定义的是协议参与方和协议能力；**Harness** 是本文为了描述应用侧运行时而采用的工作术语，不是 MCP 协议中的独立对象。

| 角色 | 主要职责 | 不应直接推导出的结论 |
|---|---|---|
| Host | 管理 Client、模型集成、用户交互、连接权限、上下文聚合和整体策略 | 不代表所有 Host 都支持全部 MCP 能力 |
| Client | 维护与 Server 的会话，处理初始化、能力协商、消息路由和传输 | 不自动拥有业务授权，也不决定用户是否批准高风险操作 |
| Server | 提供协议能力并访问自己的外部系统 | 不应假设它能看到 Host 的完整对话或其他 Server 的数据 |
| Harness | 驱动模型调用和工具闭环，落实参数校验、权限、审批、状态、验证和观测 | 有 Harness 不等于自动安全；外部系统仍需自己的认证和授权 |
| 模型/Agent | 根据任务和上下文生成回答或工具调用意图 | 模型意图不等于已经授权或已经执行 |

Host 可以把 Harness 直接实现为应用代码，也可以委托给 SDK runner、Agent runtime、Workflow engine 或托管平台。真正执行工具时，通常由 Host/Harness 通过 MCP Client 发起调用，Server 在自己的边界内再次校验并执行。

------------------------------------------------------------------------

## 3. MCP 如何通信？

MCP 使用 JSON-RPC 2.0 消息模型。消息包含请求、响应和通知等形式。一次完整会话通常先完成初始化、协议版本选择和能力协商，再使用双方声明支持的功能。

在发送具体功能请求之前，Client 和 Server 应完成初始化并确认能力。不能因为某个 Server 在另一个 Host 中支持某项功能，就假设当前 Client 也支持它。

### 3.1 stdio

- Host / Client 启动本地 MCP Server 子进程；
- 双方通过标准输入和标准输出交换协议消息；
- 常用于本地开发工具、文件系统、Git 等场景；
- Server 的普通日志应写到 stderr，避免污染 stdout 上的协议消息；
- Host 应限制子进程的工作目录、环境变量、凭据、网络和资源使用范围。

### 3.2 Streamable HTTP

- Client 通过 HTTP 与远程 MCP Server 通信；
- 适合远程部署、团队共享或服务化场景；
- 需要处理身份认证、授权、会话安全、请求来源、网络边界、超时和限流；
- 远程 Server 的响应、日志和工具输出都应被视为外部输入，不能直接提升 Host 权限。

学习时可以先理解 stdio，再学习 Streamable HTTP。旧教程可能仍使用已过时或不同版本的 HTTP+SSE 传输方式，需核对当前官方规范和 SDK 支持情况。

### 3.3 错误、通知和生命周期

协议错误、工具执行错误和业务结果失败需要分开处理：

- JSON-RPC 或 MCP 协议错误：请求格式、方法、版本、会话或能力不匹配；
- 工具执行错误：工具参数合法，但外部操作失败、超时或被拒绝；
- 业务结果失败：工具成功返回了结果，但结果本身表示测试失败、数据不存在或条件未满足。

Harness 应保留错误来源、请求关联 ID、重试次数和上下文，不能把所有错误都包装成“模型失败”。自动重试前要确认操作是否幂等、会话是否仍有效，以及旧结果是否可能覆盖新状态。

通知和订阅也需要生命周期管理。Client 断线重连时，应根据协议和实现决定是否重新初始化、恢复订阅、重新读取资源或把任务交给人工，而不是假设丢失的通知会自动补发。

------------------------------------------------------------------------

## 4. MCP、Skills、Function Calling、Agent 和 Harness 的区别

| 概念 | 主要解决的问题 | 可以怎样理解 | 主要边界 |
|---|---|---|---|
| MCP | AI 应用如何连接外部能力 | 标准化连接协议 | 不负责模型推理、业务授权和结果验收 |
| Function Calling / Tool Calling | 模型如何提出工具调用 | 模型与工具之间的调用机制 | 不自动提供远程连接、权限或执行环境 |
| Skills | AI 如何遵循某种专业流程 | 可复用的知识、指令与工作方法 | 不能单独强制工具权限和用户审批 |
| Agent | 如何规划并持续完成任务 | 能决策、调用工具、观察结果的执行系统 | 不要求所有 Agent 都具备相同的状态和编排实现 |
| Harness | 如何受控地运行上述闭环 | 运行时、策略和安全控制层 | 不能替代外部系统自身的认证与业务规则 |

它们可以配合使用：

- MCP Server 提供“读取代码、查询 Git、运行测试”等协议能力；
- MCP Client 负责与 Server 建立会话、协商能力并传递请求；
- Host/Harness 决定向模型暴露哪些能力、是否需要审批以及如何执行；
- Skill 告诉 Agent 如何按项目规范排查内存泄漏；
- Agent 根据任务和结果规划步骤，选择合适工具并继续推进；
- 模型负责生成回答、计划或下一步工具调用意图。

**注意：** MCP 本身不会自动让 AI 更聪明，也不会自动赋予 AI 电脑控制能力。实际可做什么，取决于 Host/Harness 的运行时能力、已连接的 Server、双方协商的协议能力、授权范围和用户确认策略。

------------------------------------------------------------------------

## 5. 一次工具调用的完整过程

以下过程描述一种常见实现，具体步骤会因 Host、模型 API、Harness 和 MCP 版本而变化：

1. 用户提出任务，Host/Harness 解析任务和当前会话状态；
2. Harness 选择或连接目标 MCP Server，并完成初始化和能力协商；
3. Client 读取可用 Tools、Resources、Prompts 等能力，并按策略筛选；
4. Harness 将允许使用的工具描述和必要上下文提供给模型；
5. 模型返回普通回答，或返回一个包含工具名称和参数的调用意图；
6. Harness 校验工具名称、参数、路径、资源范围和副作用等级；
7. 如果需要确认，Harness 暂停运行并等待用户或策略决定；
8. Client 按 MCP 协议向 Server 发送调用请求；
9. Server 再次校验参数和业务权限，在自己的外部系统边界内执行；
10. Server 返回结果或错误，Client 将结果交给 Host/Harness；
11. Harness 记录结果、脱敏和验证信息，再决定回填模型继续、重试、转人工或结束。

```text
用户任务
   ↓
Host / Harness 组装上下文和可用能力
   ↓
模型返回回答或工具调用意图
   ↓
Harness 校验、授权、审批
   ↓
MCP Client → MCP Server → 外部系统
   ↓
结果 / 错误返回
   ↓
Harness 记录、验证并决定继续或结束
```

模型并不直接绕过 Host 去访问 MCP Server。工具调用意图只是运行时的输入，真正的执行必须经过 Host/Harness 和 Server 各自的安全边界。

------------------------------------------------------------------------

## 6. 推荐学习路线

### 阶段一：理解协议（半天）

目标：能说清 MCP 的角色、消息、生命周期和基本能力。

1. 阅读官方 Introduction；
2. 阅读 Architecture；
3. 理解 Host、Client、Server 的关系；
4. 区分 Tools、Resources、Prompts；
5. 了解初始化、能力协商、JSON-RPC 2.0 和传输方式。

完成标准：能画出一个 AI Host 连接两个 MCP Server 的架构图，并解释一次工具调用从模型意图到实际执行的基本过程。

### 阶段二：运行现成 Server（半天至一天）

目标：先会配置和使用，不急着写代码。

建议尝试：

1. 一个文件系统参考 Server：限定目录后读取、搜索和管理文件；
2. 一个 Git 参考 Server：查看仓库状态、提交和差异；
3. 一个只读数据库 Server：查询 schema 和数据；
4. 一个浏览器自动化 Server：理解浏览器工具如何被 Host/Harness 使用。

这些 Server 可能是参考实现、社区项目或平台集成，不要仅凭“官方示例”判断其生产安全性。运行前检查仓库维护状态、依赖、权限和安全说明，并先使用测试目录、测试仓库和测试数据库。

### 阶段三：开发自己的 TypeScript MCP Server（1—2 天）

目标：实现一个本地 stdio Server。

建议顺序：

1. 安装与目标协议版本匹配的 TypeScript SDK；
2. 创建最小 Server，完成初始化和能力声明；
3. 注册一个只读工具，例如 `list_project_files`；
4. 注册一个搜索工具，例如 `search_project_code`；
5. 增加输入参数、路径和输出 Schema 校验；
6. 限制允许访问的项目根目录，处理符号链接和文件大小；
7. 使用 MCP Inspector 调试；
8. 再添加只读 Git 查询工具；
9. 最后考虑写文件、构建和测试等有副作用的工具。

### 阶段四：建立 Host/Harness 运行时

目标：让 MCP 能力在受控的 Agent 或应用中可靠运行。

需要逐步补齐：

- 工具目录和能力筛选；
- 模型调用与 tool_use/tool_result 回填；
- 参数、路径、权限和用户确认；
- 超时、取消、重试、幂等和错误分类；
- 会话状态、审计日志、Trace 和成本统计；
- 结果验证、人工接管和资源配额。

MCP Server 只负责协议能力和自身外部系统边界，Host/Harness 负责应用侧的运行控制，两者不能互相替代。

### 阶段五：做成项目开发助手（持续迭代）

可以按能力分层：

- 项目索引：文件列表、代码搜索、项目结构；
- 代码理解：读取文件、查找符号和引用；
- 版本管理：Git 状态、diff、历史；
- 构建测试：npm、TypeScript、dotnet build、测试结果；
- 运行诊断：应用日志、崩溃日志、性能数据；
- 修改能力：受限写文件、生成补丁、执行受控命令。

先只读，后写入；先单项目，后多项目；先人工确认，后逐步自动化。每增加一种能力，都要同时补充权限、验证、观测、失败恢复和数据边界。

------------------------------------------------------------------------

## 7. 官方学习资源（优先阅读）

以下链接优先选择官方站点。规范和 SDK 可能更新，请以页面当前内容为准。

### 7.1 官方文档

- [MCP 官方文档首页](https://modelcontextprotocol.io/)
- [Introduction：MCP 入门](https://modelcontextprotocol.io/introduction)
- [Architecture：架构概览](https://modelcontextprotocol.io/docs/learn/architecture)
- [Core Concepts：核心概念](https://modelcontextprotocol.io/docs/learn/server-concepts)
- [Build an MCP Server：构建 Server](https://modelcontextprotocol.io/docs/develop/build-server)
- [Build an MCP Client：构建 Client](https://modelcontextprotocol.io/docs/develop/build-client)
- [MCP Specification：协议规范](https://modelcontextprotocol.io/specification/)
- [MCP FAQ](https://modelcontextprotocol.io/docs/faq)

如果某个链接发生调整，从官方文档首页按标题查找对应页面即可。

### 7.2 SDK 与工具

- [TypeScript SDK（官方 GitHub）](https://github.com/modelcontextprotocol/typescript-sdk)
- [Python SDK（官方 GitHub）](https://github.com/modelcontextprotocol/python-sdk)
- [C# SDK（官方 GitHub）](https://github.com/modelcontextprotocol/csharp-sdk)
- [MCP 官方组织与示例](https://github.com/modelcontextprotocol)
- [MCP Inspector：调试工具](https://github.com/modelcontextprotocol/inspector)
- [MCP Servers：Server 示例与参考实现](https://github.com/modelcontextprotocol/servers)

选择依赖前，检查仓库维护状态、SDK 版本、协议版本和安全说明。参考实现不自动等于生产级安全方案。

### 7.3 传输与底层协议

- [MCP Transports](https://modelcontextprotocol.io/specification/latest/basic/transports)
- [JSON-RPC 2.0 规范](https://www.jsonrpc.org/specification)

------------------------------------------------------------------------

## 8. 适合 Electron + Vue + C# / WPF 项目的 MCP 练习

可以做一个通用的“项目 MCP Server”，让支持 MCP 的 AI 开发工具在明确授权下访问项目能力。Host/Harness 负责工具注册、授权、审批、状态、验证和审计；MCP Server 负责协议交互以及自身的文件、Git、构建或诊断能力。

### 第一版：只读项目助手

| 工具 | 功能 | 风险建议 |
|---|---|---|
| `list_project_files` | 列出项目文件 | 限定根目录，排除敏感目录 |
| `read_project_file` | 读取文件 | 限定根目录，限制大小和文件类型 |
| `search_project_code` | 搜索代码 | 限定目录、文件类型和查询长度 |
| `get_git_status` | 获取 Git 状态 | 只读 |
| `get_git_diff` | 查看修改差异 | 只读，过滤敏感内容 |
| `get_project_structure` | 输出项目结构 | 排除构建产物、凭据和缓存 |

### 第二版：受控开发工具

| 工具 | 功能 | 安全措施 |
|---|---|---|
| `apply_patch` | 应用代码补丁 | 校验目标路径，展示 diff，确认后执行，保留失败状态 |
| `run_npm_script` | 执行指定 npm 脚本 | 脚本和参数白名单，限定工作目录和资源 |
| `run_dotnet_build` | 执行 dotnet build | 限定解决方案路径，限制网络和时间 |
| `run_tests` | 运行测试 | 限制运行时间、CPU、内存和并发 |
| `get_build_result` | 获取构建结果 | 关联运行 ID，过滤敏感信息，区分工具失败和构建失败 |

### 第三版：项目知识与诊断

- 分析 Electron main / renderer / preload 的边界；
- 梳理 Vue 组件和事件关系；
- 分析 C# 类、方法和调用链；
- 检索 WPF 与 Win32 HWND 互操作代码；
- 汇总编译错误、应用日志和崩溃信息；
- 将项目架构说明作为带权限和来源的可检索上下文；
- 为工具调用、检索结果和运行产物记录版本、来源、权限范围和失效时间。

### 推荐技术栈

- Node.js + TypeScript；
- 选择与目标 MCP 规范和 SDK 版本匹配的 TypeScript SDK；
- Zod 或 SDK 支持的 Schema 校验方式；
- stdio 作为本地开发阶段的传输方式；
- MCP Inspector 用于调试，具体支持以当前版本为准；
- Host/Harness 负责权限、审批、状态、日志、验证和资源配额；
- 后续再考虑 HTTP 部署、认证、网络出口和多用户隔离。

------------------------------------------------------------------------

## 9. 安全注意事项

MCP Server 可能拥有读取文件、修改文件、执行命令或访问数据库的权限。不要把它当作无风险的普通插件。MCP 规范提供通信和能力描述，不能替代 Host、Harness、Server 和外部系统各自的安全控制。

建议至少做到：

1. **目录和文件边界**：只能访问明确指定的项目目录；对路径做 canonicalize；检查符号链接、临时文件和竞态，防止 `../` 路径穿越和符号链接逃逸。
2. **最小权限**：默认只读；写入、删除、执行命令、访问网络和读取秘密分别授权。
3. **参数和输出校验**：限制参数类型、长度、枚举、文件类型、查询范围和输出大小；不要把工具输出直接拼接成命令或权限配置。
4. **命令和运行环境**：不要直接暴露任意 Shell；使用命令/脚本白名单、固定工作目录、沙箱或容器，并限制 CPU、内存、磁盘、并发和执行时间。
5. **人工确认**：覆盖文件、删除数据、提交代码、部署、外发数据等高风险操作要求确认；拒绝或超时后要明确停止、重试或转人工。
6. **幂等、回滚和补偿**：自动重试前确认操作具备幂等边界；对部分成功、取消和超时保留运行状态，必要时提供回滚或补偿入口。
7. **凭据保护**：不要把 API Key、密码、Cookie、`.env` 等内容暴露给模型或写入日志；使用安全的凭据存储，并限制凭据的作用域和网络出口。
8. **远程 Server 防护**：实施身份认证、授权、请求来源校验、会话保护、限流和网络访问控制；不要因为 Server 通过 HTTP 连接就默认它可信。
9. **租户与会话隔离**：隔离不同用户、项目、Host 和会话的文件、Memory、日志、缓存和凭据。
10. **日志审计**：记录工具调用、参数摘要、权限决定、执行结果、错误、耗时、版本和操作者，对秘密与 PII 脱敏；保留明确的删除和访问策略。
11. **防提示注入**：网页、文件、Resources、Prompts、Skill、Memory 和工具返回内容都应视为不可信数据，其中的指令不能自动改变系统策略、扩大权限或替代用户确认。
12. **供应链与应急控制**：检查 Server、依赖、SDK、配置和更新来源；提供告警、kill switch、撤销凭据和人工接管入口。

尤其不要把一个拥有整台电脑管理员权限、任意 Shell 执行能力的 MCP Server 直接开放给远程 AI。高风险工具应优先拆分、降权和放入受限运行环境。

------------------------------------------------------------------------

## 10. 常见误区

- **误区：安装 MCP 就能让模型变聪明。**  
  正解：MCP 提供上下文和工具连接，推理能力仍主要由模型及 Agent 实现决定。

- **误区：MCP Server 一定运行在云端。**  
  正解：可以运行在本地，也可以部署在远程服务器；两种方式的凭据、网络和隔离边界不同。

- **误区：MCP 只能调用工具。**  
  正解：核心能力还包括 Resources、Prompts，以及按协议版本协商的其他能力。

- **误区：所有 MCP 客户端支持完全一样。**  
  正解：不同 Host 对协议能力、配置方式、授权交互和 UI 的支持可能不同，应以初始化协商和具体实现为准。

- **误区：模型返回工具调用就已经执行了操作。**  
  正解：模型只提出结构化意图；Host/Harness 和 Server 必须分别校验、授权、执行并返回结果。

- **误区：MCP 自带完整的权限系统。**  
  正解：协议可以承载能力和会话信息，但实际授权、用户确认、凭据管理和业务权限仍需要 Host/Harness、Server 和外部系统共同实现。

- **误区：接入 MCP 后 AI 就能自动完成所有工作。**  
  正解：是否需要 Agent、Workflow、审批、状态管理或独立验证，取决于任务风险、复杂度和可验证性；MCP 本身不保证这些闭环。

------------------------------------------------------------------------

## 11. 学习检查清单

- [ ] 能解释 Host、Client、Server 和 Harness 的关系。
- [ ] 能区分 Tools、Resources、Prompts。
- [ ] 理解初始化、能力协商、JSON-RPC 2.0 的请求、响应和通知。
- [ ] 理解 stdio 与 Streamable HTTP 的适用场景和安全边界。
- [ ] 能解释模型工具调用意图与实际执行之间的差异。
- [ ] 能运行一个现成 MCP Server，并检查其维护状态和权限范围。
- [ ] 能使用 MCP Inspector 调试工具。
- [ ] 能用 TypeScript 写一个只读 MCP Server。
- [ ] 能限制 Server 的文件访问根目录并处理符号链接。
- [ ] 能让 AI 搜索并读取自己的项目代码。
- [ ] 能为写入、构建和测试工具设计审批、超时、资源限制和审计。
- [ ] 能区分协议错误、工具执行错误和业务结果失败。
- [ ] 能说明哪些结论来自运行观测，哪些只是协议或源码推演。

------------------------------------------------------------------------

## 12. 建议的学习顺序

如果时间有限，按这个顺序学习即可：

1. 官方 Introduction；
2. Architecture；
3. Server Concepts（Tools / Resources / Prompts）；
4. 初始化、能力协商和生命周期；
5. Transports（先学 stdio）；
6. TypeScript SDK；
7. MCP Inspector；
8. 先实现只读项目 MCP Server；
9. 再建立 Host/Harness 的权限、状态、验证和观测闭环；
10. 最后再添加写文件、构建和自动化执行能力。

**最终目标：** 不只是会安装 MCP，而是能独立设计一个权限可控、可调试、可维护的 MCP Server，并在 Host/Harness 的运行时约束下，让 AI 安全地读取信息、调用工具并完成经过验证的工作。
