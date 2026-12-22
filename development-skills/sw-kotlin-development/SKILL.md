---
name: sw-kotlin-development
description: >-
  当用户开发、审查、调试或优化 Kotlin 代码时使用。覆盖集合、null safety、scope functions、lambda、data/sealed class、扩展函数、
  Kotlin Coroutines、structured concurrency、Flow、StateFlow/SharedFlow、取消、异常处理和协程测试；项目使用 Compose 时再按需检查重组、状态和 Lazy 列表。
  不绑定 Android、平台或具体项目，默认不自动安装依赖、编译、运行测试或修改文件。
---

# Kotlin 开发

为 Kotlin 项目提供语言、协程、Flow、测试和按需 UI 指导。先确认 Kotlin/compiler 版本、JVM/Android/Native/其他 target、Gradle 配置、Coroutines runtime、项目类型和线程模型；不把 Android、Compose、Kotlin 版本或某个 runtime 当成默认前提。

## 适用请求

```text
/sw-kotlin-development 审查这段 Kotlin 代码的 null safety、集合和资源生命周期。
/sw-kotlin-development 分析这个 Coroutines/Flow 流程的取消、异常传播和背压，只读不运行。
/sw-kotlin-development 为这个 suspend 函数和 Flow 设计 runTest、TestDispatcher 和虚拟时间测试。
/sw-kotlin-development 检查这个 Compose 页面是否有状态、重组和 Lazy 列表问题。
```

## 先确认上下文

- Kotlin、Gradle、JDK/Android plugin 和 Coroutines 版本；
- JVM、Android、Native、JS 或其他目标平台；
- 是否使用 Compose、Spring、Ktor、Android lifecycle 或其他框架；
- scope、Job、线程、dispatcher、取消、异常和资源生命周期；
- 用户需要设计、实现、代码审查、调试、测试还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设支持最新 Kotlin 语法、Android lifecycle、Compose compiler 或特定 dispatcher。

## Kotlin 语言实践

- 使用 `filter/map/groupBy/sumOf/associate/partition/flatMap/zip` 表达集合转换，但检查重复遍历、懒执行和大集合分配；
- 使用 Elvis、safe call、`let` 和显式边界校验处理可空值，不用无依据的 `!!` 掩盖契约问题；
- 使用 `apply/also/let/run/with` 简化构造和作用域，但避免多层嵌套导致接收者不清；
- 用 data class 表达值对象，用 sealed class/interface 表达带不同数据的受控状态，用 enum 表达简单有限状态；
- 检查不可变属性、集合可变性、扩展函数命名、泛型约束和序列化边界；
- 不为了短而牺牲可读性、错误信息或运行时性能。

## Coroutines 与 structured concurrency

仅在项目确实使用协程时应用：

- 所有 coroutine 都应属于明确的 `CoroutineScope`；根据失败传播选择 `coroutineScope` 或 `supervisorScope`；
- 检查 `Job`、`SupervisorJob`、`CoroutineExceptionHandler`、父子任务和取消传播；
- 不使用 `GlobalScope`，不在构造函数/init 中启动无法管理生命周期的协程；
- 接收并传递取消，避免吞掉 `CancellationException`；
- 根据阻塞 I/O、CPU 工作和 UI/生命周期选择 dispatcher，不用 dispatcher 掩盖无界工作；
- 并发 `async` 要检查资源上限、失败传播、取消和 `await` 顺序；不为一次立即使用的结果无意义地包装 `async/await`；
- 检查 channel、producer/consumer、容量、关闭、背压、任务泄漏和重复副作用。

## Flow、状态和事件

- 区分 cold Flow、StateFlow 和 SharedFlow 的生命周期、重放、订阅和背压语义；
- 使用 `debounce`、`distinctUntilChanged`、`flatMapLatest`、`combine`、`catch`、`flowOn` 和 `buffer` 时说明取消、线程和顺序；
- StateFlow 用于可保留状态，SharedFlow 用于事件时要检查 replay、重复消费和订阅时机；
- 状态更新优先使用原子 `update` 或项目已有状态入口；
- 异常处理放在正确边界，区分流失败、取消、重试、空数据和部分结果；
- 不在 Flow 中进行无界缓存或阻塞调用，不把收集成功写成业务动作已成功。

## 协程测试

根据项目已有框架选择 `runTest`、TestScope、TestDispatcher、虚拟时间、Flow 测试工具和项目断言：

- 测试正常、空数据、异常、取消、超时、重试、并发和背压路径；
- 注入 dispatcher/clock，避免依赖真实睡眠和墙上时间；
- 测试结束清理 scope、任务、channel、订阅和共享状态；
- 不把测试不稳定归因于“增加 sleep”，先检查调度和生命周期；
- 没有实际运行时不报告协程测试通过或不存在泄漏。

## Compose 分支

仅在项目使用 Jetpack Compose 时应用：

- 状态提升和稳定性边界清楚，Composable 只接收需要的字段和回调；
- 检查 `remember` 是否真的避免昂贵创建，避免不必要重组；
- 大型或未知长度列表使用 `LazyColumn`/`LazyRow`，避免无界嵌套；
- 检查副作用、生命周期、状态恢复、点击回调和可访问性；
- Compose compiler、Android target 和 UI 测试按项目版本确认。

## 构建、调试和性能验证建议

根据项目实际工具选择，不自动执行：Gradle build/test、ktlint/detekt、JUnit、Android/Compose 测试、协程调试、Profiler、Benchmark、Sanitizer 或应用启动。验证计划写清 Kotlin/Gradle/target 版本、命令、输入、预期信号、失败路径和未覆盖条件。没有运行时证据，不报告线程安全、无任务泄漏或性能提升。

## 分工

- `sw-kotlin-development`：Kotlin 语言、Coroutines/Flow、测试和按需 Compose；
- `sw-java-development`：Java/JVM/Spring；
- `sw-code-review`：跨语言变更级代码审查；
- `sw-test-generation`：通用测试场景和测试代码；
- `sw-debugging`：已有日志、现象或调用栈后的根因定位；
- `sw-dependency-audit`：Gradle/Kotlin 依赖、许可证和供应链。

这些技能不是硬依赖。当前项目的 Kotlin 版本、Gradle、target、框架和业务约定由项目材料和用户需求提供。

## 执行边界

默认只读分析和方案设计；不自动安装 Kotlin/Gradle 依赖、编译、运行测试、启动 Android/Compose 应用、修改项目或提交代码。用户明确授权后，才按项目范围运行最小验证。
