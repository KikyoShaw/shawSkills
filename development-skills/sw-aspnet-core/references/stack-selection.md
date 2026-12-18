# ASP.NET Core 技术栈与应用模型选择

<!-- 维护说明：补充了既有工程优先、应用模型取舍与依赖目标版本的选型边界。 -->

本专题说明模型选择；公共执行、输入与证据规则见 [技能入口](../SKILL.md)。

## 先看已有约束，再决定模型

对既有工程，先依据项目文件中的目标框架（TFM）、`global.json` 的 SDK 选择及滚动策略、包版本、入口和部署方式理解现状。SDK、运行时、TFM 和包版本是相关但不同的约束：安装较新的 SDK，不表示应用已经可以使用较新的 ASP.NET Core API。

- 沿用现有 `Startup` 或 `WebApplication` 托管方式、数据访问层、认证机制和应用模型，除非任务本身包含迁移，或已有证据表明模型不匹配造成了实际复杂度。
- 局部新增接口不要求迁移整个 UI 或 API 模型。新增功能优先复用当前项目的端点组织、依赖注入和错误契约。
- 新工程依据部署环境支持、维护期限、依赖兼容性和团队约束选择稳定受支持的版本。没有足够的版本资料时明确待确认项，不指定固定的“当前最新版”，也不默认采用预览 API。
- 升级 SDK、TFM、运行时和主要依赖属于独立决策；不能把模板或本专题中的较新 API 当成升级理由。

## 应用模型对照

| 模型 | 适合的需求 | 关键约束与取舍 | 常见模板或接入方式 |
| --- | --- | --- | --- |
| Blazor Web App | 希望用 .NET 组件构建 UI，并组合静态服务器渲染与交互 | .NET 8 起提供此模型；交互式服务器依赖连接与服务器电路，WebAssembly 增加浏览器下载和启动成本 | `blazor`，核对目标 SDK 的模板 |
| Razor Pages | 以页面、表单、CRUD、管理界面为中心 | 页面模型直接组织页面流程；不能通过授权特性给单个页面处理方法分别配置策略，需要此粒度时可拆页、使用专用端点或选择 MVC | `webapp` |
| MVC | 以控制器、动作、视图、过滤器及现有 MVC 约定组织服务器渲染应用 | 分离结构适合复杂动作流程；简单页面可能增加样板代码 | `mvc` |
| Minimal APIs | HTTP API、内部服务、轻量后端，尤其是希望简洁声明端点的功能 | 规模并非硬限制；端点增多后应有模块、路由组和业务服务边界，避免把所有逻辑堆入 `Program.cs` | `webapi` 或 `web`，具体产物依 SDK 与选项而定 |
| 基于控制器的 Web API | 依赖 `[ApiController]`、MVC 过滤器、格式化器、内容协商和控制器约定的 API | 需要 MVC 服务及控制器发现；对少量简单端点可能增加样板代码 | `webapi` 的控制器选项，核对 SDK 支持 |
| SignalR | 推送、通知、聊天、协作和实时状态更新 | 需要连接生命周期、重连、授权和多实例扩展设计；通常与原应用模型组合 | 在现有 ASP.NET Core 主机中添加服务并映射 Hub |
| gRPC | 服务间强类型 RPC 或流式通信 | 原生 gRPC 通常要求 HTTP/2 及代理链支持；浏览器能力不同，按客户端需求考虑 gRPC-Web 及其流式限制 | `grpc` |

Razor Pages、MVC 和 Blazor 的选型取决于页面组织与交互模式；Minimal APIs 和控制器的取舍取决于端点机制与既有约定。模型名称本身不能替代维护成本、交付能力和协议需求的比较。

## Blazor 先确定渲染和交互边界

在 .NET 8 及以后版本的 Blazor Web App 中，静态服务器渲染、Interactive Server、Interactive WebAssembly、Interactive Auto 是不同的执行边界。所用版本、服务注册、端点配置和组件的渲染模式必须相互匹配。

