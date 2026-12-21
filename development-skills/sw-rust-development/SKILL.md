---
name: sw-rust-development
description: >-
  当用户开发、审查、调试或优化 Rust 代码时使用。覆盖 ownership/borrowing、生命周期、Result/Option、迭代器、trait 和泛型、Tokio 异步与并发、
  高级类型系统、unsafe/FFI、系统编程、测试、Clippy、Cargo 工具、性能和交叉编译。先确认 Rust toolchain、runtime、crate 生态和目标平台，
  不绑定具体项目或平台，默认不自动编译、运行、安装工具或修改文件。
---

# Rust 开发

为 Rust 项目提供语言、系统编程、异步并发、测试和性能指导。先确认 Rust toolchain/channel、edition、Cargo workspace、运行时、目标平台、错误约定、线程模型和 unsafe/FFI 边界；不把 Tokio、Rust 版本或某个框架当成默认前提。

## 适用请求

```text
/sw-rust-development 审查这段 Rust 代码的 ownership、生命周期和错误传播。
/sw-rust-development 设计一个 Tokio 异步服务，先说明任务、channel、取消和 backpressure。
/sw-rust-development 分析这个 Rust 泛型代码的 trait bound 和类型推断问题，只读不编译。
/sw-rust-development 为这个 Rust crate 设计 Clippy、Sanitizer、单元测试和性能基准验证计划。
```

## 先确认上下文

- Rust toolchain、edition、编译器 channel 和目标平台/target；
- Cargo workspace、crate 类型、feature flags、依赖版本和构建方式；
- 同步/异步运行时、线程模型、任务取消和资源限制；
- 所有权、生命周期、错误类型、日志和外部输入边界；
- 是否涉及 unsafe、FFI、系统调用、网络服务、嵌入式或交叉编译；
- 用户需要设计、实现、代码审查、调试、测试还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设一定使用 Tokio、async-std、axum、serde、Rust 2021 或最新 nightly 特性。

## Ownership、借用与数据结构

- 优先借用而不是为了规避生命周期问题盲目 `clone`；函数参数只在需要拥有数据时使用 `String`/所有权类型；
- 明确所有权转移、借用范围、生命周期和返回引用的来源；
- 选择 `Box`、`Rc`、`Arc`、`RefCell`、`Mutex`、`RwLock` 和 `Weak` 时说明所有权、线程安全和运行时成本；
- 检查迭代器惰性、`collect` 的必要性、分配和临时值生命周期；
- 使用 struct/enum/新类型表达状态和领域约束，避免用布尔值或字符串承载多个隐含状态；
- 检查 `Send`/`Sync`、借用跨 await、锁守卫跨 await 和对象销毁路径。

## Result、Option 和错误设计

- 生产路径避免无依据的 `unwrap`/`expect`；明确哪些不变量确实可证明；
- 使用 `?`、自定义错误类型和上下文传播错误，区分库错误和应用错误；
- `thiserror`、`anyhow` 或项目现有错误框架按边界选择，不混用而不说明；
- 检查错误转换、日志敏感数据、重试、超时、取消、部分成功和恢复路径；
- 不用 panic 作为常规业务错误处理，检查 panic 与跨线程任务的传播边界。

## Tokio 异步与并发

仅在项目确实使用异步时应用：

- 选择 runtime、任务、`JoinHandle`、channel、stream、`select!` 和 timeout 时说明生命周期；
- 处理取消、任务泄漏、背压、channel 容量、关闭和 producer/consumer 退出顺序；
- 不在 async 任务中执行无界阻塞或长时间 CPU 工作；需要时考虑专用线程池或受控并发；
- 检查 `Arc<Mutex<_>>` 的锁范围、死锁、锁守卫跨 await 和共享状态竞争；
- async trait、trait object 和动态 dispatch 要考虑 object safety、分配和错误传播；
- HTTP/WebSocket/数据库服务要检查连接池、超时、重试、幂等、请求取消和资源释放。

## 类型系统、trait 和宏

- 使用 trait bound、associated type、GAT、泛型、newtype、marker trait 和 phantom type 表达真实约束；
- 避免为了类型复杂度而牺牲错误信息、编译时间和可维护性；
- 检查 trait object、类型擦除、泛型单态化、派生宏和 orphan rule；
- 宏、proc macro 和 build script 应有清晰的输入、生成结果和错误边界；
- 对 `unsafe` 代码记录安全不变量、有效性条件、别名/并发假设和最小范围；
- FFI wrapper 应把原始指针和外部资源包进安全抽象，明确释放函数、线程约束和错误转换。

## 系统编程、测试和性能

根据项目实际工具选择，不自动执行：

- Cargo build/test、Clippy、rustfmt、cargo audit/deny/outdated；
- 单元/集成/文档测试、property-based testing、mockall；
- AddressSanitizer、LeakSanitizer、Miri、Valgrind 或目标调试器；
- criterion、perf、cargo-flamegraph、采样 profiler 和 benchmark；
- 交叉编译、嵌入式 target、二进制大小和 feature 组合验证。

验证计划写清命令、toolchain、target、输入、预期信号、失败路径和未覆盖条件。没有实际运行时，不报告内存安全、无数据竞争、无泄漏或性能提升已验证。

## 输出要求

实现建议应说明所有权、生命周期、错误传播、类型约束、并发模型、unsafe 安全不变量、crate 兼容性和验证边界。代码审查应指出位置、触发条件、错误结果、影响、证据和最小修正方向。性能分析区分源码结构成本与实测收益。

## 分工

- `sw-rust-development`：Rust 语言、系统、异步、类型、测试和性能指导；
- `sw-c-development`/`sw-cpp-development`：C/C++ 语言和原生系统编程；
- `sw-code-review`：跨语言变更级代码审查；
- `sw-security-review`：跨语言安全风险和攻击路径；
- `sw-debugging`：已有日志、现象或调用栈后的根因定位；
- `sw-test-generation`：测试场景和测试代码；
- `sw-dependency-audit`：Cargo 依赖、许可证和供应链。

这些技能不是硬依赖。当前项目的 toolchain、平台、crate 生态和业务约定由项目材料和用户需求提供。

## 执行边界

默认只读分析和方案设计；不自动安装 Rust toolchain/Cargo 工具、不编译、运行、修改 Cargo.toml/Cargo.lock、提交或执行可能改变目标设备状态的操作。用户明确授权后，才按项目范围运行最小验证。
