---
name: sw-go-development
description: >-
  当用户开发、审查、调试或优化 Go 代码时使用。覆盖 Go 语言习惯、错误包装、slice/map/interface/generics、goroutine、channel、context、
  worker pool、pipeline、race condition、HTTP/gRPC、数据库、测试、pprof、trace、微服务和生产可靠性。不绑定具体项目、平台或框架，
  默认不自动安装工具、运行程序或修改文件。
---

# Go 开发

为 Go 项目提供语言、并发、服务、测试、性能和生产工程指导。先确认 Go/toolchain 版本、module/workspace、目标平台、运行模型、依赖和部署约束；不把 Go 1.21、某个 Web 框架或云平台当成默认前提。

## 适用请求

```text
/sw-go-development 审查这段 Go 代码的错误处理、slice、接口和资源释放。
/sw-go-development 设计一个 Go worker pool，先说明 goroutine 生命周期、取消和 backpressure。
/sw-go-development 分析这个 Go 服务的 race、连接池和 pprof 线索，只读不运行。
/sw-go-development 为这个 Go 微服务设计测试、可观测性和 graceful shutdown 方案。
```

## 先确认上下文

- Go 版本、编译器、GOOS/GOARCH 和 module/workspace；
- CLI、库、HTTP/gRPC 服务、批处理或微服务类型；
- goroutine、channel、context、锁、原子操作和任务取消模型；
- 数据库、缓存、消息、外部服务、连接池和部署环境；
- 用户需要设计、实现、审查、调试、测试还是性能分析。

## 语言与错误

- 所有可处理错误都要判断；使用 `%w` 保留错误链，让调用方使用 `errors.Is/As`；
- 用小接口和组合表达依赖，不为预测性扩展创建巨大接口；
- 检查 slice 容量、map 引用语义、append 别名、并发访问和 nil；
- 使用 generics 时限制类型约束、错误信息和单态化成本；
- 用 context 传递取消、超时和请求范围，不把 context 存入结构体或用于传递普通参数；
- 避免 panic/recover 作为常规错误处理，除非项目边界明确需要。

## 并发

- 每个 goroutine 都要有所有者、退出条件、错误处理和等待/取消路径；
- 使用 channel、WaitGroup、errgroup、mutex、atomic 和 worker pool 时说明生命周期、容量和关闭责任；
- 检查 fan-in/fan-out、pipeline、backpressure、任务重复、泄漏和 graceful shutdown；
- 不使用忙等 select；不在无界 goroutine 或共享默认线程路径中执行阻塞工作；
- 检查数据竞争、锁顺序、内存模型和并发操作的业务原子性。

## 服务、数据和生产实践

- HTTP/gRPC/WebSocket 检查超时、请求体限制、连接复用、错误映射、鉴权、限流和取消；
- 数据库/Redis/消息客户端检查连接池、事务、批量、重试、幂等、关闭和错误恢复；
- 微服务检查健康检查、配置、结构化日志、指标、Trace、优雅退出和依赖故障；
- 用标准库优先，框架只在项目确实使用时应用；
- 安全专项交给 `sw-security-review`，依赖交给 `sw-dependency-audit`。

## 测试、性能和验证

按项目实际工具选择 testing/testify/gomock、集成测试、benchmark、race detector、pprof、go tool trace、staticcheck 或 golangci-lint。验证计划写清输入、命令、预期信号、失败路径和未覆盖条件。没有实际运行时，不报告无 race、无泄漏、性能提升或测试通过。

默认不安装 Go、运行测试/服务、修改 go.mod/go.sum、提交或推送。用户明确授权后才执行最小验证。

## 分工

`sw-go-development` 负责 Go 语言、并发、服务、测试和生产实践；`sw-go-browser-automation` 负责 Go 浏览器自动化；`sw-go-rust-reverse` 负责 Go/Rust 二进制逆向；`deep-research` 负责通用多来源研究。
