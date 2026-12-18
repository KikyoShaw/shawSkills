# 实时通信、gRPC 与后台工作

<!-- 维护注：完善了连接身份、契约兼容、依赖作用域与进程内任务可靠性的边界。 -->

官方资料：

- [SignalR 概述](https://learn.microsoft.com/aspnet/core/signalr/introduction)
- [gRPC](https://learn.microsoft.com/aspnet/core/grpc/)
- [托管服务中的后台任务](https://learn.microsoft.com/aspnet/core/fundamentals/host/hosted-services)

## 先选择通信与执行模型

| 需求 | 可选机制 | 主要约束 |
| --- | --- | --- |
| 服务端向在线客户端推送聊天、通知、协作或状态更新 | SignalR | 连接与在线状态不是持久消息；多实例部署需要配套的扩展方案。 |
| 强类型服务间调用、二进制契约和流式传输 | gRPC | 核实 HTTP/2、代理、客户端与契约兼容条件。 |
| 随宿主启动、停止的周期或队列消费任务 | `IHostedService`、`BackgroundService` | 每个进程独立运行；进程终止时未完成工作可能丢失。 |
| 需要跨重启保留、可重试或独立扩缩容的任务 | 持久队列与独立 Worker 等方案 | 明确确认、幂等、重试、失败处置和与业务写入的一致性。 |

沿用应用已有的宿主与通信模型。Blazor 交互式服务端渲染已有实时连接；只有需求确实需要额外消息通道时，才增加另一个实时连接，不将它作为普通组件刷新的一般前提。

## SignalR 的职责与状态

Hub 是通信边界，业务规则放入可复用服务。Hub 实例短暂存在，不应在字段中保存跨调用的会话、业务状态或离线待发消息。连接相关信息可以使用框架提供的连接上下文，但其生命周期也不会超过该连接。

从控制器或后台服务推送消息时，通过 DI 使用 `IHubContext<THub>` 或强类型 Hub 对应的上下文。不要手动创建 Hub，也不要在 Hub 调用结束后保留该 Hub 实例供后台任务使用。发送异步操作应正确等待，避免调用返回后发送仍在进行却失去失败观察。

用户定向和分组需要服务器确定身份与成员资格：

- 用户专属数据要求连接通过认证；按需要在 Hub 或方法上设置授权策略。
- 用户标识应能在实际用户范围内唯一定位。多租户系统要避免不同租户使用相同本地用户 ID 导致交叉推送。
- 分组便于路由消息，不是独立的权限系统；加入组时校验资格，权限撤销后按业务需求移组或断开连接。
- 重连可能建立新连接，连接 ID 和分组成员关系不能当作永久事实；客户端与服务器应恢复必要订阅，并处理断线期间的消息缺口。
- 不把在线推送成功等同于业务通知已经持久送达。需要补发或审计时，另有可靠的数据来源与确认机制。

浏览器的 WebSocket 或 Server-Sent Events 客户端在某些情况下通过查询字符串传递访问令牌。限制到相应 Hub 路径，使用 HTTPS，并避免让访问日志、代理日志或遥测记录完整令牌。CORS、CSRF 和认证的边界见[安全与身份](security-and-identity.md)。

## SignalR 扩展与连接生命周期

单实例的内存组、连接表和后台队列不会自动跨实例共享。部署多实例前，应确定使用合适的托管 SignalR 服务或背板，并核对连接亲和、协商、代理 WebSocket 支持和连接数限制。是否需要会话亲和取决于扩展方案与连接方式，不能把某一种拓扑的要求套用于所有部署。

背板负责消息分发，并不自动同步应用所有业务状态，也不提供离线可靠队列。客户端重连、重复处理、消息顺序和应用滚动发布后的协议兼容仍需按需求设计。为慢客户端设置合适的载荷、速率与缓冲策略，并明确溢出处理语义，避免无界占用进程内存。

## gRPC 契约与传输

gRPC 适合受控服务间的高效调用、强类型契约和流式交互。客户端与服务端都由同一团队控制是常见有利条件，并非必须条件；实际选择取决于消费者能力和互通要求。

将 `.proto` 作为契约维护并生成双方类型：保留字段编号和已有语义，删除字段时预留原编号及必要名称，避免复用后让旧客户端误读。新增字段仍要考虑缺省值、未知枚举、是否必填的业务语义与滚动部署期间的兼容性。不要以“能重新生成代码”替代契约兼容判断。

原生 gRPC 通常依赖 HTTP/2。核实宿主监听、TLS/协议协商、反向代理和负载均衡链路是否支持所需模式，不能仅凭外部浏览器访问正常就认定 gRPC 链路可用。

浏览器不能直接使用所有原生 gRPC 能力。选择 gRPC-Web 或 JSON 转码等方案前，核对服务端包、目标版本、代理配置和客户端库。常见浏览器 gRPC-Web 客户端支持一元调用及服务端流，但不能据此假定客户端流与双向流同样可用。

认证、授权、DI、日志与跟踪继续与宿主集成；可用拦截器统一实现适合的调用边界逻辑。令牌和元数据只通过受保护的传输发送，不把远端提供的声明、租户或跟踪字段直接视为可信事实。

为调用设置符合业务时限的 deadline，并传递取消信号。服务端从 `ServerCallContext` 获取调用取消状态，及时停止数据库或外部请求。流式处理要等待写入、响应背压，避免对同一流并发写入。重试仅用于已明确可重试的状态与调用语义；非幂等操作需要处理重复执行，不能对所有 RPC 统一盲重试。

## 托管服务、作用域与启动

`IHostedService` 和 `BackgroundService` 随宿主运行。通过 `AddHostedService<T>()` 注册的服务为单例；不要在其构造函数直接捕获 `DbContext` 等 scoped 服务，也不要从根容器解析它们后长期复用。

每个工作单元创建作用域，在该作用域内解析 scoped 依赖，等待工作结束后释放。并发任务需要各自作用域和各自 `DbContext`，不能让一个上下文同时执行多个操作。HTTP 请求已经结束后，也不能继续依赖其作用域、`HttpContext` 或请求取消令牌来承载独立业务任务。

以下示例适用于 **.NET 6 及以上**的 `PeriodicTimer` 与异步作用域 API。`IScheduledJob`、`ScheduledJob` 由应用实现；示例等待第一次计时后执行，且同一服务内逐次处理，不产生重叠任务。

```csharp
builder.Services.AddScoped<IScheduledJob, ScheduledJob>();
builder.Services.AddHostedService<ScheduledWorker>();

public sealed class ScheduledWorker : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;

    public ScheduledWorker(IServiceScopeFactory scopeFactory)
    {
        _scopeFactory = scopeFactory;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(1));

        try
        {
            while (await timer.WaitForNextTickAsync(stoppingToken))
            {
                await using var scope = _scopeFactory.CreateAsyncScope();
                var job = scope.ServiceProvider
                    .GetRequiredService<IScheduledJob>();

                await job.RunAsync(stoppingToken);
            }
        }
        catch (OperationCanceledException)
            when (stoppingToken.IsCancellationRequested)
        {
            // 宿主请求停止时结束当前循环。
        }
    }
}
```

`StartAsync` 应尽快完成，避免长时间阻塞应用启动。**.NET 10 之前**，`BackgroundService.ExecuteAsync` 在首次异步挂起前的同步部分可能阻塞启动；**.NET 10 起**，整个 `ExecuteAsync` 在后台线程执行。升级时不要再依靠其中首次 `await` 前的代码完成启动排序。必须在接收流量前完成的初始化，应采用适合既有版本的启动生命周期机制与 readiness 信号。

在 **.NET 6 及以上的默认行为**中，`BackgroundService` 的未处理异常会记录并停止宿主；`HostOptions` 可以改变该策略。若某一失败可以恢复，需明确重试、退避和失败记录；不能靠吞掉全部异常维持一个实际上已经不工作的服务。

## 进程生命周期与任务可靠性

取消令牌贯穿等待、数据库及外部调用，并在停止阶段释放资源。优雅停机会给工作结束的机会，但崩溃、强制结束和平台超时不保证执行 `StopAsync`，因此不能把最终业务提交仅放在停止回调里。

每个实例都会启动自己的托管服务。扩容后周期任务是否允许重复执行，需要通过任务分区、租约、幂等处理或外部调度解决；不能把单进程内的锁当作跨实例互斥。

进程内队列适合可以接受其可靠性边界的工作。需要限制积压时，可采用有容量的队列和明确背压；在 HTTP 请求中启动后不等待的 `Task.Run` 不能提供持久化、宿主管理或可靠确认。对必须保留的任务，考虑持久队列或任务存储及独立 Worker；业务写入与任务投递必须保持一致时，再评估事务发件箱等机制。

同时记录任务标识、耗时、积压、重试与最终失败，区分“已接收”“已持久化”“执行完成”。这些状态的含义应与 API 返回承诺保持一致。
