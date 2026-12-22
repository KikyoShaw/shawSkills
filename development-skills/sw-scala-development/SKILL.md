---
name: sw-scala-development
description: >-
  当用户开发、审查、调试或优化 Scala 代码时使用。覆盖集合与函数式转换、Option/Either/Try、case class/ADT、pattern matching、implicit/given/using、
  Future、Cats Effect/ZIO、Pekko/Akka、Streams、Spark、微服务、数据库访问、测试、JVM 性能和 SBT/Mill 工具链。
  不绑定具体项目、框架或 Scala 版本，默认不自动编译、运行、安装依赖或修改文件。
---

# Scala 开发

为 Scala 项目提供语言、函数式编程、并发、分布式系统、数据处理、测试和性能指导。先确认 Scala 2/3、JDK、SBT/Mill/Gradle、项目类型、效果系统、运行时、依赖和部署目标；不把 Scala 3、Cats Effect、ZIO、Pekko、Akka 或 Spark 当成默认前提。

## 适用请求

```text
/sw-scala-development 审查这段 Scala 代码的 Option、集合转换和异常处理。
/sw-scala-development 分析这个 Scala Future/效果系统的并发、失败传播和资源释放，只读不运行。
/sw-scala-development 设计一个 Spark DataFrame 作业，先说明数据量、分区、shuffle 和验证边界。
/sw-scala-development 审查这个 Pekko/Akka 服务的 backpressure、重试和事件一致性。
```

## 先确认上下文

- Scala 版本、JDK、编译器和跨版本兼容性；
- SBT、Mill、Gradle 或其他构建系统；
- JVM 服务、类库、命令行、Spark 作业、Akka/Pekko 系统或其他项目类型；
- Future、Cats Effect、ZIO、Actor、Stream 或同步线程模型；
- 数据库、消息、外部服务、序列化、错误和资源生命周期；
- 用户需要设计、实现、代码审查、调试、测试还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设 Scala 2 和 Scala 3 语义、`given/using`、隐式转换、JDK 或依赖版本相同。

## Scala 语言与函数式实践

- 使用不可变集合、`map/filter/flatMap/fold/groupBy` 和惰性 `view` 表达转换，但检查中间集合、数据量和重复遍历；
- 用 `Option` 表达缺失，用 `Either`/领域错误表达预期失败，用 `Try` 处理同步异常边界，不用 `.get` 或空指针逃避建模；
- 用 case class 表达值对象，用 sealed trait/interface/enum 和 ADT 表达受控状态，确保模式匹配覆盖未知分支；
- Scala 3 使用 `given/using`、extension、opaque type 和类型类时，确认调用范围、推导冲突和可读性；Scala 2 implicit 要限制作用域，避免隐式转换隐藏行为；
- 关注高阶类型、泛型约束、variance、type class 和类型推断复杂度，不为类型技巧牺牲错误信息、编译时间或可维护性；
- 避免 `var`、深层 for-comprehension、无意义 tuple、阻塞调用和全局可变状态。

## 并发、效果和流

- Future 组合使用 `map/flatMap/sequence/traverse`，检查 ExecutionContext、失败传播、并行度、超时、取消和重复副作用；
- 在 Cats Effect/ZIO 中使用结构化资源管理、显式效果和受控并发，不把副作用隐藏在纯函数中；
- Pekko/Akka Actor、Cluster、Event Sourcing 和 Streams 需要检查 mailbox、监督、背压、状态一致性、消息重复、幂等和优雅关闭；
- 不在共享执行上下文中执行无界阻塞；阻塞 I/O 使用受控 dispatcher；
- 重试、circuit breaker、bulkhead 和补偿操作必须有上限、退避、取消和幂等边界。

## Spark、数据库和分布式系统

仅在项目确实使用时应用：

- Spark RDD/DataFrame/Dataset 检查分区、shuffle、窄/宽依赖、缓存、序列化、数据倾斜和 Catalyst 计划；
- 数据库访问检查连接池、事务、批量、分页、查询计划、N+1、幂等和 schema 兼容；
- 微服务检查 API 契约、超时、重试、服务边界、事件顺序、最终一致性和可观测性；
- CQRS、event sourcing、saga 和分布式事务要明确状态、重放、补偿和冲突解决；
- 不凭架构名称宣称系统具备弹性或一致性，必须追踪实际实现和验证证据。

## 测试、构建和性能

根据项目实际工具选择，不自动执行：

- ScalaTest、Specs2、ScalaCheck、集成测试和文档测试；
- SBT/Mill/Gradle 编译、格式化、静态分析和多模块构建；
- property-based testing、Testcontainers 和契约测试；
- JMH、async-profiler、JFR、GC 日志和 Spark/Pekko 性能分析；
- Docker、Kubernetes、CI/CD 和发布制品验证。

验证计划写清 Scala/JDK/依赖版本、命令、输入、预期信号、失败路径和未覆盖条件。没有实际运行时，不报告类型安全、无竞态、无数据倾斜、测试通过或性能提升。

## 输出要求

实现建议应说明类型建模、效果/并发模型、错误传播、资源生命周期、数据规模、兼容性和复杂度。代码审查应指出位置、触发条件、错误结果、影响、证据和最小修正方向。分布式和性能分析应区分源码推演与实测结果。

## 分工

- `sw-scala-development`：Scala 语言、函数式、并发、分布式、Spark、测试和性能指导；
- `sw-java-development`：Java/JVM/Spring；
- `sw-code-review`：跨语言变更级代码审查；
- `sw-security-review`：跨语言安全风险和攻击路径；
- `sw-debugging`：已有日志、现象或调用栈后的根因定位；
- `sw-test-generation`：测试场景和测试代码；
- `sw-dependency-audit`：SBT/Mill/Scala 依赖、许可证和供应链。

这些技能不是硬依赖。当前项目的 Scala/JDK 版本、框架、数据系统、构建工具和业务约定由项目材料和用户需求提供。

## 执行边界

默认只读分析和方案设计；不自动安装 Scala/JDK/依赖、不运行 SBT/Mill/Spark、修改 build 文件、提交或执行可能改变集群/目标环境状态的操作。用户明确授权后，才按项目范围运行最小验证。
