---
name: sw-java-development
description: >-
  当用户开发、审查、调试或优化 Java 代码时使用。覆盖现代 Java、Stream、Optional、record、模式匹配、并发、异常、JVM 性能、
  Spring/Jakarta 生态、数据库访问、测试和云原生工程。可按需处理 Java 21+、Spring Boot、GraalVM、微服务或容器部署，
  但不绑定具体 JDK、框架、平台或项目，默认不自动编译、运行、安装工具或修改文件。
---

# Java 开发

为 Java 项目提供语言、JVM、企业应用和性能工程指导。先确认 Java/JDK 版本、运行时、Maven/Gradle、项目类型、并发模型、异常约定、依赖和部署目标；不把 Java 21、Spring Boot 3、GraalVM 或云平台当成默认前提。

## 适用请求

```text
/sw-java-development 审查这段 Java 代码的 Stream、Optional、异常和并发问题。
/sw-java-development 将这个 Java 项目迁移到 Java 21，先列出兼容性和验证边界。
/sw-java-development 分析这个 Spring 服务的线程、JVM 内存和数据库访问问题，只读不运行。
/sw-java-development 为这个 Maven 项目设计 JUnit、Testcontainers 和性能基准验证计划。
```

## 先确认上下文

- Java 语言版本、JDK/runtime、标准库和目标平台；
- Maven、Gradle 或其他构建系统及模块结构；
- 项目类型：类库、命令行、Spring 服务、WebFlux、桌面、Android 或其他；
- 异常、日志、事务、取消、线程和资源生命周期约定；
- 数据库、消息、外部服务和部署环境；
- 用户需要设计、实现、代码审查、调试、测试还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设项目支持 Java 21、虚拟线程、结构化并发、Spring Boot 3、GraalVM 或特定云服务。

## 语言与集合

- 使用 Stream、方法引用和集合 API 时检查可读性、短路、懒执行、重复遍历和不必要的物化；
- `Optional` 适合表达返回值缺失，不把它作为字段、参数或无意义的包装层；
- 数据载体优先考虑 record，但检查可变性、序列化和兼容性；
- 使用 switch 表达式、模式匹配、sealed 类型和 `var` 前确认 JDK 版本和团队约定；
- 检查集合的可变性、线程安全、顺序、复杂度和大数据量分配。

## 并发与虚拟线程

- 先明确任务是 CPU、阻塞 I/O、异步 I/O 还是消息消费；
- 使用 Executor、CompletableFuture、虚拟线程或结构化并发时检查生命周期、取消、异常传播和资源上限；
- 检查共享状态、锁顺序、线程安全集合、ThreadLocal 和上下文传递；
- 不因使用虚拟线程就忽略数据库连接池、外部服务限流和阻塞调用；
- 运行时版本不支持某个并发 API 时，给出兼容替代方案。

## 错误、资源和数据

- 不吞异常，不用异常作为正常控制流；保留 cause 和有效堆栈；
- 区分业务失败、校验错误、超时、取消、依赖失败和程序错误；
- 检查 try-with-resources、连接池、文件、流、事务、线程和订阅的释放路径；
- 检查事务边界、重试幂等、批量查询、N+1、分页和连接池容量；
- 对 Spring/Jakarta、JPA、WebFlux、Security 等只应用项目确实使用的规则。

## JVM、构建和测试

按实际工具选择，不自动执行：

- Maven/Gradle 构建、编译器警告和静态分析；
- JUnit、Mockito、Testcontainers、契约测试和属性测试；
- JMH、JFR、async-profiler、VisualVM、GC 日志和内存分析；
- GraalVM Native Image、Docker/Kubernetes 和云部署验证；
- Flyway/Liquibase、配置、密钥和发布制品检查。

没有实际运行时，不报告测试通过、无泄漏、无竞态、GC 已优化或性能提升。验证计划应写清命令、输入、预期信号和未覆盖条件。

## 分工与边界

`sw-java-development` 负责通用 Java/JVM/企业开发指导；`sw-code-review` 负责跨语言变更审查；`sw-debugging` 负责现象、日志和栈后的根因定位；`sw-test-generation` 负责测试场景和代码；`sw-dependency-audit` 负责依赖和供应链。默认只读，不自动编译、运行、安装 JDK/依赖、修改项目或提交。
