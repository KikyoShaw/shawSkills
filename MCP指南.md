# MCP 指南（Model Context Protocol）

> 面向希望理解 MCP 原理、使用现成 MCP Server，并进一步用 TypeScript /
> Node.js 自己开发 MCP Server 的开发者。
>
> 版本说明：MCP 规范和 SDK
> 会持续演进。学习时以官方文档当前版本为准，不要只依赖旧教程中的 API。

------------------------------------------------------------------------

## 1. MCP 是什么？

**MCP（Model Context Protocol，模型上下文协议）** 是一种开放协议，用于让
AI 应用以统一方式连接外部数据源、工具和工作流。

可以把它理解为 AI 应用与外部系统之间的一套标准接口：

-   **AI 应用 / Host**：例如支持 MCP 的桌面应用、IDE 或 Agent。
-   **MCP Client**：由 Host 管理，负责与 MCP Server
    建立连接、交换协议消息。
-   **MCP Server**：向 Client 暴露工具、资源或提示模板。
-   **外部系统**：文件、数据库、Git 仓库、浏览器、内部 API 等。

MCP 不等于大模型，也不负责替模型思考。它解决的是"模型或 AI
应用如何以标准方式获得上下文、发现工具并调用外部能力"。

### 一个典型架构

``` text
用户
 │
 ▼
AI 应用（Host）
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

一个 Host 可以连接多个 MCP Server。不同 Server
可以由不同语言实现，也可以运行在本机或远程服务端。

------------------------------------------------------------------------

## 2. MCP 的核心概念

### 2.1 Tools：工具

Tools 是模型可发现、可调用的操作能力。Server
声明工具名称、说明和输入参数；Client 将可用工具提供给模型或
Agent，由其判断是否调用。

常见例子：

-   `search_code(keyword)`：搜索代码。
-   `read_file(path)`：读取文件。
-   `get_git_diff()`：获取代码差异。
-   `run_tests()`：运行测试。
-   `query_database(sql)`：查询数据库。

工具可能产生副作用，例如写文件、执行命令、修改数据库。应根据风险设置权限和确认机制。

### 2.2 Resources：资源

Resources 是 Server 提供给 Client 的上下文数据，通常通过 URI
标识。它们适合表达可读取的信息，例如：

-   项目说明文档；
-   数据库 schema；
-   服务日志；
-   API 文档；
-   配置和状态信息。

Resources 与 Tools 的区别可以粗略理解为：Resources
偏向"提供可读取的上下文"，Tools 偏向"执行一个动作"。具体交互方式由 Host
/ Client 决定。

### 2.3 Prompts：提示模板

Prompts 是 Server 提供的可复用提示模板，通常由用户在 Host 中选择或触发。

例如：

-   生成代码审查报告；
-   根据日志排查故障；
-   生成数据库迁移方案；
-   按团队规范检查 Pull Request。

Prompt 不等于 Skill。不同 AI 客户端对 MCP Prompts
的呈现和支持方式可能不同。

### 2.4 其他重要协议能力

随着规范演进，MCP 还包含或扩展了其他能力，例如：

-   **Sampling**：Server 在协议允许的流程中请求 Client 侧模型能力。
-   **Roots**：Client 向 Server 提供相关工作区根目录等边界信息。
-   **Elicitation**：Server 在适当场景中向用户请求补充信息。
-   **Notifications**：传递能力变化或资源更新等通知。

初学时先掌握 Host / Client / Server、Tools、Resources、Prompts
即可，再按实际项目深入其他能力。

------------------------------------------------------------------------

## 3. MCP 如何通信？

MCP 使用 JSON-RPC 2.0 消息模型。消息包含请求、响应和通知等形式。

常见传输方式：

### 3.1 stdio

-   Host / Client 启动本地 MCP Server 子进程。
-   双方通过标准输入和标准输出交换协议消息。
-   常用于本地开发工具、文件系统、Git 等场景。
-   Server 的普通日志应写到 stderr，避免污染 stdout 上的协议消息。

### 3.2 Streamable HTTP

-   Client 通过 HTTP 与远程 MCP Server 通信。
-   适合远程部署、团队共享或服务化场景。
-   需要认真处理身份认证、授权、网络边界和会话安全。

学习时优先理解 stdio，再学习 Streamable
HTTP。旧教程可能仍使用已过时或不同版本的 HTTP+SSE
传输方式，需核对当前官方规范。

------------------------------------------------------------------------

## 4. MCP、Skills、Function Calling 和 Agent 的区别

  ---------------------------------------------------------------------------------------
  概念                    主要解决的问题           可以怎样理解
  ----------------------- ------------------------ --------------------------------------
  MCP                     AI 应用如何连接外部能力  标准化连接协议

  Skills                  AI 如何遵循某种专业流程  可复用的操作知识与指令

  Function Calling / Tool 模型如何提出工具调用     模型与工具调用机制
  Calling                                          

  Agent                   如何规划并持续完成任务   能决策、调用工具、观察结果的执行系统
  ---------------------------------------------------------------------------------------

它们可以配合使用：

-   MCP Server 提供"读取代码、查 Git、运行测试"等能力。
-   Skill 告诉 Agent 如何按项目规范排查内存泄漏。
-   Agent 规划步骤，选择合适工具，检查结果并继续推进。
-   模型负责理解、推理和生成下一步行动。

**注意：** MCP 本身不会自动让 AI 更聪明，也不会自动赋予 AI
电脑控制能力。实际可做什么，取决于 Host 提供的功能、已连接的
Server、授权范围和用户确认策略。

------------------------------------------------------------------------

## 5. 推荐学习路线

### 阶段一：理解协议（半天）

目标：能说清 MCP 的角色、消息和基本能力。

1.  阅读官方 Introduction。
2.  阅读 Architecture。
3.  理解 Host、Client、Server 的关系。
4.  区分 Tools、Resources、Prompts。
5.  了解 JSON-RPC 2.0 和传输方式。

完成标准：能画出一个 AI Host 连接两个 MCP Server
的架构图，并解释一次工具调用的基本过程。

### 阶段二：运行现成 Server（半天至一天）

目标：先会配置和使用，不急着写代码。

建议尝试：

1.  官方 Filesystem Server：限定目录后读取、搜索和管理文件。
2.  官方 Git Server：查看仓库状态、提交和差异。
3.  一个只读数据库 Server：查询 schema 和数据。
4.  一个浏览器自动化 Server：理解浏览器工具如何被 Agent 使用。

注意：示例 Server
不等于生产级安全方案。先在测试目录、测试仓库和测试数据库中运行。

### 阶段三：开发自己的 TypeScript MCP Server（1---2 天）

目标：实现一个本地 stdio Server。

建议顺序：

1.  安装当前版本的官方 TypeScript SDK。
2.  创建最小 Server。
3.  注册一个只读工具，例如 `list_project_files`。
4.  注册一个搜索工具，例如 `search_project_code`。
5.  增加输入参数校验。
6.  限制允许访问的项目根目录。
7.  使用 MCP Inspector 调试。
8.  再添加只读 Git 查询工具。
9.  最后考虑写文件、构建和测试等有副作用的工具。

### 阶段四：做成项目开发助手（持续迭代）

可以按能力分层：

-   项目索引：文件列表、代码搜索、项目结构。
-   代码理解：读取文件、查找符号和引用。
-   版本管理：Git 状态、diff、历史。
-   构建测试：npm、TypeScript、dotnet build、测试结果。
-   运行诊断：应用日志、崩溃日志、性能数据。
-   修改能力：受限写文件、生成补丁、执行受控命令。

先只读，后写入；先单项目，后多项目；先人工确认，后逐步自动化。

------------------------------------------------------------------------

## 6. 官方学习资源（优先阅读）

以下链接优先选择官方站点。规范和 SDK 可能更新，请以页面当前内容为准。

### 6.1 官方文档

-   [MCP 官方文档首页](https://modelcontextprotocol.io/)
-   [Introduction：MCP
    入门](https://modelcontextprotocol.io/introduction)
-   [Architecture：架构概览](https://modelcontextprotocol.io/docs/learn/architecture)
-   [Core
    Concepts：核心概念](https://modelcontextprotocol.io/docs/learn/server-concepts)
-   [Build an MCP Server：构建
    Server](https://modelcontextprotocol.io/docs/develop/build-server)
-   [Build an MCP Client：构建
    Client](https://modelcontextprotocol.io/docs/develop/build-client)
-   [MCP
    Specification：协议规范](https://modelcontextprotocol.io/specification/)
-   [MCP FAQ](https://modelcontextprotocol.io/docs/faq)

如果某个链接发生调整，从官方文档首页按标题查找对应页面即可。

### 6.2 SDK 与工具

-   [TypeScript SDK（官方
    GitHub）](https://github.com/modelcontextprotocol/typescript-sdk)
-   [Python SDK（官方
    GitHub）](https://github.com/modelcontextprotocol/python-sdk)
-   [C# SDK（官方
    GitHub）](https://github.com/modelcontextprotocol/csharp-sdk)
-   [MCP 官方示例仓库](https://github.com/modelcontextprotocol)
-   [MCP
    Inspector：调试工具](https://github.com/modelcontextprotocol/inspector)
-   [MCP Servers：Server
    示例与参考实现](https://github.com/modelcontextprotocol/servers)

注意：官方示例仓库中的部分 Server
可能属于参考实现或已归档项目。选择依赖前，检查仓库维护状态、SDK
版本和安全说明。

### 6.3 传输与底层协议

-   [MCP
    Transports](https://modelcontextprotocol.io/specification/latest/basic/transports)
-   [JSON-RPC 2.0 规范](https://www.jsonrpc.org/specification)

------------------------------------------------------------------------

## 7. 适合 Electron + Vue + C# / WPF 项目的 MCP 练习

可以做一个自己的 `App MCP Server`，让支持 MCP 的 AI
开发工具在明确授权下访问项目能力。

### 第一版：只读项目助手

  工具                      功能            风险建议
  ------------------------- --------------- ------------------------
  `list_project_files`      列出项目文件    限定根目录
  `read_project_file`       读取文件        限定根目录、限制大小
  `search_project_code`     搜索代码        限定目录和文件类型
  `get_git_status`          获取 Git 状态   只读
  `get_git_diff`            查看修改差异    只读
  `get_project_structure`   输出项目结构    排除构建产物和敏感目录

### 第二版：受控开发工具

  工具                 功能                安全措施
  -------------------- ------------------- -----------------------
  `apply_patch`        应用代码补丁        展示 diff，确认后执行
  `run_npm_script`     执行指定 npm 脚本   脚本白名单
  `run_dotnet_build`   执行 dotnet build   限定解决方案路径
  `run_tests`          运行测试            限制运行时间和资源
  `get_build_result`   获取构建结果        过滤敏感信息

### 第三版：项目知识与诊断

-   分析 Electron main / renderer / preload 的边界。
-   梳理 Vue 组件和事件关系。
-   分析 C# 类、方法和调用链。
-   检索 WPF 与 Win32 HWND 互操作代码。
-   汇总编译错误、应用日志和崩溃信息。
-   将项目架构说明作为可检索上下文。

### 推荐技术栈

-   Node.js + TypeScript
-   官方 MCP TypeScript SDK
-   Zod 或 SDK 支持的 schema 校验方式
-   stdio 作为本地开发阶段的传输方式
-   MCP Inspector 用于调试
-   后续再考虑 HTTP 部署、认证和多用户隔离

------------------------------------------------------------------------

## 8. 安全注意事项

MCP Server
可能拥有读取文件、修改文件、执行命令或访问数据库的权限。不要把它当作无风险的普通插件。

建议至少做到：

1.  **目录白名单**：只能访问明确指定的项目目录，校验规范化后的真实路径，防止
    `../` 路径穿越和符号链接逃逸。
2.  **最小权限**：默认只读；写入、删除、执行命令分别授权。
3.  **命令白名单**：不要直接暴露任意 Shell 执行工具；参数也要校验。
4.  **人工确认**：覆盖文件、删除数据、提交代码、部署等操作要求确认。
5.  **凭据保护**：不要把 API Key、密码、Cookie、`.env`
    等内容暴露给模型或写入日志。
6.  **网络防护**：远程 Server 做身份认证、授权、来源校验和网络访问控制。
7.  **日志审计**：记录工具调用、参数摘要、执行结果和操作者，避免记录秘密。
8.  **防提示注入**：外部网页、文件和工具返回内容都应视为不可信数据，不能把其中的指令当成系统授权。

尤其不要把一个拥有整台电脑管理员权限、任意 Shell 执行能力的 MCP Server
直接开放给远程 AI。

------------------------------------------------------------------------

## 9. 常见误区

-   **误区：安装 MCP 就能让模型变聪明。**\
    正解：MCP 提供上下文和工具连接，推理能力仍主要由模型及 Agent
    实现决定。

-   **误区：MCP Server 一定运行在云端。**\
    正解：可以运行在本地，也可以部署在远程服务器。

-   **误区：MCP 只能调用工具。**\
    正解：核心能力还包括 Resources、Prompts，以及其他协议能力。

-   **误区：所有 MCP 客户端支持完全一样。**\
    正解：不同 Host 对协议能力、配置方式、授权交互和 UI 的支持可能不同。

-   **误区：接入 MCP 后 AI 就能自动完成所有工作。**\
    正解：还需要合适的 Agent 编排、工具权限、工作流程和验证机制。

------------------------------------------------------------------------

## 10. 学习检查清单

-   [ ] 能解释 Host、Client、Server 的关系。
-   [ ] 能区分 Tools、Resources、Prompts。
-   [ ] 理解 JSON-RPC 2.0 的请求、响应和通知。
-   [ ] 理解 stdio 与 Streamable HTTP 的适用场景。
-   [ ] 能运行一个现成 MCP Server。
-   [ ] 能使用 MCP Inspector 调试工具。
-   [ ] 能用 TypeScript 写一个只读 MCP Server。
-   [ ] 能限制 Server 的文件访问根目录。
-   [ ] 能让 AI 搜索并读取自己的项目代码。
-   [ ] 能安全地增加 Git、构建和测试能力。

------------------------------------------------------------------------

## 11. 建议的学习顺序

如果时间有限，按这个顺序学习即可：

1.  官方 Introduction
2.  Architecture
3.  Server Concepts（Tools / Resources / Prompts）
4.  Transports（先学 stdio）
5.  TypeScript SDK
6.  MCP Inspector
7.  自己实现只读项目 MCP Server
8.  最后再添加写文件、构建和自动化执行能力

**最终目标：** 不只是会安装
MCP，而是能独立设计一个权限可控、可调试、可维护的 MCP Server，让 AI
在你的开发项目中安全地读取信息、调用工具并完成经过验证的工作。