- 静态服务器渲染通过 HTTP 生成页面；不会仅因写了组件事件处理器就获得持续交互。
- Interactive Server 在服务器执行组件交互，并通过连接维护电路。其依赖注入作用域通常与电路相关，不能等同于单次 HTTP 请求。
- Interactive WebAssembly 在浏览器执行交互；相关客户端代码和资产会发送给浏览器，服务器秘密与特权数据访问必须留在服务器。
- Interactive Auto 初次可使用服务器交互，在客户端资源就绪后的后续访问中使用 WebAssembly；不要假设现有组件实例会在会话中直接搬到另一个执行环境。
- 混合渲染需要考虑可序列化参数、认证状态和预渲染期间的数据加载；预渲染与交互初始化可能各执行一次，外部副作用应有明确的防重复设计。

既有 Blazor Server 或独立 Blazor WebAssembly 工程应按其实际模型处理，不能直接套用 Blazor Web App 的注册和渲染模式。组件端的数据访问与状态生命周期另见 [数据、状态与服务](data-state-and-services.md)。

## 快速决策

- 页面与表单流程为主，优先评估 Razor Pages；需要动作级组织、过滤器或既有 MVC 约定时评估 MVC。
- UI 本身需要 .NET 组件模型时评估 Blazor，并先说明服务器、浏览器和预渲染分别承担什么工作。
- 新增简洁 HTTP 端点时评估 Minimal APIs；已有控制器约定或依赖 MVC 专有能力时继续采用控制器。
- 需要服务器向客户端推送时增加 SignalR；需要 RPC 契约或流式服务间调用时评估 gRPC，不仅根据端点数量选择。
- 仅在模型确实形成维护障碍时讨论迁移，并比较渐进接入与整体迁移的成本。

API 机制细节见 [Minimal APIs 与控制器](apis-minimal-and-controllers.md)。

## 模板名称与版本条件

常见模板短名称包括 `blazor`、`webapp`、`mvc`、`webapi`、`webapiaot`、`grpc`、`web` 和 `razorclasslib`。模板是否存在、默认生成 Minimal APIs 还是控制器、是否包含 OpenAPI，以及可用参数，取决于所选 SDK 和已安装模板。

例如 `dotnet new webapi`、`dotnet new mvc`、`dotnet new razorclasslib` 是创建工程的教学命令；`dotnet new list` 是查看模板的教学命令。这些名称不保证在所有 SDK 上具有相同产物，也不要求既有工程重新生成模板。

`webapiaot` 只在明确要求 Native AOT 且目标 SDK 提供模板时作为候选。该要求会影响库兼容性、反射和 JSON 序列化；没有此部署要求时，不据此改变现有应用模型。本专题不展开 Native AOT 专项。

`razorclasslib` 适合跨应用复用 Razor UI 与静态资产；它是库的组织方式，不是独立运行的服务器应用模型。

## 一个主机中的多模型组合

ASP.NET Core 支持在一个主机中组合模型，常见情况包括：

- Razor Pages 或 MVC 提供页面，Minimal APIs 提供 AJAX、移动端或集成接口。
- Blazor Web App 提供组件 UI，Minimal APIs 提供外部集成接口。
- MVC 或 Razor Pages 配合 SignalR 提供实时更新。
- Web API 与 gRPC 分别服务不同客户端和协议需求。

只有当组合减少对外契约和实现复杂度时再增加模型。明确各自路由、服务注册、认证授权及错误处理边界，避免同一功能并存两套等价入口。托管与管道配置见 [Program 与请求管道](program-and-pipeline.md)。

## 官方资料

以下为框架资料入口；版本化页面应与目标 TFM 及包版本对应。

- [ASP.NET Core 文档](https://learn.microsoft.com/aspnet/core/)
- [Blazor](https://learn.microsoft.com/aspnet/core/blazor/)
- [Razor Pages](https://learn.microsoft.com/aspnet/core/razor-pages/)
- [MVC 概述](https://learn.microsoft.com/aspnet/core/mvc/overview)
- [Web API](https://learn.microsoft.com/aspnet/core/web-api/)
- [Minimal APIs](https://learn.microsoft.com/aspnet/core/fundamentals/minimal-apis)
