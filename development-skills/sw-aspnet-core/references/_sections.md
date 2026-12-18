# 阅读索引

<!-- 维护说明：已统一任务分流、版本条件与按需阅读路径。 -->

[技能入口](../SKILL.md)维护输入、版本和执行边界；本页用于跨专题选择。不要因为文件列在路线中，就推断需要执行其中全部步骤。

## 按任务进入

| 当前任务 | 最小阅读路线 |
|---|---|
| 新应用或主要架构重构 | [模型选择](stack-selection.md) → [宿主与管道](program-and-pipeline.md) → 主要应用模型；涉及身份、数据或部署再加相应专题 |
| 既有工程增加或修改功能 | 当前应用模型 → 涉及的管道、服务和横切专题；不为局部任务重新选技术栈 |
| API 设计或响应问题 | [Minimal APIs 与 Controllers](apis-minimal-and-controllers.md)；涉及权限读[安全](security-and-identity.md)，涉及查询读[数据](data-state-and-services.md) |
| 认证、授权、防伪或机密 | [安全与 Identity](security-and-identity.md) → 当前端点/页面模型的具体约束 |
| 实时通信、流或后台任务 | [SignalR、gRPC 与后台](realtime-grpc-and-background-work.md)；按服务生命周期补[数据与服务](data-state-and-services.md) |
| 升级、迁移或给旧工程引入新 API | [版本与升级](versioning-and-upgrades.md) → 受影响专题及对应版本的官方文档 |
| 测试、性能、缓存或部署 | [测试、性能与运维](testing-performance-and-operations.md)；按现有执行授权选择验证范围 |
| 当前摘要未覆盖的窄问题 | [官方资料导航](source-map.md)，按真实目标版本查对应领域 |

## 主要应用模型

- [Blazor](ui-blazor.md)：组件、SSR 与交互模式、表单、JS interop 和相应状态范围。
- [Razor Pages](ui-razor-pages.md)：页面处理器、绑定、验证、重定向与页面级约定。
- [MVC](ui-mvc.md)：控制器、视图、ViewModel、路由与分层。
- [HTTP API](apis-minimal-and-controllers.md)：Minimal 与控制器的选择、绑定/验证及响应。

通常先选当前任务的一个模型。工程确实混合模型时，再读取相互作用的分支；不把“先读一个”当作禁止混合应用的架构要求。

## 横切机制

[宿主与管道](program-and-pipeline.md)回答服务注册、配置与请求顺序；[数据与服务](data-state-and-services.md)回答 DbContext、Options、HTTP 客户端和状态生命周期；[安全](security-and-identity.md)处理信任与权限；[实时与后台](realtime-grpc-and-background-work.md)处理连接、流及宿主任务；[测试运维](testing-performance-and-operations.md)处理实际观察与部署环境。

先使用工程已有、目标版本支持的框架能力，不能只因专题提到某项中间件就添加它。版本敏感行为按[升级资料](versioning-and-upgrades.md)确认；缺少外部文档访问条件时标明未知，继续源码能支持的部分。
